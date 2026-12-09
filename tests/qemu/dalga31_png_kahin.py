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


def filtrele(satirlar, adim):
    once = bytes(len(satirlar[0]))
    ham = bytearray()
    for y, satir in enumerate(satirlar):
        tur = y % 5
        ham.append(tur)
        for i, v in enumerate(satir):
            a = satir[i - adim] if i >= adim else 0
            b = once[i]
            c = once[i - adim] if i >= adim else 0
            ham.append((v - (0, a, b, (a+b)//2, paeth(a, b, c))[tur]) % 256)
        once = satir
    return ham


def dosyala(gen, yuk, derin, renk, ham, ek=b'', bozuk=False):
    sk = zlib.compress(ham)
    ihdr = struct.pack('>IIBBBBB', gen, yuk, derin, renk, 0, 0, 0)
    return IMZA + yigin(b'IHDR', ihdr) + ek + yigin(b'IDAT', sk[:7]) + yigin(b'IDAT', sk[7:], bozuk) + yigin(b'IEND', b'')


def birlesim(rgb, alfa):
    return bytes((r * alfa + 127) // 255 for r in rgb)


def png(kanal, bozuk=False, *, gen=GEN, yuk=YUK):
    pikseller = [[kaynak_piksel(x, y, kanal) for x in range(gen)] for y in range(yuk)]
    satirlar = [b''.join(bytes(p[:kanal]) for p in satir) for satir in pikseller]
    model = b''.join(birlesim(p[:3], p[3]) for satir in pikseller for p in satir)
    veri = dosyala(gen, yuk, 8, 2 if kanal == 3 else 6, filtrele(satirlar, kanal), bozuk=bozuk)
    return veri, model


def paletli(derin):
    adet = min(1 << derin, 9)
    palet = [(29 + 17*i, 240 - 18*i, 15 + 23*i) for i in range(adet)]
    alfalar = [0, 98]
    ek = yigin(b'PLTE', b''.join(bytes(rgb) for rgb in palet)) + yigin(b'tRNS', bytes(alfalar))
    satirlar, model = [], bytearray()
    for y in range(YUK):
        satir = bytearray((GEN*derin + 7) // 8)
        for x in range(GEN):
            i = (x + 5*y) % adet
            s = x * derin
            satir[s // 8] |= i << (8 - derin - s % 8)
            model.extend(birlesim(palet[i], alfalar[i] if i < len(alfalar) else 255))
        satirlar.append(satir)
    return dosyala(GEN, YUK, derin, 3, filtrele(satirlar, 1), ek), bytes(model)


def png16(renk):
    kanal = {0: 1, 2: 3, 4: 2, 6: 4}[renk]
    seffaf = (0x1431,) if renk == 0 else (0x1431, 0x789a, 0xbcde)
    ek = yigin(b'tRNS', struct.pack(f'>{len(seffaf)}H', *seffaf)) if renk in (0, 2) else b''
    satirlar, model = [], bytearray()
    for y in range(YUK):
        satir = bytearray()
        for x in range(GEN):
            # İlk iki pikselin üst baytları eşit, saydamlık anahtarları farklı.
            r = (0x1431 + 2*x + 263*y) & 65535
            g, b = ((v + 2*x + 194*(x // 3) + 187*y) & 65535 for v in (0x789a, 0xbcde))
            alfa = (0x80ff + 1369*x + 187*y) & 65535
            deger = {0: (r,), 2: (r, g, b), 4: (r, alfa), 6: (r, g, b, alfa)}[renk]
            satir.extend(struct.pack(f'>{kanal}H', *deger))
            if renk in (0, 2):
                alfa = 0 if deger == seffaf else 65535
            rgb = (r, r, r) if renk in (0, 4) else (r, g, b)
            model.extend(birlesim(tuple(v >> 8 for v in rgb), alfa >> 8))
        satirlar.append(satir)
    return dosyala(GEN, YUK, 16, renk, filtrele(satirlar, kanal*2), ek), bytes(model)


def kos(w):
    goruntuler = {komut: png(kanal) for komut, kanal in
                  [('goster /ev/veri/renk.png', 3), ('goster /ev/veri/alfa.png', 4)]}
    for komut, derin in (('goster /ev/veri/palet1.png', 1), ('goster /ev/veri/palet2.png', 2),
                         ('goster /ev/veri/palet4.png', 4), ('goster /ev/veri/palet8.png', 8)):
        goruntuler[komut] = paletli(derin)
    for komut, renk in (('goster /ev/veri/gray16.png', 0), ('goster /ev/veri/rgb16.png', 2),
                        ('goster /ev/veri/ga16.png', 4), ('goster /ev/veri/rgba16.png', 6)):
        goruntuler[komut] = png16(renk)
    bozuk, _ = png(3, True)
    dosyalar = {komut.rsplit('/', 1)[1]: veri for komut, (veri, _) in goruntuler.items()}
    dosyalar['bozuk.png'] = bozuk
    dosyalar['indis.png'] = dosyala(1, 1, 1, 3, b'\0\x80', yigin(b'PLTE', b'\xff\0\0'))
    dosyalar['eksik.png'] = dosyala(1, 1, 1, 3, b'\0\0')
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

            try:
                wait_for(p, karsilastir, seconds=12)
            except AssertionError as hata:
                raise AssertionError((komut, 'GOP kare farkı')) from hata
            c.vurus('q')
            c.expected += f'[goster.elf pid={pid} cikis=0]\nKABUK_HAZIR\n'.encode()
            wait_for(p, lambda: c.output() == c.expected)
        for pid, (ad, hata) in enumerate((('bozuk', 'CRC'), ('indis', 'palet indisi'), ('eksik', 'PLTE eksik')),
                                          len(goruntuler) + 1):
            c.input(f'goster /ev/veri/{ad}.png')
            c.expected += f'HATA PNG {hata}\n[goster.elf pid={pid} cikis=2]\nKABUK_HAZIR\n'.encode()

            def red():
                assert c.sayi('ksv_ekran_sahibi') == 0, ('Bozuk PNG ekrana çizildi', ad)
                return c.output() == c.expected

            wait_for(p, red)
    print('PNG 8/16 bit, dört palet derinliği, alfa, beş süzgeç, CRC ve geçersiz palet doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
