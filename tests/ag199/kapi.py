"""Ağ komutlarını ve gerçek virtqueue bildirimlerini say. KVM süresi eşik değildir."""
import os
from concurrent.futures import ThreadPoolExecutor
import socket
from pathlib import Path
from tempfile import TemporaryDirectory

import alis
import intel
import model
from arm_ramfb_kahin import kabuk_ac
from surec_elf import derle
from olcum import AG, KISA, UZUN, konuk, program
from say import oku


def sinir(uzun, ag, adet, say):
    # Python: ceil(32768/1460)=23, ceil(4194304/1460)=2873.
    # PCAP yalnız veri. QMP tüm oturum (17 yankı ve uzun işte kısa iş dahil).
    alt, ust, komut, paket, bildirim = ((2873, 3200, 50000000, 3300, 600) if uzun
                                        else (23, 25, 600000, 72, 48))
    return (0 < ag <= komut and alt <= adet <= ust and
            adet < say['av_tx_paket'] <= paket and
            0 < say['av_tx_bildirim'] <= min(bildirim, say['av_tx_paket']) and
            0 <= say['av_rx_bildirim'] <= paket and
            say['av_rx_tek'] == 18 + int(uzun) and say['av_rx_tutulan'] == 0)


def denetle(uzun, ag, adet, say):
    assert sinir(uzun, ag, adet, say), (ag, adet, say)
    for k in (0, 50000001 if uzun else 600001):
        assert not sinir(uzun, k, adet, say)
    for n in ((2872, 3201) if uzun else (22, 26)):
        assert not sinir(uzun, ag, n, say)
    for ad, deger in [('av_tx_bildirim', 0), ('av_tx_bildirim', 601 if uzun else 49),
                      ('av_tx_paket', 3301 if uzun else 73), ('av_rx_bildirim', 3301 if uzun else 73),
                      ('av_rx_tek', 17), ('av_rx_tutulan', 1)]:
        assert not sinir(uzun, ag, adet, {**say, ad: deger})


def iki_akis(s):
    with s.accept()[0] as a, s.accept()[0] as b:
        for i in range(5):
            for bag, fark in ((a, 0), (b, 127)):
                bag.settimeout(15)
                veri = bytearray()
                while len(veri) < 16384:
                    parca = bag.recv(16384-len(veri))
                    assert parca, (i, fark, len(veri))
                    veri.extend(parca)
                assert veri == bytes((j+i+fark) & 255 for j in range(16384))
        b.sendall(bytes([21]))
        a.sendall(bytes([20]))


def cift(w, imaj):
    yol = w/'cift.kem'
    yol.write_bytes(Path('tests/ag199/cift.kem.in').read_bytes())
    derle('build/codegen', yol, w/'cift.elf', arm=True)
    dosyalar = {'bin': {'cift.elf': (w/'cift.elf').read_bytes()}}
    with kabuk_ac(w/'cift', imaj, dosyalar=dosyalar, ek=['-no-reboot'], ag=AG) as (c, q, _):
        with socket.create_server(('127.0.0.1', 0)) as s, ThreadPoolExecutor(1) as havuz:
            s.settimeout(15)
            gorev = havuz.submit(iki_akis, s)
            sonuc = c.komut(f'baslat cift {s.getsockname()[1]}', sure=25)
            gorev.result(timeout=3)
            assert sonuc == b'CIFT OK\n', (sonuc, c.komut('sonuc'))
            c.komut('sonuc', b'0\n')
        assert oku(w, q, imaj)['av_rx_tutulan'] == 0
        print('CIFT OK 2 x 81920')


def ana():
    imaj = Path('build/kem_os.img')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='a199-') as d:
        w = Path(d).resolve()
        cift(w, imaj)
        for uzun in (False, True):
            yer = w/('uzun' if uzun else 'kisa')
            yer.mkdir()
            say = {}
            ag, adet = konuk(yer, imaj, program(yer, uzun), None, True, uzun=uzun,
                             denetle=lambda *a: say.update(oku(*a)))
            print('TX', uzun, ag, adet, say)
            denetle(uzun, ag, adet, say)
            yer = w/('rx-uzun' if uzun else 'rx-kisa')
            yer.mkdir()
            veri = alis.desen(UZUN if uzun else KISA)
            n = alis.al(yer, imaj, alis.istemci(yer, uzun), veri, None, tcg=True)
            print('RX TCG', uzun, n)
            assert 0 < n <= (230000000 if uzun else 2500000), n
    model.kos()
    intel.kos()
    print('AG199 OK')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    ana()
