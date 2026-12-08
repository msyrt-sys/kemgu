"""Bağımsız Ethernet eşi en uzun IPv4 yolunu ve loopback çıkışını ölçer."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import struct
import sys

from ag_es import EthernetEs, ES_IP, ES_MAC, KONUK_IP, arp, ethernet, ipv4, yankilama
from ag_l3_kahin import ping
from dalga12_kahin import boot
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole


MAC = bytes.fromhex('525400170025')
DIGER_IP = bytes((192, 0, 2, 3))
DIGER_MAC = bytes.fromhex('520000000003')
HEDEF = bytes((198, 51, 100, 7))


def kos(w):
    usb, nvme, sata = imajlar(w, {'ping.elf': (w/'ping.elf').read_bytes()})
    yol = w/'rota.pcap'
    with EthernetEs() as es:
        arg = ('-netdev', es.qemu_netdev(), '-device', f'e1000,netdev=n0,mac={MAC.hex(":")}',
               '-object', f'filter-dump,id=f0,netdev=n0,file={yol}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=arg) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            c.run('ag ayarla 192.0.2.2/24 0.0.0.0', b'AG AYAR OK\n')
            c.run('rota bak 198.51.100.7', b'HATA rota yok\n')
            c.run('rota bak 127.0.0.1', b'127.0.0.0/8 0.0.0.0 lo\n')
            ping(c,'127.0.0.1',1)
            c.run('rota ekle 198.51.100.7/24 192.0.2.1 eth0', b'HATA rota ag veya gecit araligi\n')
            c.run('rota ekle 198.51.100.0/24 192.0.2.1 eth0')
            c.run('rota ekle 198.51.100.7/32 192.0.2.3 eth0')
            c.run('rota bak 198.51.100.7', b'198.51.100.7/32 192.0.2.3 eth0\n')

            def es_cevap(ip, mac):
                for _ in range(12):
                    cer = cerceve_oku(es.al(5))
                    if cer.tur == 2054 and cer.yuk[6:8] == b'\0\1' and cer.yuk[24:28] == ip:
                        es.gonder(ethernet(MAC, mac, 2054, arp(2, mac, ip, MAC, KONUK_IP)))
                    if cer.protokol == 1 and cer.icmp_tur == 8 and cer.ip_hedef == HEDEF:
                        assert cer.hedef == mac, cer
                        kim, sira = struct.unpack_from('!HH',cer.yuk,4)
                        es.gonder(ethernet(MAC,mac,2048,ipv4(HEDEF,KONUK_IP,1,yankilama(0,kim,sira,cer.yuk[8:]))))
                        return
                raise AssertionError('seçilen yolda ICMP isteği yok')

            with ThreadPoolExecutor(1) as t:
                for i, (ip, mac) in enumerate(((DIGER_IP,DIGER_MAC),(ES_IP,ES_MAC))):
                    if i:
                        c.run('rota sil 198.51.100.7/32 eth0')
                        c.run('rota bak 198.51.100.7', b'198.51.100.0/24 192.0.2.1 eth0\n')
                    olan = t.submit(es_cevap,ip,mac)
                    ping(c,'198.51.100.7',1)
                    olan.result()
            c.run('rota sil 198.51.100.0/24 eth0')
            c.run('rota bak 198.51.100.7', b'HATA rota yok\n')
            c.shutdown()
        with yol.open('rb') as f:
            cikis = [cer for cer in pcap_kayitlari(f) if cer.kaynak == MAC and cer.icmp_tur == 8]
        assert [(cer.ip_hedef,cer.hedef) for cer in cikis] == [(HEDEF,DIGER_MAC),(HEDEF,ES_MAC)]
    print('IPv4 rota QEMU: lo, /32 ve /24 çıkışları ve iki ayrı ARP ağ geçidi doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
