"""Konuk üreticisinden bağımsız ad, içerik ve kayıt denetimi."""
from collections import Counter
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

from dalga12_fat import Fat


def model(tohum, adet):
    kalan = {'Belge-00001.txt': b''}
    say = Counter()
    for _ in range(adet):
        tohum = tohum*48271 % 2147483647
        bolum, sira = divmod(tohum, 24)
        ad = f'ödev-uzun-ad-{sira}'
        if ad not in kalan:
            boy = tohum % 1025 if tohum % 13 else 0
            b = bytearray(boy)
            for i in range(0, boy, 31):
                b[i] = (tohum+i) & 255
            kalan[ad] = bytes(b)
            say['olustur'] += 1
        elif not bolum % 3:
            del kalan[ad]
            say['sil'] += 1
        else:
            say['oku'] += 1
    return kalan, say


def icerik(w, tohum, adet):
    beklenen, say = model(tohum, adet)
    for ad in ('fat', 'sektor'):
        b = (w/(ad+'.son')).read_bytes()
        # mkfs.fat geometriye uymayan son sektörleri bölüm dışında bırakabilir.
        fs = Fat(b[:struct.unpack_from('<I', b, 32)[0]*512])
        fs.verify_info()
        dosyalar = {k: fs.get('D1/'+k) for k in fs.get('D1') if k not in ('.', '..')}
        assert dosyalar == beklenen, ad
    with TemporaryDirectory(dir=w) as td:
        from pathlib import Path
        sp.run(['debugfs', '-R', f'rdump /D1 {td}', w/'ext2.son'], check=True,
               stdout=sp.DEVNULL, stderr=sp.PIPE)
        dosyalar = {p.name: p.read_bytes() for p in (Path(td)/'D1').iterdir()}
        assert dosyalar == beklenen, 'ext2'
    return say
