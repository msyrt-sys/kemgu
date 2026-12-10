"""Sekiz bir baytlık yazmada Nagle ve gecikmeli ACK'yi ayrı ayrı say."""
from pathlib import Path
import sys

from ag_es import EthernetEs, KONUK_IP, TcpEs
from ag_tcp_kahin import MAC, MASKE, MSS
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole

PORT = 9001
VERI = b'abcdefgh'


class Akis:
    def __init__(self, c, es, port):
        self.c, self.es, self.port = c, es, port
        self.seq = 70001
        es.yolla(port,PORT,self.seq-1,0,2,sec=MSS)
        p,b = es.al()
        assert (p.bayrak,p.onay,b)==(18,self.seq,b''), (p,b)
        self.ack = (p.sira+1)&MASKE
        self.yolla(16)

    def yolla(self, bayrak, veri=b''):
        self.es.yolla(self.port,PORT,self.seq,self.ack,bayrak,veri)
        self.seq += len(veri)

    def al(self, sure=3):
        p,b = self.es.al(sure)
        assert (p.kaynak_port,p.hedef_port)==(PORT,self.port)
        return p,b

    def birak(self):
        self.yolla(4)
        wait_for(self.c.p,lambda:self.c.sayi('ag_tcp_etkin')==0,seconds=3)


def nagle(c, es, acik):
    t = Akis(c,es,24001 if acik else 24000)
    alinan = bytearray()
    for i,b in enumerate(VERI):
        t.yolla(24,bytes([b]))
        p,yuk=t.al()
        assert p.onay==t.seq, (i,p,yuk)
        assert yuk==(b'' if acik and i>0 else bytes([b])), (acik,i,yuk)
        alinan.extend(yuk)
    t.ack=(t.ack+len(alinan))&MASKE
    t.yolla(16)
    if acik:
        p,yuk=t.al()
        assert p.sira==t.ack and yuk==VERI[1:], (p,yuk)
        alinan.extend(yuk)
        t.ack=(t.ack+len(yuk))&MASKE
        t.yolla(16)
    assert alinan==VERI
    t.birak()
    return t.port


def gecikmeli(c, es, acik):
    t = Akis(c,es,24003 if acik else 24002)
    for i,b in enumerate(VERI):
        t.yolla(24,bytes([b]))
        if acik and i%2==0:
            try:
                p,yuk=t.al(.009)
            except TimeoutError:
                continue
            raise AssertionError(('erken ACK',p.onay,yuk))
        p,yuk=t.al()
        assert not yuk and p.bayrak==16 and p.onay==t.seq,(i,p,yuk)
    t.birak()
    return t.port


def kos(w):
    usb,nvme,sata=imajlar(w,{})
    pcap=w/'kucuk.pcap'
    with EthernetEs() as hat:
        net=('-netdev',hat.qemu_netdev(),'-device',f'e1000,netdev=n0,mac={MAC.hex(":")}',
             '-object',f'filter-dump,id=tel,netdev=n0,file={pcap}')
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
            c=SurecConsole(w,q,p,seri)
            c.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            while True:
                cerceve=cerceve_oku(hat.al(3))
                if cerceve.tur==2054 and cerceve.yuk[24:28]==KONUK_IP:
                    break
            es=TcpEs(hat,MAC)
            c.run('ag tcp nagle ara',b'HATA ag tcp dinle/bagla/durum/liste/<yuva>/nagle/gecikmeli\n')
            c.run('ag tcp dinle',b'TCP dinle 9001\n')
            c.run('ag tcp gecikmeli kapat',b'TCP gecikmeli kapali\n')
            c.run('ag tcp nagle kapat',b'TCP nagle kapali\n')
            nagle_kapali=nagle(c,es,False)
            c.run('ag tcp nagle ac',b'TCP nagle acik\n')
            nagle_acik=nagle(c,es,True)
            c.run('ag tcp sessiz',b'TCP sessiz 9001\n')
            ack_kapali=gecikmeli(c,es,False)
            c.run('ag tcp gecikmeli ac',b'TCP gecikmeli acik\n')
            ack_acik=gecikmeli(c,es,True)
            c.shutdown()
    with pcap.open('rb') as f:
        giden=[p for p in pcap_kayitlari(f) if p.kaynak==MAC and p.protokol==6]
    nagle_paketleri = tuple(
        sum(len(p.yuk)>4*(p.yuk[12]>>4) for p in giden if p.hedef_port==port)
        for port in (nagle_kapali,nagle_acik)
    )
    ack_paketleri = tuple(
        sum(p.bayrak==16 and p.onay>70001 for p in giden if p.hedef_port==port)
        for port in (ack_kapali,ack_acik)
    )
    assert nagle_paketleri==(8,2) and ack_paketleri==(8,4),(nagle_paketleri,ack_paketleri)
    print(f'TCP KÜÇÜK YAZMA PCAP Nagle {nagle_paketleri}, gecikmeli ACK {ack_paketleri}',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
