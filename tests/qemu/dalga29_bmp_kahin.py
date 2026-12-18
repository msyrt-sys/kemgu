"""BMP dosyalarından ekrana taşınan RGB baytlarını doğrular."""
import os
from pathlib import Path
import struct
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar


def renk(x, y):
    return (19 * x + 7 * y) % 256, (9 * x + 31 * y) % 256, (x + 53 * y) % 256


def bmp(w, h, bit, ust, maske=False):
    piksel = bytearray()
    for y in (range(h) if ust else range(h - 1, -1, -1)):
        bas = len(piksel)
        for x in range(w):
            r, g, b = renk(x, y)
            if maske:
                piksel.extend((r, b, g, 0xf1))
            elif bit == 32:
                piksel.extend((b, g, r, 0x19))
            else:
                piksel.extend((b, g, r))
        piksel.extend(b'\x9d' * (-(len(piksel) - bas) % 4))
    maskeler = struct.pack('<III', 0xff, 0xff0000, 0xff00) if maske else b''
    ofset = 54 + len(maskeler)
    return (struct.pack('<2sIHHI', b'BM', ofset + len(piksel), 0, 0, ofset)
            + struct.pack('<IiiHHIIiiII', 40, w, -h if ust else h, 1, bit,
                          3 if maske else 0, len(piksel), 0, 0, 0, 0)
            + maskeler + piksel)


def ekran(c, komut, genislik, yukseklik):
    c.input(komut)
    bek = None

    def ayni():
        nonlocal bek
        w, h, gercek = screendump(c.q.f, c.w / 'resim.ppm', c.q.response)
        if bek is None:
            assert w >= genislik and h >= yukseklik
            satirlar = [b''.join(bytes(renk(x, y)) for x in range(genislik))
                        + bytes((w - genislik) * 3) for y in range(yukseklik)]
            bek = b''.join(satirlar) + bytes((h - yukseklik) * w * 3)
        return gercek == bek
    try:
        wait_for(c.p, ayni, seconds=16)
    except AssertionError as e:
        raise AssertionError(f'BMP ekran pikselleri farklı: {komut}') from e
    kare = (c.w/'resim.ppm').read_bytes()
    c.vurus('q')
    return kare


def kos(w):
    elf = w / 'goster.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/goster.kem'), elf)
    dosyalar = {
        'yirmi4.bmp': bmp(37, 13, 24, False),
        'otuz2.bmp': bmp(263, 251, 32, True),
        'es.bmp': bmp(263, 251, 24, False),
        'maske.bmp': bmp(19, 17, 32, False, maske=True),
        'eksik.bmp': bmp(19, 17, 32, False)[:-1],
    }
    assert len(dosyalar['otuz2.bmp']) > 262144
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        for pid, (komut, gen, yuk) in enumerate([
                ('baslat goster /diskler/usb0p2/veri/yirmi4.bmp', 37, 13),
                ('baslat goster /diskler/usb0p2/veri/otuz2.bmp', 263, 251),
                ('baslat goster /diskler/usb0p2/veri/maske.bmp', 19, 17),
                ('baslat goster /diskler/usb0p2/veri/es.bmp', 263, 251)], 1):
            kare = ekran(c, komut, gen, yuk)
            if pid == 2:
                ust = kare
            if pid == 4:
                assert ust == kare, 'Üstten 32 bit ve alttan 24 bit ekranları farklı'
                if os.getenv('KEMGU_GOSTER_KARE'):
                    ad = Path(os.environ['SUREC_KAHIN_DERLEYICI']).name
                    (Path(os.environ['KEMGU_GOSTER_KARE'])/(ad+'.ppm')).write_bytes(kare)
            isaret = f'[goster.elf pid={pid} cikis=0]\n'.encode()
            wait_for(p, lambda: isaret in seri.read_bytes())
        c.input('baslat goster /diskler/usb0p2/veri/eksik.bmp')
        wait_for(p, lambda: b'HATA BMP piksel verisi\n' in seri.read_bytes())
        wait_for(p, lambda: b'[goster.elf pid=5 cikis=2]\n' in seri.read_bytes())
    print('QMP ekranı: 24 bit dolgu, 32 bit üstten dizilim, BGR maskeleri ve eksik piksel reddi')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
