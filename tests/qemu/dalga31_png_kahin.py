"""Python zlib PNG üretir, QMP GOP piksellerini kaynak RGBA ile karşılaştırır."""
import os
from pathlib import Path
import struct
import sys
import zlib

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_elf import derle
from surec_imaj import imajlar

IMZA = b'\x89PNG\r\n\x1a\n'
GEN, YUK = 43, 19


def yigin(tur, veri, bozuk=False):
    crc = zlib.crc32(tur + veri) ^ int(bozuk)
    return struct.pack('>I', len(veri)) + tur + veri + struct.pack('>I', crc)


def paeth(a, b, c):
    p = a + b - c
    return min((a, b, c), key=lambda v: abs(p - v))


def kaynak_piksel(x, y, kanal):
    rgb = ((19*x + 7*y) % 256, (71*x + 9*y) % 256, (13*x + 379*y) % 256)
    alfa = (29*x + 5*y) % 256 if kanal == 4 else 255
    return (*rgb, alfa)


def png(kanal, bozuk=False, *, gen=GEN, yuk=YUK):
    once = bytes(gen * kanal)
    ham, beklenen = bytearray(), bytearray()
    for y in range(yuk):
        satir = bytearray()
        for x in range(gen):
            piksel = kaynak_piksel(x, y, kanal)
            satir.extend(piksel[:kanal])
            beklenen.extend((r * piksel[3] + 127) // 255 for r in piksel[:3])
        tur = y % 5
        ham.append(tur)
        for i, v in enumerate(satir):
            a = satir[i - kanal] if i >= kanal else 0
            b = once[i]
            c = once[i - kanal] if i >= kanal else 0
            ham.append((v - (0, a, b, (a+b)//2, paeth(a, b, c))[tur]) % 256)
        once = satir
    sk = zlib.compress(ham)
    ihdr = struct.pack('>IIBBBBB', gen, yuk, 8, 2 if kanal == 3 else 6, 0, 0, 0)
    dosya = IMZA + yigin(b'IHDR', ihdr) + yigin(b'IDAT', sk[:7]) + yigin(b'IDAT', sk[7:], bozuk) + yigin(b'IEND', b'')
    return dosya, bytes(beklenen)


def kos(w):
    goruntuler = {komut: png(kanal) for komut, kanal in
                  [('goster /ev/veri/renk.png', 3), ('goster /ev/veri/alfa.png', 4)]}
    bozuk, _ = png(3, True)
    dosyalar = {komut.rsplit('/', 1)[1]: veri for komut, (veri, _) in goruntuler.items()}
    dosyalar['bozuk.png'] = bozuk
    elf = w / 'goster.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/goster.kem'), elf)
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar=dosyalar)
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        for pid, (komut, (_, model)) in enumerate(goruntuler.items(), 1):
            c.input(komut)

            def karsilastir():
                gen, yuk, px = screendump(q.f, w / 'png.ppm', q.response)
                bek = b''.join(model[y * GEN * 3:(y + 1) * GEN * 3] + bytes((gen - GEN) * 3) for y in range(YUK))
                return px == bek + bytes((yuk - YUK) * gen * 3)

            wait_for(p, karsilastir, seconds=12)
            c.vurus('q')
            c.expected += f'[goster.elf pid={pid} cikis=0]\nKABUK_HAZIR\n'.encode()
            wait_for(p, lambda: c.output() == c.expected)
        c.input('goster /ev/veri/bozuk.png')
        c.expected += b'HATA PNG CRC\n[goster.elf pid=3 cikis=2]\nKABUK_HAZIR\n'

        def crc_reddi():
            assert c.sayi('ksv_ekran_sahibi') == 0, 'Bozuk CRC içeren PNG ekrana çizildi'
            return c.output() == c.expected

        wait_for(p, crc_reddi)
    print('PNG RGB ve RGBA, beş süzgeç, bölünmüş IDAT ve bozuk CRC doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
