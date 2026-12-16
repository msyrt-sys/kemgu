"""Kısa DHCP kirasını gerçek e1000 bağlantısında yeniler ve adres değişimini ölçer."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from threading import Event

from ag_es import EthernetEs, ES_IP, ES_MAC, KONUK_IP, dhcp_secenekleri, dhcp_yanit
from bekle import bekle
from dalga12_kahin import boot
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole


YENI_IP = bytes((192, 0, 2, 33))


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    pcap = w / 'dhcp-kira.pcap'
    dur, yeni, yenilendi = Event(), Event(), Event()
    with EthernetEs() as es, ThreadPoolExecutor(1) as havuz:
        def es_kos():
            while not dur.is_set():
                try:
                    ham = es.al(.1)
                except TimeoutError:
                    continue
                p = cerceve_oku(ham)
                if (p.kaynak_port, p.hedef_port) != (68, 67):
                    if (yanit := es.yanit(ham)) is not None:
                        es.gonder(yanit)
                    continue
                sec = dhcp_secenekleri(p.yuk[8:])
                yenileme = sec[53] == b'\x03' and 50 not in sec and p.ip_hedef == ES_IP
                adres = YENI_IP if yeni.is_set() else KONUK_IP
                yanit = dhcp_yanit(p, ES_IP, ES_MAC, adres, 12 if yenileme else 8)
                if yanit is not None:
                    es.gonder(yanit)
                    if yenileme:
                        yenilendi.set()

        islem = havuz.submit(es_kos)
        ag = ('-netdev', es.qemu_netdev(), '-device', 'e1000,id=ag0,netdev=n0',
              '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        try:
            with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
                c = SurecConsole(w, q, p, seri)

                def durum():
                    if islem.done():
                        islem.result()
                    dhcp = int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little')
                    ip = int.from_bytes(c.mem(c.sayi('ag_l3_alan')+8, 8), 'little')
                    return dhcp, ip.to_bytes(4, 'big')

                bekle('ilk DHCP kirası', durum, lambda v: v == (3, KONUK_IP),
                      sure=15, surec=p)
                bekle('DHCP T1 unicast ACK işlendi', durum,
                      lambda v: yenilendi.is_set() and v == (3, KONUK_IP),
                      sure=7, surec=p)
                q.call('set_link', {'name': 'ag0', 'up': False})
                bekle('bağlantı kapalıyken adres bırakıldı', durum,
                      lambda v: v[1] == bytes(4), sure=15, surec=p)
                yeni.set()
                q.call('set_link', {'name': 'ag0', 'up': True})
                bekle('yeni DHCP kirası', durum, lambda v: v == (3, YENI_IP),
                      sure=15, surec=p)
                c.run('ag durum', b'DHCP 3 ip 192.0.2.33 dns 192.0.2.1 ntp 192.0.2.1\nAG DURUM bagli\n')
                c.run('rota', b'127.0.0.0/8 0.0.0.0 lo\n192.0.2.0/24 0.0.0.0 eth0\n0.0.0.0/0 192.0.2.1 eth0\n')
                c.shutdown()
        finally:
            dur.set()
            islem.result()

    with pcap.open('rb') as f:
        paketler = [(p, p.yuk[8:], dhcp_secenekleri(p.yuk[8:])) for p in pcap_kayitlari(f)
                    if (p.kaynak_port, p.hedef_port) in ((67, 68), (68, 67))]
    ack = [(i, b[4:8], b[16:20]) for i, (_, b, sec) in enumerate(paketler)
           if sec.get(53) == b'\x05']
    assert [ip for _, _, ip in ack] == [KONUK_IP, KONUK_IP, YENI_IP], ack
    assert len({xid for _, xid, _ in ack}) == 3, ack
    orta, xid, _ = ack[1]
    assert any(p.ip_hedef == ES_IP and b[4:8] == xid and b[12:16] == KONUK_IP
               and sec.get(53) == b'\x03' and 50 not in sec
               for p, b, sec in paketler[ack[0][0]+1:orta]), paketler
    assert any(sec.get(53) == b'\x01' and b[4:8] == ack[2][1]
               for _, b, sec in paketler[orta+1:ack[2][0]]), paketler
    print('DHCP 8 sn kira, unicast T1 ve bağlantı açılınca 192.0.2.33 doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
