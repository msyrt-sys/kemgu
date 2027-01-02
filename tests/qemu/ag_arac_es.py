"""DNS, komşu tablosu, açık TCP ve UDP uçları ve NIC sayaçları için bağımsız ham Ethernet eşi."""
from pathlib import Path
from queue import Queue
import re
import sys
import threading

from ag_arac_kahin import komut, dinleyici_bekle, MAC
from bekle import bekle
from ag_es import EthernetEs, TcpEs, ES_IP, ES_MAC, KONUK_IP, dhcp_secenekleri, dns_a_yanit, ethernet, ipv4, udp
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    disk,nvme,sata=imajlar(w,{ad+'.elf':(w/(ad+'.elf')).read_bytes() for ad in ('ag','nc','cozumle')})
    udp_yanit=Queue()
    tcp_gelen=Queue()
    hatalar=[]
    sorgular=[]
    dhcp_izi=[]
    pcap=w/'arac-dgram.pcap'
    with EthernetEs(dizin=w) as hat:
        dur=threading.Event()
        def tel():
            try:
                while not dur.is_set():
                    try: ham=hat.al(.1)
                    except TimeoutError: continue
                    v=cerceve_oku(ham)
                    if v.kaynak!=MAC: continue
                    if v.protokol==17 and v.hedef_port==53:
                        b=v.yuk[8:]
                        assert b[12:]==b'\x05ornek\x04test\0\0\1\0\1'
                        yan=dns_a_yanit(b,bytes((198,51,100,17)),60)
                        sorgular.append(b)
                        hat.gonder(ethernet(MAC,ES_MAC,2048,ipv4(ES_IP,KONUK_IP,17,udp(ES_IP,KONUK_IP,53,v.kaynak_port,yan))))
                    elif v.protokol==6: tcp_gelen.put(v)
                    elif v.protokol==17 and v.hedef_port==18811: udp_yanit.put(v.yuk[8:])
                    else:
                        cevap=hat.yanit(ham)
                        if cevap:
                            hat.gonder(cevap)
                            if (v.kaynak_port, v.hedef_port) == (68, 67):
                                dhcp_izi.append((hat.konuk, len(ham), len(cevap)))
            except Exception as exc: hatalar.append(exc)
        t=threading.Thread(target=tel)
        t.start()
        try:
            net=('-netdev',hat.qemu_netdev(),'-device',f'e1000,id=n,netdev=n0,mac={MAC.hex(":")}',
                 '-object',f'filter-dump,id=f0,netdev=n0,file={pcap}')
            with boot(w,disk[0],nvme,sata,ag_aygitlari=net) as (q,p,seri):
                c=SurecConsole(w,q,p,seri)
                def kira():
                    if hatalar:
                        raise RuntimeError("Ethernet eşi durdu") from hatalar[0]
                    return int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little'), dhcp_izi.copy()
                bekle('DHCP kira durumu ve geri gönderilen paketler', kira,
                      lambda s: s[0]==3, sure=15, surec=p)
                once=c.heap(),c.bos_cerceve()
                assert b'198.51.100.17\n' in komut(c,'cozumle ornek.test')
                # Sorgu bitti, yerel kapı 0: kapı 0'a gelen aynı kimlikli yanıt önbelleğe yazılmamalı.
                sahte=dns_a_yanit(sorgular[0],bytes((203,0,113,66)),60)
                for _ in range(2):
                    hat.gonder(ethernet(MAC,ES_MAC,2048,ipv4(ES_IP,KONUK_IP,17,udp(ES_IP,KONUK_IP,53,0,sahte))))
                assert b'198.51.100.17\n' in (s:=komut(c,'cozumle ornek.test')),s
                assert b'192.0.2.1 '+ES_MAC.hex(':').encode() in komut(c,'ag arp')
                komut(c,'ag yanki')
                def say():
                    s=komut(c,'ag arayuzler')
                    for y in (b'IPv4 192.0.2.2/24',b'gecit 192.0.2.1',b'DNS 192.0.2.1',b'NTP 192.0.2.1'): assert y in s
                    return tuple(map(int,re.search(rb'RX TX (\d+) (\d+)',s).groups()))
                once_say=say()
                for i in range(8):
                    veri=b'ARACSAY'+bytes([i])
                    hat.gonder(ethernet(MAC,ES_MAC,2048,ipv4(ES_IP,KONUK_IP,17,udp(ES_IP,KONUK_IP,18811,9000,veri))))
                    assert udp_yanit.get(timeout=3)==veri
                assert say()==(once_say[0]+8,once_say[1]+8)
                assert b'pid=' in komut(c,'baslat nc -d -z 20000 9143 &')
                dinleyici_bekle(c, 9143)
                assert b'TCP 0.0.0.0:9143 0.0.0.0:0 durum 1' in komut(c,'ag baglantilar')
                es=TcpEs(hat,MAC)
                es.yolla(28811,9143,2048,0,2)
                v=tcp_gelen.get(timeout=3); assert (v.bayrak,v.onay)==(18,2049)
                ack=v.sira+1
                es.yolla(28811,9143,2049,ack,16)
                s=komut(c,'ag baglantilar')
                assert b'UDP 0.0.0.0:9000 0.0.0.0:0 durum 1' in s,s
                assert re.search(rb'TCP 192\.0\.2\.2:9143 192\.0\.2\.1:28811 durum [456]\nTX RX kuyruk 0 0\n',s),s
                es.yolla(28811,9143,2049,ack,17)
                while True:
                    v=tcp_gelen.get(timeout=4)
                    if v.bayrak&1:
                        es.yolla(28811,9143,2050,v.sira+1,16); break
                wait_for(p,lambda:c.bos_cerceve()==once[1],seconds=8)
                ilk=seri.stat().st_size
                c.input('nc -z 200 192.0.2.1 9148')
                wait_for(p,lambda:b'KABUK_HAZIR\n' in seri.read_bytes()[ilk:],seconds=4)
                hata=seri.read_bytes()[ilk:]
                assert b'nc: baglanti -110\n' in hata and b'cikis=1]' in hata,hata
                print('araç eş heap/boş çerçeve',once,(c.heap(),c.bos_cerceve()),flush=True)
        finally:
            dur.set();t.join(3)
        assert not hatalar and not t.is_alive(),hatalar
    with pcap.open('rb') as f: paketler=list(pcap_kayitlari(f))
    # Aynı işlem kimliğinde DISCOVER/OFFER/REQUEST/ACK telde sırasıyla görünür.
    dhcp = [(p.yuk[12:16], dhcp_secenekleri(p.yuk[8:])[53][0]) for p in paketler
            if (p.kaynak_port, p.hedef_port) in ((67,68), (68,67))]
    for kimlik, tur in dhcp:
        if tur == 1:
            turler = iter(t for k,t in dhcp if k==kimlik)
            if all(beklenen in turler for beklenen in (1,2,3,5)):
                break
    else:
        raise AssertionError(f'DHCP kira alışverişi eksik: {dhcp}')
    print('DHCP işlem ve paket türleri', [(k.hex(),t) for k,t in dhcp], flush=True)
    assert sum(p.protokol==17 and p.kaynak_port==9000 and p.hedef_port==18811 for p in paketler)==8
    assert sum(p.protokol==17 and p.hedef_port==53 for p in paketler)==1
    assert any(p.protokol==6 and p.kaynak_port==9143 and p.hedef_port==28811 and p.bayrak==18 for p in paketler)
    print('✓ DNS kullanıcı ELF, ARP, TCP/UDP tablosu ve eşte RX/TX tam +8')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
