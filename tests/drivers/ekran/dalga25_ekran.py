"""USB kaydırma, ekran geçmişi, klavye düzeni ve çözünürlük QEMU kapıları."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))

from dalga12_kahin import boot, wait_for
from boru_kahin import BoruConsole
from fat_yazici import KAYDIR
from gop_konsol_kahin import kare
from psf_kahin import konsol, screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole

BOYUT = (800, 600)


def teker(c, yon):
    for bas in (True, False):
        c.q.call('input-send-event', {
            'events': [{'type': 'btn', 'data': {'button': 'wheel-' + yon, 'down': bas}}],
        })


def gecmis(c):
    c.run('cat /diskler/usb0p1/kaydir.txt', KAYDIR)
    kare(c, *BOYUT)
    teker(c, 'up')
    kare(c, *BOYUT, geriye=3)
    teker(c, 'down')
    kare(c, *BOYUT)
    c.run('konsol ara Satır 12', b'KONSOL ESLESTI\n')
    _, _, gecmis = konsol(c.akis, (BOYUT[0] - 16) // 8, (BOYUT[1] - 16) // 16, ayrinti=True)
    geri, = [i for i, satir in enumerate(reversed(gecmis), 1)
             if ''.join(chr(kod) for kod, _ in satir).startswith('Satır 12 ')]
    kare(c, *BOYUT, geriye=geri)
    c.run('konsol ara bulunamayacak', b'HATA konsol eslesme yok\n')
    kare(c, *BOYUT)
    print('DALGA25 USB TEKER VE KONSOL GÖRÜNTÜSÜ OK', flush=True)


def klavye(c):
    c.run('klavye de', b'HATA klavye tr|us\n')
    c.run('echo i', b'i\n')
    c.run('klavye us')
    c.run('echo i', b"'\n")
    c.run('klavye tr')
    c.run('echo i', b'i\n')
    c.run('yaz /ev/.kabukrc klavye us')


def takma(c):
    c.run('takma gun=echo')
    c.run('gun merhaba', b'merhaba\n')
    c.run('takma', b'gun=echo\n')
    c.run('takma gun=', b'HATA takma ad=komut\n')
    c.run('yaz /ev/.kabukrc takma gun=echo')


def ekran(c):
    c.run('ekran kip', b'EKRAN 800x600\nGOP 800x600\nBGA 640x480 800x600 1024x768 1280x800 1920x1080\n')
    c.run('ekran kip 1x1', b'HATA ekran kipi desteklenmiyor\n')
    c.run('ekran kip 1024x768', b'EKRAN 1024x768\n')
    gen, yuk, _ = screendump(c.q.f, c.w / 'dalga25-kip.ppm', c.q.response)
    assert (gen, yuk) == (1024, 768), (gen, yuk)
    c.run('ekran kip', b'EKRAN 1024x768\nGOP 800x600\nBGA 640x480 800x600 1024x768 1280x800 1920x1080\n')
    print('DALGA25 EKRAN KİPİ OK', flush=True)


def renk(c):
    c.run('yaz ornek.kem işlev ana')
    ilk = len(c.output())
    c.input('duzenle ornek.kem')

    def renkli_kare():
        gen, yuk, veri = screendump(c.q.f, c.w / 'dalga25-renk.ppm', c.q.response)
        assert (gen, yuk) == BOYUT
        turkuaz = bytes.fromhex('00ffd7')
        ilk_sozcuk = [veri[(y * gen + x) * 3:(y * gen + x + 1) * 3] for y in range(16) for x in range(40)]
        ad = [veri[(y * gen + x) * 3:(y * gen + x + 1) * 3] for y in range(16) for x in range(48, 72)]
        return turkuaz in ilk_sozcuk and b'\xff\xff\xff' in ad and turkuaz not in ad

    wait_for(c.p, renkli_kare, seconds=10)
    c.vurus('q', 'ctrl')
    wait_for(c.p, lambda: c.output()[ilk:].endswith(b'KABUK_HAZIR\n'))
    c.expected = c.output()
    print('DALGA25 DÜZENLEYİCİ ANAHTAR KELİME RENGİ OK', flush=True)


def kos(w, bolum):
    programlar = {'duzenle.elf': (w / 'duzenle.elf').read_bytes()} if bolum == 'renk' else {}
    usb, nvme, sata = imajlar(w, programlar)
    ayar = {'gop_coz': BOYUT, 'fare': 'usb', 'ag_aygitlari': ('-nic', 'none')}
    with boot(w, usb[0], nvme, sata, **ayar) as (q, p, seri):
        c = BoruConsole(w, q, p, seri) if bolum == 'takma' else SurecConsole(w, q, p, seri)
        {'gecmis': gecmis, 'klavye': klavye, 'ekran': ekran, 'takma': takma, 'renk': renk}[bolum](c)
        c.shutdown()
    if bolum == 'klavye':
        with boot(w, usb[0], nvme, sata, **ayar) as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            c.run('echo i', b"'\n")
            c.run('klavye tr')
            c.run('echo i', b'i\n')
            c.shutdown()
        print('DALGA25 KLAVYE VE KABUKRC OK', flush=True)
    if bolum == 'takma':
        with boot(w, usb[0], nvme, sata, **ayar) as (q, p, seri):
            c = BoruConsole(w, q, p, seri)
            c.run('gun yeniden', b'yeniden\n')
            c.shutdown()
        print('DALGA25 TAKMA VE KABUKRC OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('bolum', choices=('gecmis', 'klavye', 'ekran', 'takma', 'renk'))
    secim = parser.parse_args()
    kos(secim.dizin.resolve(), secim.bolum)
