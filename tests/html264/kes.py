"""Sabit tohum, bayt konumundan 5000 kesme ve her partide bilinen tanıklar."""
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory

from kapi import derle, d

TANIK = [(b'', 0), (b'abc', 3), (b'X<!--', 1), (b'X<pre title="', 1),
         (b'<script>gizli', 0), (b'\xc4', 1), (b'<a href=x>son', 3),
         (b'<p>ab</p>', 3), (b'<input hidden>son', 3),
         (b'<div hidden><div>bir</div>iki</div>son', 3)]


def kesmeler():
    r = Random(264)
    kume = [s.encode() for _, s in d.sayfalar()]
    for i in range(5000):
        b = r.choice(kume)
        j = r.randrange(len(b))
        kesik = b[:j]
        if i % 2:
            p = r.randrange(j+1)
            kesik = kesik[:p]+r.randbytes(r.randrange(1, 17))+kesik[p:]
        yield r.randint(1, 120), kesik


def denetle(yanit, sayi):
    adet = list(map(int, yanit.splitlines()))
    assert len(adet) == sayi+len(TANIK), (sayi, len(adet))
    assert adet[:len(TANIK)] == [n for _, n in TANIK], adet[:len(TANIK)]
    return sum(adet[len(TANIK):])


def kes(w):
    ikili = derle(w, 'kes')
    dizi = list(kesmeler())
    assert len(dizi) == 5000
    toplam = 0
    for i in range(0, len(dizi), 100):
        parti = dizi[i:i+100]
        veri = b''.join(bytes([en])+len(b).to_bytes(2, 'little')+b
                        for en, b in [(5, b) for b, _ in TANIK]+parti)
        try:
            sonuc = run([ikili], input=veri, stdout=-1, check=True, timeout=3)
            toplam += denetle(sonuc.stdout, len(parti))
        except Exception:
            print('HTML264 kesme başlangıcı', i)
            raise
    print('HTML264 5000 kesme, 2500 bayt bozması, harf', toplam)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='kes264-') as td:
        kes(Path(td))
