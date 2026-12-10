"""ARM virtio-net TCP uzantılarını yerel eş, pcap ve kabuk sayacıyla doğrula."""
from hashlib import sha256
import os
from pathlib import Path
import struct
from time import monotonic
from traceback import print_exc

from ag_arm_derle import derle
from ag_es import EthernetEs, TcpEs
from ag_tcp_kahin import MAC, MASKE, MSS
from ag_tcp_secenek import SACK_IZIN, sack_aralik, secenekler, ts, zaman
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_kahin import wait_for
from pcap_oku import pcap_kayitlari, tcp_akimi

PORT = 9001
OLCEK = b'\1\3\3\2'


class Yanki:
    def __init__(self, es, port, *, sack=True, olcek=True, pencere=65535):
        self.es, self.port, self.seq = es, port, 790001
        opt = MSS + OLCEK + (SACK_IZIN if sack else b'') + ts(811, 0)
        es.yolla(port, PORT, self.seq-1, 0, 2, win=pencere, sec=opt)
        p, b = es.al()
        assert (p.bayrak, p.onay, b) == (18, self.seq, b''), p
        sec = secenekler(p)
        assert sec.get(3) == (b'\2' if olcek else None), sec
        assert (4 in sec) == sack and sec.get(2) == MSS[2:], sec
        assert 8 in sec and zaman(p)[1] == 811, sec
        assert int.from_bytes(p.yuk[14:16], 'big') == 65535
        self.damga, self.yanki = 811, zaman(p)[0]
        self.bas = self.onay = (p.sira+1) & MASKE
        self.win = pencere >> (2 if olcek else 0)
        self.yolla(16)

    def yolla(self, bayrak, yuk=b'', *, sira=None, tsdeger=None, ek=b''):
        self.damga += 1
        self.es.yolla(self.port, PORT, self.seq if sira is None else sira, self.onay,
                      bayrak, yuk, win=self.win,
                      sec=ts(self.damga if tsdeger is None else tsdeger,self.yanki)+ek)

    def al(self):
        p, b = self.es.al()
        assert (p.kaynak_port,p.hedef_port) == (PORT,self.port)
        self.yanki = zaman(p)[0]
        return p, b

    def birak(self, c):
        self.yolla(4)
        wait_for(c.surec, lambda: c.komut('ag tcp liste') == b'TCP baglanti yok\n', seconds=3)


def reno(c, bek):
    def oku():
        satir = c.komut('ag tcp 1').split()
        return tuple(map(int,satir[-4:])) == bek
    wait_for(c.surec, oku, seconds=.7)


def secenek(c, es):
    t = Yanki(es, 22000)
    assert c.komut('ag tcp 1') == b'TCP yuva yerel uzak cwnd esik ucus tekrar 1 9001 22000 14600 65535 0 0\n'
    eski = t.seq
    t.yolla(24,b'X',tsdeger=809)
    p,b = t.al()
    assert not b and p.onay == eski and zaman(p)[1] >= 811, ('PAWS',p,b)
    t.yolla(24,b'B',sira=eski+1)
    p,b = t.al()
    assert not b and p.onay == eski and secenekler(p).get(5) == struct.pack('!II',eski+1,eski+2), p
    t.yolla(24,b'A')
    t.seq += 2
    p,b = t.al()
    assert b == b'AB' and p.onay == t.seq and 5 not in secenekler(p), (p,b)
    assert 131068 <= (int.from_bytes(p.yuk[14:16], 'big')<<2) <= 131072
    t.onay = (t.onay+2)&MASKE
    t.yolla(16)
    reno(c,(14602,65535,0,0))
    t.birak(c)
    print('ARM TCP PAWS eski damgayı reddetti, SACK boşluğu ve 128 KiB pencere doğrulandı',flush=True)


