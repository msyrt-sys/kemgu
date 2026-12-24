"""TCP uzantılarının tel değerleri, gecikmeli ACK, canlılık ve 64 MiB aktarım."""
import argparse
import hashlib
import heapq
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time

from ag_es import ES_IP, KONUK_IP, EthernetEs, TcpEs
from ag_tcp_kahin import MAC, MASKE, MSS
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari, tcp_akimi
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from ag_tcp_kayip import aktar   # [D-853] ısındırma aktarımı


def secenekler(p):
    h=4*(p.yuk[12]>>4)
    k=20
    out={}
    while k<h:
        tip=p.yuk[k]
        if tip==0: break
        if tip==1:
            k+=1;continue
        n=p.yuk[k+1]
        assert 2<=n<=h-k and tip not in out
        out[tip]=p.yuk[k+2:k+n];k+=n
    return out


def ts(say,yanki):
    return b'\1\1\x08\x0a'+struct.pack('!II',say&MASKE,yanki&MASKE)


SACK_IZIN=b'\x04\x02\x01\x01'
SACK_KAYIP_BOYU=300


def sack_aralik(bas,son):
    return b'\1\1\x05\x0a'+struct.pack('!II',bas&MASKE,son&MASKE)


def zaman(p):
    return struct.unpack('!II',secenekler(p)[8])


def cpu_s(p):
    path=Path(f'/proc/{p.pid}/stat')
    if not path.exists(): return None
    a=path.read_text().split(') ',1)[1].split()
    return (int(a[11])+int(a[12]))/os.sysconf('SC_CLK_TCK')


def secenek(es,c,p,q):
    sp,dp=22000,9001
    client_isn=914
    es.yolla(sp,dp,client_isn,0,2,win=32000,sec=MSS+b'\1\3\3\3'+SACK_IZIN+ts(811,0))
    cevap,b=es.al()
    sec=secenekler(cevap)
    assert cevap.bayrak==18 and sec[2]==MSS[2:] and sec[3]==b'\2' and zaman(cevap)[1]==811
    assert sec[4]==b'', 'SYN-ACK SACK izni'
    assert int.from_bytes(cevap.yuk[14:16],'big')==65535
    ack=(cevap.sira+1)&MASKE
    seq=client_isn+1
    es.yolla(sp,dp,seq,ack,16,sec=ts(812,zaman(cevap)[0]))
    ilk=time.monotonic()
    es.yolla(sp,dp,seq,ack,24,b'X',sec=ts(813,zaman(cevap)[0]));seq+=1
    cevap,b=es.al(1.5); gecikme=time.monotonic()-ilk
    assert not b and cevap.bayrak==16 and cevap.onay==seq and zaman(cevap)[1]==813
    assert .008<=gecikme<=.65,gecikme
    pencere=int.from_bytes(cevap.yuk[14:16],'big')<<2
    assert 131067<=pencere<=131071,pencere
    # Gecikmeli ACK, tek ACK ile iki kesiti doğrulayınca ilk damgayı yankılar.
    son_damga=zaman(cevap)[0]
    q.call('stop')
    try:
        es.yolla(sp,dp,seq,ack,24,b'Y',sec=ts(814,son_damga))
        es.yolla(sp,dp,seq+1,ack,24,b'Z',sec=ts(815,son_damga))
    finally:
        q.call('cont')
    cevap,b=es.al(1.5)
    assert not b and cevap.bayrak==16 and cevap.onay==seq+2
    assert zaman(cevap)[1]==814, ('gecikmeli ACK yankısı', zaman(cevap)[1])
    # İkinci kesit önce gelir. SACK sağ kenarı hariç [seq+3, seq+4) bildirir.
    son_damga=zaman(cevap)[0]
    es.yolla(sp,dp,seq+3,ack,24,b'B',sec=ts(817,son_damga))
    cevap,b=es.al(1.5)
    assert not b and cevap.onay==seq+2
    assert secenekler(cevap)[5]==struct.pack('!II',seq+3,seq+4)
    es.yolla(sp,dp,seq+2,ack,24,b'A',sec=ts(816,son_damga))
    cevap,b=es.al(1.5)
    assert not b and cevap.onay==seq+4 and 5 not in secenekler(cevap)
    # Eşin sessiz kaldığı açık bağlantıda üç ayrı yoklama ve sonrasında kapanış.
    for _ in range(3):
        cevap,b=es.al(2.5)
        assert cevap.bayrak==16 and cevap.sira==(ack-1)&MASKE and not b
    wait_for(p,lambda:c.sayi('ag_tcp_rst')==1 and c.sayi('ag_tcp_yoklama')==3,seconds=3)
    return gecikme,pencere


