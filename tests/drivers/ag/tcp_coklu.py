"""Gerçek kabuk, sekiz slirp akışı ve yeniden kullanılan TCP tablosu."""

from contextlib import ExitStack
from pathlib import Path
import re
import socket
import sys
from time import monotonic, sleep

from ag_arac_kahin import komut
from bekle import bekle
from dalga12_kahin import boot
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def yuk(no):
    return bytes((no * 13 + i * 37 + i // 251) & 255 for i in range(8193))


def al(es):
    veri = bytearray()
    while parca := es.recv(4096):
        veri.extend(parca)
        assert len(veri) <= 8193, len(veri)
    return bytes(veri)


def kos(w):
    usb, nvme, sata = imajlar(w, {'tcpcoklu.elf': (w / 'tcpcoklu.elf').read_bytes()})
    pcap = w / 'tcp-coklu.pcap'
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,netdev=n0',
           '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')

    with socket.socket() as dinle:
        dinle.bind(('127.0.0.1', 0))
        dinle.listen()
        dinle.settimeout(30)
        port = dinle.getsockname()[1]
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)

            def say(ad, boy=4):
                return int.from_bytes(c.mem(c.symbols[ad], boy), 'little')

            bekle('DHCP bağlı', lambda: int.from_bytes(c.mem(say('ag_l5', 8), 4), 'little'),
                  lambda durum: durum == 3, sure=15, surec=p)
            komut(c, 'cd /diskler/usb0p2/bin')
            cerceve = c.bos_cerceve()

            def baslat(i):
                satir = komut(c, f'baslat tcpcoklu {i} {port} &')
                pid = re.search(rb'^pid=(\d+)$', satir, re.M)
                assert pid, satir
                return int(pid[1])

            with ExitStack() as yigin:
                esler = []
                pidler = []
                for i in range(8):
                    pidler.append(baslat(i))
                    es, _ = dinle.accept()
                    yigin.enter_context(es)
                    es.settimeout(15)
                    esler.append(es)

                # Slirp accept, konuk SYN-ACK'i işlemeden önce dönebilir.
                bekle('sekiz TCP yuvası etkin', lambda: say('ag_tcp_etkin'),
                      lambda n: n == 8, sure=15, surec=p)
                c.expected = c.output()
                c.run(f'baslat tcpcoklu 8 {port} &', b'HATA surec tablosu dolu\n')
                assert (etkin := say('ag_tcp_etkin')) == 8, etkin
                for i, es in enumerate(esler):
                    assert (veri := al(es)) == yuk(i), (i, len(veri))
                for i, es in enumerate(esler):
                    es.sendall(yuk(i)[::-1][:4096])
                # Altıncı bağda eş 17 sn susar: yarı kapatma, okuma ucunu FIN_WAIT_2
                # süresine (15 sn) bağlamamalı.
                gec = monotonic()+17
                for i, es in sorted(enumerate(esler), key=lambda x: x[0] == 6):
                    if i == 6:
                        sleep(max(0, gec-monotonic()))
                    es.sendall(yuk(i)[::-1][4096:])
                    es.shutdown(socket.SHUT_WR)

            bekle('sekiz TCP yuvası iade edildi', lambda: say('ag_tcp_etkin'),
                  lambda n: n == 0, sure=20, surec=p)
            for pid in pidler:
                assert f'pid={pid} cikis=0]'.encode() in komut(c, f'bekle {pid}')
            bekle('sekiz süreç çerçeveleri iade etti', c.bos_cerceve,
                  lambda n: n == cerceve, sure=10, surec=p)
            pid = baslat(8)
            es, _ = dinle.accept()
            with es:
                es.settimeout(15)
                assert al(es) == yuk(8)
                es.sendall(yuk(8)[::-1])
                es.shutdown(socket.SHUT_WR)
            bekle('yeniden kullanılan TCP yuvası iade edildi', lambda: say('ag_tcp_etkin'),
                  lambda n: n == 0, sure=20, surec=p)
            assert f'pid={pid} cikis=0]'.encode() in komut(c, f'bekle {pid}')
            bekle('son süreç çerçeveleri iade etti', c.bos_cerceve,
                  lambda n: n == cerceve, sure=10, surec=p)
            c.expected = c.output()
            for i in range(9):
                assert c.expected.count(f'COKLU OK {i}\n'.encode()) == 1, c.expected
            c.shutdown()

    with pcap.open('rb') as f:
        tcp = [p for p in pcap_kayitlari(f) if p.protokol == 6]
    akislar = {p.kaynak_port for p in tcp if p.hedef_port == port and p.bayrak & 2}
    assert len(akislar) == 9, akislar
    for istemci in akislar:
        for kaynak, hedef in ((istemci, port), (port, istemci)):
            assert any(p.kaynak_port == kaynak and p.hedef_port == hedef and
                       p.bayrak & 1 for p in tcp), (kaynak, hedef)
    print('TCP çoklu: 8 eşzamanlı, 9 tam çift yön aktarım ve FIN, 0 etkin yuva')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