def kayip(c, es, sack):
    port = 22001 if sack else 22002
    t = Yanki(es,port,sack=sack,pencere=300)
    veri = bytes(((i*37+i//251)&255) for i in range(300+6*1448))
    for i in range(0,len(veri),1448):
        parca = veri[i:i+1448]
        t.yolla(24,parca)
        t.seq += len(parca)
    # İlk 300 bayt yerel eşe ulaşmış sayılmaz. Daha uzak veriye pencere açılır.
    while True:
        p,b = t.al()
        if b:
            assert p.sira == t.bas and b == veri[:300]
            break
    t.win = 16000
    t.yolla(16)
    elde = 300
    while elde < len(veri):
        p,b = t.al()
        if b:
            assert p.sira == (t.bas+elde)&MASKE and b == veri[elde:elde+len(b)], (elde,p,b[:8])
            elde += len(b)
    kisi = sack_aralik(t.bas+300,t.bas+elde) if sack else b''
    for _ in range(3):
        t.yolla(16,ek=kisi)
    p,b = t.al()
    beklenen = 300 if sack else 1448
    assert p.sira == t.bas and b == veri[:beklenen], (len(b),beklenen,p.sira,t.bas)
    esik=len(veri)//2
    reno(c,(esik+3*1460,esik,len(veri),1))
    t.onay = (t.bas+elde)&MASKE
    t.yolla(16)
    reno(c,(esik,esik,0,1))
    # Kaçınmada iki ACK'nin toplamı eşik kadar olunca pencere bir MSS büyür.
    for n, pencere in ((3*1448,esik),(esik-3*1448,esik+1460)):
        for i in range(0,n,1448):
            parca = veri[i:min(i+1448,n)]
            t.yolla(24,parca)
            t.seq += len(parca)
        alinan = bytearray()
        while len(alinan)<n:
            p,b=t.al()
            if b:
                assert p.sira == (t.onay+len(alinan))&MASKE
                alinan.extend(b)
        assert alinan == veri[:n]
        t.onay = (t.onay+n)&MASKE
        t.yolla(16)
        reno(c,(pencere,esik,0,1))
    t.birak(c)
    return port,beklenen


def indir(c, es, olcek):
    HTTP_PORT=8016
    komut='indir http://192.0.2.1:8016/tcp.txt /ev/tcp.txt'
    c.yaz(komut.encode()+b'\n')
    p,b=es.al()
    opt=secenekler(p)
    assert not b and p.hedef_port==HTTP_PORT and p.bayrak==2
    assert opt.get(3)==(b'\2' if olcek else None) and opt.get(4)==b'' and 8 in opt,opt
    port=p.kaynak_port
    seq,ack,damga=470200,(p.sira+1)&MASKE,900

    def gonder(bayrak, veri=b'', ek=b''):
        nonlocal damga
        damga+=1
        es.yolla(HTTP_PORT,port,seq,ack,bayrak,veri,win=65535,sec=ek+ts(damga,zaman(p)[0]))

    seq-=1
    gonder(18,ek=MSS+OLCEK+SACK_IZIN)
    seq+=1
    while not b:
        p,b=es.al()
    assert b.startswith(b'GET /tcp.txt HTTP/1.1\r\n') and b.endswith(b'\r\n\r\n'),b
    ack=(ack+len(b))&MASKE
    cevap=b'HTTP/1.1 200 OK\r\nContent-Length: 8\r\n\r\nARM TCP\n'
    gonder(25,cevap)
    seq+=len(cevap)+1
    while not p.bayrak&1:
        p,b=es.al()
    assert p.onay==seq and not b
    ack=(p.sira+1)&MASKE
    gonder(16)
    assert c.bekle(ISTEM)==komut.encode()+b'\nindir tamam 8\n'+ISTEM
    c.komut('cat /ev/tcp.txt',b'ARM TCP\n')


def buyuk(c, es, olcek):
    t=Yanki(es,22003 if olcek else 22004,olcek=olcek)
    # Küçük darbeler konak kuyruğunun taşmasını engeller. Akış tamamıyla QEMU'dan geçer.
    adet=64*1024**2
    desen=bytes(((i*37+i//251)&255) for i in range(256*251))
    ikili=desen+desen
    def parca(o,n):
        bas=o%len(desen)
        return ikili[bas:bas+n]
    sha=sha256()
    bas=monotonic()
    yollanan=0
    toplam=0
    while toplam<adet:
        assert monotonic()-bas<180, (yollanan,toplam)
        for _ in range(8):
            n=min(1448,adet-yollanan)
            if not n:
                break
            t.yolla(24,parca(yollanan,n))
            yollanan+=n
            t.seq+=n
        while toplam<yollanan:
            p,b=t.al()
            if b:
                assert p.sira==(t.bas+toplam)&MASKE and b==parca(toplam,len(b)), (toplam,p.sira,len(b))
                sha.update(b)
                toplam+=len(b)
                t.onay=(t.bas+toplam)&MASKE
                t.yolla(16)
    sure=monotonic()-bas
    bek=sha256((desen*(adet//len(desen)+1))[:adet]).hexdigest()
    assert sha.hexdigest()==bek
    t.yolla(17)
    t.seq+=1
    while True:
        p,b=t.al()
        if p.bayrak&1:
            assert not b and p.sira==t.onay and p.onay==t.seq,(p,b)
            break
    t.onay=(t.onay+1)&MASKE
    t.yolla(16)
    wait_for(c.surec, lambda: c.komut('ag tcp liste') == b'TCP baglanti yok\n', seconds=3)
    print(f'ARM TCP 64 MiB ölçek={olcek} {sure:.3f} sn SHA-256 {bek}',flush=True)
    return t.port,bek


def kos(w, imaj):
    w.mkdir(exist_ok=True)
    pcap=w/'tcp.pcap'
    olcum = os.environ.get('DALGA32_ARM_TCP_BUYUK')=='1'
    with EthernetEs(dizin=w) as hat:
        ek=('-netdev',hat.qemu_netdev(),'-device',f'virtio-net-device,netdev=n0,mac={MAC.hex(":")}',
            '-object',f'filter-dump,id=tel,netdev=n0,file={pcap}')
        with kabuk_ac(w/'kos',imaj,ek=ek) as (c,q,_):
            c.komut('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            c.komut('ag tcp liste',b'TCP baglanti yok\n')
            c.komut('ag tcp 1',b'HATA TCP baglanti yok\n')
            c.komut('ag tcp dinle',b'TCP dinle 9001\n')
            es=TcpEs(hat,MAC)
            secenek(c,es)
            kayiplar=[kayip(c,es,sack) for sack in (True,False)]
            indir(c,es,True)
            buyukler=[buyuk(c,es,True)] if olcum else []
            c.komut('ag tcp olcek kapat',b'TCP olcek kapali\n')
            indir(c,es,False)
            t=Yanki(es,22005,olcek=False)
            t.birak(c)
            if olcum:
                buyukler.append(buyuk(c,es,False))
            c.komut('ag tcp olcek ac',b'TCP olcek acik\n')
            q.call('quit')
            assert c.surec.wait(timeout=8)==0
    for port, tekrar in kayiplar:
        with pcap.open('rb') as f:
            paketler=[p for p in pcap_kayitlari(f) if p.protokol==6 and port in (p.kaynak_port,p.hedef_port)]
        syn=next(p for p in paketler if p.kaynak==MAC and p.bayrak==18)
        ilk=(syn.sira+1)&MASKE
        boylar=[len(p.yuk)-4*(p.yuk[12]>>4) for p in paketler
                if p.kaynak==MAC and p.sira==ilk and p.bayrak&8]
        assert boylar==[300,tekrar], boylar
        assert sum(5 in secenekler(p) for p in paketler if p.kaynak!=MAC)==(3 if tekrar==300 else 0)
    for port,bek in buyukler:
        with pcap.open('rb') as f:
            tel=tcp_akimi(pcap_kayitlari(f),port,True,MAC,PORT)
        assert len(tel)==64*1024**2 and sha256(tel).hexdigest()==bek
    print('ARM TCP PCAP OK Reno 14600 / 14602 / 8874 / 4494 / 5954, tek kayıpta 1448 → 300 bayt tekrar',flush=True)


if __name__=='__main__':
    with calisma_dizini(prefix='d32-arm-tcp-') as td:
        hatalar=[]
        for ad in ('kemgu','codegen'):
            w=Path(td)/ad
            try:
                imaj=derle(w/'derle',Path('build')/ad,Path('build/kem_os_comb.kem'))
                kos(w,imaj)
                print(f'ARM TCP {ad} rc=0',flush=True)
            except Exception as e:
                hatalar.append((ad,repr(e)))
                print(f'ARM TCP {ad} rc=1: {e!r}',flush=True)
                print_exc()
        assert not hatalar,hatalar