def verim(es,adet,olcek,sack=None):
    p,b=es.al()
    sec=secenekler(p)
    assert p.bayrak==2 and 8 in sec and ((3 in sec)==olcek)
    port=p.kaynak_port
    bas=(p.sira+1)&MASKE
    seq=60000
    bas_ms=time.monotonic()
    peer_ts=lambda: 500+int((time.monotonic()-bas_ms)*1000)
    secenek=MSS+(b'\1\3\3\2' if olcek else b'')+ts(peer_ts(),zaman(p)[0])
    if sack:
        assert sec[4]==b'', 'SYN SACK izni'
        secenek+=SACK_IZIN
    pencere=65535 if sack is None else SACK_KAYIP_BOYU
    es.yolla(9001,port,seq-1,bas,18,win=pencere,sec=secenek)
    elde=0
    digest=hashlib.sha256()
    bekleyen=[]
    dongu=bytes((i*37+i//251)&255 for i in range(251*256))
    desen=dongu+dongu
    while True:
        gecen=time.monotonic()-bas_ms
        assert gecen<256, (f'64 MiB aktarımı 0.25 MiB/s eşiğinin altında: '
                           f'{elde}/{adet} bayt, {gecen:.3f} sn, {elde/1048576/gecen:.3f} MiB/s')
        p,b=es.al(8)
        stamp,yanki=zaman(p)
        assert p.hedef_port==9001 and p.onay==seq and yanki>=500
        ofs=(p.sira-bas)&MASKE
        if b:
            if pencere==SACK_KAYIP_BOYU:
                # Yerel eş ilk kesiti bir kez bırakır, sonraki kesitlere pencere açar.
                assert ofs==0 and len(b)==SACK_KAYIP_BOYU, (ofs,len(b))
                pencere=65535
                es.yolla(9001,port,seq,bas,16,win=pencere,sec=ts(peer_ts(),stamp))
                continue
            # Alıcı ilan ettiği pencereye sığan sıra dışı segmenti saklar.
            # ACK yalnız boşluksuz alınan son baytı izler.
            assert ofs+len(b)<=min(adet, elde+(65535 << (2 if olcek else 0)))
            j=ofs%len(dongu)
            assert b==desen[j:j+len(b)], ("TCP yükü farklı",ofs)
            heapq.heappush(bekleyen,(ofs,b))
            while bekleyen and bekleyen[0][0]<=elde:
                baslangic,veri=heapq.heappop(bekleyen)
                if baslangic+len(veri)>elde:
                    digest.update(veri[elde-baslangic:])
                    elde=baslangic+len(veri)
            secenek=ts(peer_ts(),stamp)
            if sack and bekleyen:
                # Bu sabit kayıp izinde kuyruktaki kesitler tek bitişik aralık oluşturur.
                alt=bekleyen[0][0]
                ust=alt
                for j,parca in sorted(bekleyen):
                    if j>ust:
                        break
                    ust=max(ust,j+len(parca))
                secenek+=sack_aralik(bas+alt,bas+ust)
            es.yolla(9001,port,seq,bas+elde,16,win=pencere,sec=secenek)
        if p.bayrak&1:
            assert ofs==adet and elde==adet,(ofs,elde)
            es.yolla(9001,port,seq,bas+elde+1,17,win=65535,sec=ts(peer_ts(),stamp))
            son,b=es.al()
            assert son.bayrak==16 and son.onay==seq+1
            break
    sure=time.monotonic()-bas_ms
    assert not bekleyen
    beklenen=hashlib.sha256()
    for i in range(0,adet,len(dongu)): beklenen.update(dongu[:min(len(dongu),adet-i)])
    assert digest.digest()==beklenen.digest()
    return sure,digest.hexdigest(),port


def sack_kayip_pcap(pcap,port,sack):
    ilk_kesit=None
    tekrar=[]
    sackli_ack=0
    gorulen=bytearray(64*1024*1024)
    tekrar_sayisi=0
    tekrar_bayt=0
    with pcap.open('rb') as f:
        for p in pcap_kayitlari(f):
            if p.protokol!=6 or port not in (p.kaynak_port,p.hedef_port):
                continue
            if p.kaynak!=MAC:
                if 5 in secenekler(p):
                    sackli_ack+=1
                continue
            if p.bayrak&2:
                ilk_kesit=(p.sira+1)&MASKE
            boy=len(p.yuk)-4*(p.yuk[12]>>4)
            if boy and p.sira==ilk_kesit:
                tekrar.append(boy)
            if boy:
                assert ilk_kesit is not None
                ofs=(p.sira-ilk_kesit)&MASKE
                assert ofs+boy<=len(gorulen)
                if any(gorulen[ofs:ofs+boy]):
                    tekrar_sayisi+=1
                    tekrar_bayt+=boy
                gorulen[ofs:ofs+boy]=b'\1'*boy
    assert bool(sackli_ack)==sack, sackli_ack
    assert len(tekrar)>=2 and tekrar[0]==SACK_KAYIP_BOYU, tekrar
    if sack:
        assert tekrar[1]==SACK_KAYIP_BOYU, tekrar
    else:
        assert tekrar[1]>SACK_KAYIP_BOYU, tekrar
    assert tekrar_sayisi==len(tekrar)-1, ('beklenmeyen yeniden iletim', tekrar_sayisi, tekrar)
    print(f'TCP SACK PCAP kip={sack} tekrar={tekrar_sayisi} tekrar_bayt={tekrar_bayt}',flush=True)


def toplu_onay(w):
    disk,nvme,sata=imajlar(w,{})
    pcap=w/'tcp-toplu-onay.pcap'
    with EthernetEs() as hat:
        net=('-netdev',hat.qemu_netdev(),'-device',f'e1000,id=ag0,netdev=n0,mac={MAC.hex(":")}',
             '-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w,disk[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
            c=SurecConsole(w,q,p,seri)
            c.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            while True:
                g=cerceve_oku(hat.al(3))
                if g.tur==2054 and g.yuk[24:28]==KONUK_IP:
                    break
            es=TcpEs(hat,MAC)
            c.run('ag tcp liste',b'TCP baglanti yok\n')
            c.run('ag tcp 1',b'HATA TCP baglanti yok\n')
            c.run('ag tcp 64m',b'TCP 67108864\n')
            c.run('ag tcp bagla 192.0.2.1',b'TCP baglanti basladi\n')
            syn,_=es.al()
            assert syn.bayrak==2
            bas=(syn.sira+1)&MASKE
            port=syn.kaynak_port
            pencere=4*1460
            es.yolla(9001,port,59999,bas,18,win=pencere,sec=MSS)
            for i in range(4):
                paket,yuk=es.al()
                assert paket.sira==(bas+i*1460)&MASKE and len(yuk)==1460
            onek=f'TCP yuva yerel uzak cwnd esik ucus tekrar 1 {port} 9001 '
            c.run('ag tcp liste',(onek+f'14600 65535 {pencere} 0\n').encode())
            son=(bas+pencere)&MASKE
            once=c.sayi('ag_tcp_tekrar')
            # VM dururken ACK grubu yerel QEMU hattında kuyruklanır.
            q.call('stop')
            for _ in range(3):
                es.yolla(9001,port,60000,bas,16,win=pencere)
            es.yolla(9001,port,60000,son,16,win=pencere)
            q.call('cont')
            paket,yuk=es.al()
            assert (paket.sira,len(yuk))==(son,1460), (paket.sira,son,len(yuk))
            assert c.sayi('ag_tcp_tekrar')==once, 'tam ACK sonrasında eski yeniden iletim'
            def pencere_oku(satir):
                cikti=re.fullmatch(re.escape(onek)+r'16060 65535 (\d+) 0\n',satir.decode())
                assert cikti and 1460<=int(cikti[1])<=pencere, satir
            c.run('ag tcp 1',pencere_oku)
            c.shutdown()
        with pcap.open('rb') as f:
            akis=[v for v in pcap_kayitlari(f) if v.protokol==6 and port in (v.kaynak_port,v.hedef_port)]
        ack=[v.onay for v in akis if v.kaynak!=MAC and v.bayrak==16]
        assert ack==[bas,bas,bas,son], ack
        print('TCP TOPLU ACK OK üç kopya ve bir tam ACK, ardından yeni segment, tekrar 0',flush=True)
        print('TCP RENO OK yavaş başlangıç cwnd 14600/16060, eşik 65535',flush=True)


PROFIL_SAYACLARI = ('ag_tx_sayi','ag_rx_sayi','ag_tx_bildirim','ag_rx_bildirim','ag_profil_rx','ag_profil_tcp','ag_tcp_tekrar')


def kos(w,kip,model='e1000',toplu_dogrula=False,ornekle=False,azami_sure=None):
    disk,nvme,sata=imajlar(w,{})
    pcap=w/f'tcp-{kip}.pcap'
    # SACK kâhini tek kaybı kendisi üretir. Konak UDP kuyruğunun ek
    # çerçeve düşürmesini önlemek için iki yerel ucu Unix soketine bağla.
    with EthernetEs(dizin=w if kip in ('sackli','sacksiz') else None) as hat:
        net=('-netdev',hat.qemu_netdev(),'-device',f'{model},id=ag0,netdev=n0,mac={MAC.hex(":")}',
             '-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w,disk[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
            c=SurecConsole(w,q,p,seri)
            c.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            while True:
                g=cerceve_oku(hat.al(3))
                if g.tur==2054 and g.yuk[24:28]==KONUK_IP: break
            es=TcpEs(hat,MAC)
            # [D-853] E4e-2b: TCP yolunun ilk kullanımı ölçüm DIŞINDA — kip yapılandırmasından önce varsayılan ayarla
            # (iki yönlü 64 KB) bir dış aktarım. pcap çözümlemesi ölçülen akışı kaynak portuyla seçer.
            c.run('ag tcp bagla 192.0.2.1',b'TCP baglanti basladi\n')
            aktar(es,65536,600)   # varsayılan kip: iki yönlü 64 KB (tcp_kayip yardımcısı)
            wait_for(p,lambda:c.sayi('ag_tcp_bitti')==1,seconds=9)
            heap,bos=c.heap(),c.bos_cerceve()
            olcum_port=None
            if kip=='secenek':
                c.run('ag tcp sessiz',b'TCP sessiz 9001\n')
                gecikme,pencere=secenek(es,c,p,q)
            else:
                olcek=kip!='olceksiz'
                sack=None if kip not in ('sackli','sacksiz') else kip=='sackli'
                if not olcek: c.run('ag tcp olcek kapat',b'TCP olcek kapali\n')
                c.run('ag tcp 64m',b'TCP 67108864\n')
                profil=toplu_dogrula or os.environ.get('KEMGU_TCP_PROFIL')=='1'
                if profil:
                    c.run('ag tcp profil',b'TCP PROFIL\n')
                    taban={ad:c.sayi(ad) for ad in PROFIL_SAYACLARI}
                if ornekle:
                    c.run('profil baslat')
                c.run('ag tcp bagla 192.0.2.1',b'TCP baglanti basladi\n')
                ilk=cpu_s(p)
                py_ilk=time.process_time()
                sure,h,olcum_port=verim(es,64*1024*1024,olcek,sack)
                py_cpu=time.process_time()-py_ilk
                cpu=None if ilk is None else cpu_s(p)-ilk
                wait_for(p,lambda:c.sayi('ag_tcp_bitti')==2,seconds=9)
                if ornekle:
                    c.run('profil durdur')
                if profil:
                    fark={ad:c.sayi(ad)-taban[ad] for ad in PROFIL_SAYACLARI}
                    hz=c.sayi('bm_cevrim_us')*1000000
                    assert hz>0 and all(fark[ad]>0 for ad in PROFIL_SAYACLARI[:-1]), (hz,fark)
                    if toplu_dogrula:
                        assert 4*fark['ag_tx_bildirim']<=fark['ag_tx_sayi'], ('toplu TX',model,fark)
                        assert 2*fark['ag_rx_bildirim']<=fark['ag_rx_sayi'], ('toplu RX',model,fark)
                    for ad in ('ag_profil_rx','ag_profil_tcp'):
                        fark[ad]=round(fark[ad]/hz,3)
                    print('TCP PROFIL', model,kip,'KONAK_CPU',round(py_cpu,3),'KONUK saniye ve halkalar',fark,flush=True)
            son=c.heap(),c.bos_cerceve()
            assert son==(heap,bos), (kip,(heap,bos),son)
            if ornekle and kip != 'secenek':
                # Ölçümün ekran dökümü, aktarımın heap denetiminden sonra alınır.
                rapor = []
                c.run('profil oku', rapor.append)
                (w/'tcp-profil.seri').write_bytes(rapor[0])
            c.shutdown()
        with pcap.open('rb') as f:
            paketler=pcap_kayitlari(f)
            if kip=='secenek':
                assert sum(v.protokol==6 and v.kaynak==MAC for v in paketler)>=5
            else:
                tel=tcp_akimi(paketler,9001,True,MAC,olcum_port)
                assert len(tel)==64*1024*1024 and hashlib.sha256(tel).hexdigest()==h
        if kip=='secenek':
            print(f'TCP SECENEK OK ACK {gecikme:.3f}s, pencere {pencere}, keepalive=3 heap={heap} boş={bos}',flush=True)
        else:
            assert 64/sure>=.25
            if sack is not None:
                sack_kayip_pcap(pcap,olcum_port,sack)
            if azami_sure is not None:
                assert sure <= azami_sure, ('64 MiB süre bütçesi', sure, azami_sure)
            print(f'TCP VERIM OK {kip} 64 MiB süre={sure:.3f}s hız={64/sure:.3f} MiB/s QEMU_CPU={cpu} SHA256={h} heap={heap} boş={bos}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin',type=Path)
    parser.add_argument('kip',choices=('secenek','olcekli','olceksiz','toplu','sackli','sacksiz'))
    parser.add_argument('--model',choices=('e1000','virtio-net-pci'),default='e1000')
    parser.add_argument('--toplu-dogrula',action='store_true',help='DMA bildirimlerinin toplandığını doğrula')
    parser.add_argument('--ornekle', action='store_true', help='kesilen konuk adreslerini seri dosyaya yaz')
    parser.add_argument('--azami-sure', type=float, help='64 MiB için bu makinede seçilen saniye sınırı')
    parser.add_argument('--tekrar',type=int,default=1,help='aynı çekirdeği ayrı VM örneklerinde ölç')
    a=parser.parse_args()
    if a.tekrar<1:
        parser.error('--tekrar pozitif olmalı')
    if a.azami_sure is not None and (a.azami_sure <= 0 or a.kip not in ('olcekli', 'olceksiz')):
        parser.error('--azami-sure pozitif olmalı ve yalnız 64 MiB kiplerinde kullanılabilir')
    for _ in range(a.tekrar):
        if a.kip=='toplu':
            toplu_onay(a.dizin.resolve())
        else:
            kos(a.dizin.resolve(),a.kip,a.model,a.toplu_dogrula,a.ornekle,a.azami_sure)
            if a.ornekle and a.kip != 'secenek':
                subprocess.run([
                    sys.executable, 'tools/kapi/profil_rapor.py',
                    a.dizin/'k.elf', a.dizin/'tcp-profil.seri',
                ], check=True)
