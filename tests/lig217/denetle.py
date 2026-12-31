"""Kısa kapı. Süre eşik değildir. Üç boy, dört kol, taşınabilir LLVM sayacı."""
from pathlib import Path
import platform
import subprocess as sp
import sys
import tempfile
from time import monotonic

from boz import boz
from girdi import paket
from olc import say as makine_say, sayac as makine_sayaci
from lig import ISLER, KOK, cevir, bagla, calistir, hazirla, kaynak, kem, kollar, kos, oku, yaz
from tablo import DENEY, denetle, kontrol

sys.path.insert(0, str(KOK.parent/'hiz195'))
from kapi import sayac


def olumsuz(d, kollar):
    # Geçersiz girdide yalnız -1 kabul edilir. Her çağrı ayrı süreç.
    ornekler = [
        ('lz4', [255]), ('lz4', [16, 65, 0, 0]), ('lz4', [32, 65]),
        ('lz4', [31, 65, 1, 0, 255]), ('lz4', [16, 65, 1, 0]),
        ('ifade', b'1*\n'), ('ifade', b'1+2'), ('csv', b'"ab'),
        ('markdown', b'*abc'), ('arama', b'ab'), ('lu', [0.0]), ('sudoku', [2, 2]+[0]*79),
    ]
    for ad, x in ornekler:
        n = 1 if ad == 'sudoku' else len(x)
        z = x if ad in ('lu', 'sudoku') else [0]*32
        veri = paket(ad, n, [], x, a=[0]*27, z=z)
        f = d/'bozuk.bin'
        f.write_bytes(veri)
        for exe in kollar.values():
            if kos(exe, str(ISLER.index(ad)), '-1', f) != 'RET\n':
                raise ValueError((ad, x))
    print('OLUMSUZ', len(ornekler), '×', len(kollar))


def koruma(d):
    yaz(d/'s.c', oku(KOK/'koruma_sina.c'))
    for no, eski, yeni in [(0, '', ''), (2, '>=(uint32_t)b->n', '>(uint32_t)b->n'),
                           (6, 'n<INT32_MAX', 'n<=INT32_MAX'), (9, '!(n&(n-1))', 'true')]:
        s = oku(KOK/'koruma.c')
        if no and s.count(eski) != 1:
            raise ValueError(eski)
        yaz(d/'koruma.c', s.replace(eski, yeni))
        kos('clang', '-std=c11', '-O3', d/'s.c', '-o', d/'s')
        rc = sp.run([d/'s'], timeout=5).returncode
        if rc != no:
            raise ValueError((no, rc))
        print('KIRMIZI' if no else 'YEŞİL', 'koruma', rc)


def sinir(ad, say, tavan):
    if not 0 < say <= tavan[ad]:
        raise ValueError((ad, say, tavan[ad]))


def sayilar(d):
    exe = bagla(d, 'say', sayac(d/'K.ll'))
    return {ad: calistir(exe, ad, 0)[4] for ad in ISLER}


def tavan_boz(d, tavan, makine, karma):
    # Aynı karma. İkinci tam geçiş komut sayısına yansımalı.
    s = kaynak()
    eski = 'z[0] = c ^ (0-1);'
    if s.count(eski) != 1:
        raise ValueError(eski)
    yeni = '''değişken ek = 0;
    iken ek < n { eğer x[ek] > 255 { ver -1; } ek = ek+1; }
    '''+eski
    ll = kem(d, s.replace(eski, yeni), 'agir')
    exe = bagla(d, 'agir', sayac(ll))
    if makine:
        cevir(d, 'agir', ll)
        adet = makine_say(makine_sayaci(d, 'agir'), 'crc', 0, karma).total()
        if adet <= makine['crc']:
            raise ValueError(('Makine bozması kaçtı', adet))
        try:
            sinir('crc', adet, makine)
        except ValueError:
            print('KIRMIZI ARM64 crc', adet, '>', makine['crc'])
        else:
            raise ValueError('ARM64 sınırı uygulanmadı')
    say = calistir(exe, 'crc', 0)[4]
    if say > tavan['crc']:
        try:
            sinir('crc', say, tavan)
        except ValueError:
            print('KIRMIZI crc aynı çıktı', say, '>', tavan['crc'])
            return
    raise ValueError('Tavan bozması kaçtı')


def kapi(d):
    taban = kontrol()
    exe = kollar(d)
    for (ad, b), r in taban.items():
        for f in exe.values():
            n, karma = calistir(f, ad, b)[:2]
            if n != int(r['n']) or karma != r['karma']:
                raise ValueError((ad, b, f.name, n, karma))
    print('EŞLİK 34 × 3 × 4', flush=True)
    yanlis = dict(taban['fft', 0], K_ns='0')
    try:
        denetle('lig', DENEY['lig'], yanlis, taban['fft', 0])
    except ValueError:
        print('KIRMIZI tablo, sıfır süre')
    else:
        raise ValueError('Tablo bozması kaçtı')
    olumsuz(d, exe)
    # Küçük boy, %10 pay. İkinci sütun LLVM, üçüncü sütun ARM64.
    satirlar = oku(KOK/'tavan.tsv').splitlines()
    tavan = {ad: int(v) for ad, v, _ in map(str.split, satirlar)}
    if len(satirlar) != len(ISLER) or tavan.keys() != set(ISLER):
        raise ValueError('Eksik tavan')
    for ad, say in sayilar(d).items():
        sinir(ad, say, tavan)
    print('LLVM tavanı', len(tavan))
    makine = {}
    if platform.system() == 'Linux' and platform.machine() == 'aarch64':
        makine = {ad: int(v) for ad, _, v in map(str.split, satirlar)}
        arac = makine_sayaci(d, 'K')
        for ad in ISLER:
            r = taban[ad, 0]
            sinir(ad, makine_say(arac, ad, 0, r['karma']).total(), makine)
        print('ARM64 tavanı', len(makine))
    else:
        print('ARM64 dışı konakta taşınabilir LLVM tavanı kullanıldı')
    tavan_boz(d, tavan, makine, taban['crc', 0]['karma'])
    koruma(d)
    boz(d)


if __name__ == '__main__':
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir='build', prefix='kapi217-') as td:
        d = Path(td)
        hazirla(d)
        kapi(d)
    print(f'LIG217 OK {monotonic()-bas:.2f} s')
