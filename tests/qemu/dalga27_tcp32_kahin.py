"""Yerel 32 TCP eşi, hizmet sırası, bağımsız tel ve QMP tablo ölçümü."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import re
import socket
import sys

from ag_http_kahin import HttpKonsol
from bekle import bekle
from dalga12_kahin import boot, wait_for
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar


def al(bag, n):
    veri = bytearray()
    while len(veri)<n:
        akis = bag.recv(n-len(veri))
        assert akis, (len(veri), n)
        veri.extend(akis)
    return bytes(veri)


def konuk(w):
    usb, nvme, sata = imajlar(w, {})
    tel = w/'tcp32.pcap'
    ag = ('-netdev', 'user,id=n0,hostfwd=tcp:127.0.0.1:0-10.0.2.15:9001',
          '-device', 'e1000,netdev=n0', '-object', f'filter-dump,id=tel,netdev=n0,file={tel}')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'),4),'little')==3, seconds=15)
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001', yon)[1])
        aktif = lambda: int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'], 4), 'little')
        c.run('ag tcp dinle 32', b'TCP dinle 9001 32\n')
        with ExitStack() as yigma:
            soketler = []
            for i in range(32):
                bag = yigma.enter_context(socket.create_connection(('127.0.0.1', port), timeout=7))
                soketler.append(bag)
                bag.sendall(bytes([i]))
                assert al(bag, 1) == bytes([i])
                wait_for(p, lambda: aktif()==i+1, seconds=5)
            assert aktif() == 32
            # İlk istemci okumayı geciktirirken diğerlerinin hizmet alması gerekir.
            agir = bytes(range(256))*256
            soketler[0].sendall(agir)
            def aktar(i):
                veri = bytes([i])*1973 + i.to_bytes(2, 'big')
                soketler[i].sendall(veri)
                assert al(soketler[i], len(veri)) == veri, i
            with ThreadPoolExecutor(max_workers=31) as havuz:
                for f in [havuz.submit(aktar,i) for i in range(1,32)]:
                    f.result(12)
            assert al(soketler[0], len(agir)) == agir
            # 33. bağlantının kurulmuş tablonun başına yazmamasını yerel telde gör.
            with socket.create_connection(('127.0.0.1',port), timeout=5) as fazla:
                fazla.sendall(b'33')
                try:
                    assert fazla.recv(1) == b''
                except ConnectionResetError:
                    pass
            assert aktif() == 32
            for bag in soketler:
                bag.shutdown(socket.SHUT_WR)
            for bag in soketler:
                assert bag.recv(1) == b''
        bekle('32 TCP yuvası kapandı', aktif, lambda n: n==0, sure=25, surec=p)
        c.shutdown()
    with tel.open('rb') as f:
        ses = list(pcap_kayitlari(f))
    syn_ack = {x.hedef_port for x in ses if x.protokol==6 and x.kaynak_port==9001 and x.bayrak&18==18}
    assert len(syn_ack)==32, syn_ack
    print('TCP: 32 SYN-ACK, tıkanan istemcinin yanında 31 yanıt, QMP 32 → 0')


if __name__ == '__main__':
    konuk(Path(sys.argv[1]).resolve())
