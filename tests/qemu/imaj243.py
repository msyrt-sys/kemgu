"""Seyrek imajı kilitli depoda sakla. Konuğa yalnız özel kopyasını ver."""
from hashlib import sha256
from pathlib import Path
import struct

from fat_yazici import BLOK_BOYU, BOS_BLOK
from urun208 import anahtar, depo, ortak


def ozet(girdi):
    if isinstance(girdi, (bytes, bytearray, memoryview)):
        return ['bayt', sha256(girdi).hexdigest()]
    if isinstance(girdi, (tuple, list)):
        return ['dizi', *map(ozet, girdi)]
    if girdi is None or isinstance(girdi, (bool, int)):
        return girdi
    raise TypeError(f'Bilinmeyen imaj girdisi: {type(girdi)}')


def paketle(yol, disk):
    # Damga yalnız dolu blokları, konumlarını ve toplam boyu kapsar.
    with yol.open('wb') as f:
        f.write(struct.pack('<Q', len(disk)))
        for i in range(0, len(disk), BLOK_BOYU):
            parca = disk[i:i+BLOK_BOYU]
            if parca != BOS_BLOK[:len(parca)]:
                f.write(struct.pack('<Q', i))
                f.write(parca)


def kopyala(yol, hedef):
    # Sabit bağlantı kullanma. Eski konuk aynı adla yazmış olabilir.
    with yol.open('rb') as f, hedef.open('wb') as cikti:
        boy, = struct.unpack('<Q', f.read(8))
        while konum := f.read(8):
            bas, = struct.unpack('<Q', konum)
            cikti.seek(bas)
            cikti.write(f.read(min(BLOK_BOYU, boy - bas)))
        cikti.truncate(boy)


def paylas(hedef, uret, kaynak, girdiler):
    import fat_yazici
    yazarlar = [__file__, kaynak, fat_yazici.__file__]
    ad = anahtar('esp243', (), yazarlar, [(k, ozet(v)) for k, v in sorted(girdiler.items())])
    yol = ortak(depo() / 'esp243', ad, ('disk',), lambda d: paketle(d / 'disk', uret()))
    kopyala(yol / 'disk', Path(hedef))
