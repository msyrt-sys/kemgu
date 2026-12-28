"""H4. HTTP yanıtını ve gerçek çekirdek ayırıcısının tepesini QMP ile karşılaştır."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import socket
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from dalga75 import Bellek
from hizmet111 import toplu
from http111 import iste, yanit, VERI
from masa108 import seri
from pxe107 import konuk
from smp_kahin import sayac, semboller
from surec_elf import derle
from yas115 import bellek_bekle
from yuk.uzun107 import komut, durdur, baslat, ICERIK, DOSYA


def sabit(ad, degerler):
    print(ad, degerler)
    assert len(degerler) == 11 and min(degerler) > 0
    assert len(set(degerler)) == 1, (ad, 'ısınmadan sonra basamak', degerler)


def arm(w):
    img = Path('build/kem_os.img').resolve()
    sim = semboller(img.with_suffix('.elf'))
    net = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080',
           '-device', 'virtio-net-device,netdev=n0')
    with kabuk_ac(w/'vm', img, dosyalar={'VERI': {'A.BIN': VERI}}, ag=net, ek=('-no-reboot',)) as (s, q, _):
        bilgi = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)', bilgi)[1])
        s.yaz(b'sunucu http /ev/VERI\n')
        s.bekle(b'HTTP dinliyor 8080\n')
        tepe, tahliye = [], []
        for adet in [300]+[500]*10:
            for _ in range(adet):
                with socket.create_connection(('127.0.0.1', port), timeout=30) as c:
                    iste(c)
                    yanit(c)
            tepe.append(sayac(q, w, sim['kem_bump']))
            tahliye.append(sayac(q, w, sim['kem_tahliye_sayisi']))
        s.yaz(b'\x03')
        s.bekle(ISTEM)
        sabit('ARM64 HTTP 5000', tepe)
        print('Tahliye', tahliye)
        assert all(b > a for a, b in zip(tahliye, tahliye[1:]))


@contextmanager
def izle(d, cmd, unix):
    with seri(d, cmd, unix) as (q, s):
        s.m = Bellek(d.parent, q)
        yield q, s


def bolge(m):
    # KdlBolge.bas, blok_sayisi ve etkin bloğun kullanılan baytları.
    m.q.call('stop')
    try:
        a = m.sayi('kem_global_bolge')
        ilk = int.from_bytes(m.oku(a, 8), 'little')
        n = int.from_bytes(m.oku(a+8, 4), 'little')
        kullanilan = int.from_bytes(m.oku(ilk+16, 8), 'little')
        return n, kullanilan
    finally:
        m.q.call('cont')


def x86(w):
    def ekle(rd):
        derle('build/codegen', Path('tests/qemu/basamak117.kem'), rd/'BIN/AD117.ELF')

    with konuk(w/'g', oturum_ac=izle, ekle=ekle) as (s, adres):
        komut(s, 'cd /ram')
        ornek = []
        for _ in range(11):
            v = komut(s, '/ev/bin/ad117.elf', b'500 tur tamam\n')
            assert b'cikis=0]' in v, v
            ornek.append(bolge(s.m))
            print('Ad yuvası', ornek[-1])
        sabit('x86 /ram blok', [n for n, _ in ornek])
        sabit('x86 /ram bayt', [b for _, b in ornek])
        pid = baslat(s)
        tepe = []
        for adet in [300]+[500]*10:
            with socket.create_connection(adres, timeout=30) as c:
                toplu(c, None, f'GET /{DOSYA} HTTP/1.1\r\nHost: a\r\n\r\n'.encode(), adet, ICERIK.encode())
            tepe.append(s.m.sayi('kem_bump'))
        durdur(s, pid)
        sabit('x86 HTTP 5000', tepe)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--mimari', choices=['arm', 'x86'])
    sec = p.parse_args().mimari
    for ad, kos in [('arm', arm), ('x86', x86)]:
        if not sec or ad == sec:
            bellek_bekle()
            with TemporaryDirectory(dir='build', prefix='b117-') as d:
                kos(Path(d).resolve())
