"""Kısa kapı. Canlı iş ve sonuçlar denetlenir, süreye eşik konmaz."""
from pathlib import Path
import platform
import subprocess as sp
import sys
import tempfile
from time import monotonic

from kanit import dene as kanit
from lig import KOK, SONUC, bagla, dogrula, kos, oku, sinirla, uret, yaz

sys.path.insert(0, str(KOK.parent/'hiz195'))
from kapi import sayac

# Tek taraflı, derlenebilir değişiklikler. Çıkış veya derleme hatası bozma sayılmaz.
BOZ = {
    'agac': ('i % 97', 'i % 89'),
    'cisim': ('dy*kütle[j]', 'dy*kütle[i]'),
    'dijkstra': ('k < 4', 'k < 3'),
    'fannkuch': ('işaret = 0 - işaret', 'işaret = 1'),
    'floyd': ('sol + a[k*n+j]', 'sol + a[k*n+j] + 1'),
    'isi': ('0.25', '0.24'),
    'lu': ('çarpan * a[k*n+j]', 'çarpan * a[k*n+j] * 0.5'),
    'lz77': ('k < 255', 'k < 17'),
    'mandelbrot': ('tur < 80', 'tur < 79'),
    'nukleotit': ('kod * 4', 'kod * 3'),
    'sanal': ('x = x * 3', 'x = x * 5'),
    'sozcuk': ('met[i] <= 32', 'met[i] < 32'),
    'spektral': ('sıra = j;', 'sıra = i;'),
    'ters': ('3 - d[j]', '2 - d[j]'),
    'vezir': ('sağ | bit', 'sol | bit'),
}


def boz(d, ad):
    a, b = BOZ[ad]
    s = oku(KOK/(ad+'.kem.in'))
    if s.count(a) != 1:
        raise ValueError((ad, a))
    f = d/'boz.kem'
    yaz(f, s.replace(a, b))
    kaynak = uret(d, 'boz', 'K', kaynak=f)
    exe = bagla(d/'boz', kaynak, 'K', '-O1')
    n = min(SONUC[ad])
    sonuc = kos(exe, str(n))
    if sonuc == SONUC[ad][n] or str(int(sonuc))+'\n' != sonuc:
        raise ValueError('Sessiz bozma '+ad)
    print('KIRMIZI', ad, n, sonuc.strip(), '≠', SONUC[ad][n].strip())


def sinir(ad, say, tavan):
    if not 0 < say <= tavan:
        raise ValueError((ad, say, tavan))


def komut(d, ad, ll):
    # 204 ile aynı sayaç. Yalnız -O3 sonrasındaki LLVM blokları sayılır.
    kod = d/'say.c'
    yaz(kod, '''#include <stdio.h>
static long long toplam;
void say195(int n) { toplam += n; }
__attribute__((destructor)) static void yaz(void) { fprintf(stderr, "%lld\\n", toplam); }
''')
    ir = d/'eniyi.ll'
    kos('clang', '-O3', '-S', '-emit-llvm', ll, '-o', ir)
    exe = bagla(d/'say', [sayac(ir), kod], 'K', '-O1')
    n = min(SONUC[ad])
    p = sp.run([exe, str(n)], capture_output=True, encoding='utf-8', timeout=20, check=True)
    dogrula(ad, n, p.stdout)
    return int(p.stderr)


def tavan_boz(d, tavan):
    # Çıktı aynı kalırken ikinci arama gerçekten yürütülmeli.
    s = oku(KOK/'vezir.kem.in')
    f = d/'agir.kem'
    yaz(f, s.replace('yazdir_tam64(', 'eğer hesapla(metin_tam(arg_al(1)) olarak tam32) < 0 { ver 3; } yazdir_tam64('))
    say = komut(d, 'vezir', uret(d, 'agir', 'K', kaynak=f)[0])
    if say <= tavan:
        raise ValueError(('İkinci arama ölçülmedi', say))
    try:
        sinir('vezir', say, tavan)
    except ValueError:
        print('KIRMIZI vezir, çıktı aynı', say, '>', tavan)
        return
    raise ValueError('Tavan bozması kaçtı')


def ek_dongu(d):
    for ad, n in [('uclar', 32), ('yarim', 32), ('cift', 32), ('halka', 4096), ('secim', 70)]:
        if ad == 'halka':
            t = 2*sum(range(n))
        elif ad == 'secim':
            t = sum(8589934592+i if i%7 < 3 else -1 for i in range(n))
        else:
            cift = [(i, i+1) for i in range(0, n, 2)] if ad == 'cift' else [(i, n-1-i) for i in range(n//2)]
            t = 4096*sum(i+2*j for i, j in cift) + sum(range(4096))
        kaynak = uret(d, ad, 'K', kaynak=KOK/'dongu'/(ad+'.kem.in'))
        if kos(bagla(d/ad, kaynak, 'K'), str(n)) != str(t)+'\n':
            raise ValueError(ad)
    print('Beş ek döngü geçti')


def dene(d, kalibre):
    if set(BOZ) != SONUC.keys():
        raise ValueError('Bozma kümesi eksik')
    for uzanti in ('.kem.in', '.c'):
        if {f.name.removesuffix(uzanti) for f in KOK.glob('*'+uzanti)} != SONUC.keys():
            raise ValueError(uzanti)
    tavan = {} if kalibre else dict(s.split() for s in oku(KOK/'tavan.tsv').splitlines())
    if not kalibre and platform.machine() in ('x86_64', 'AMD64'):
        # Sayı LLVM komutudur ve hedefe bağlıdır. İki işte SSE2 üretimi NEON'dan uzun.
        tavan.update(nukleotit='10360000', sozcuk='12270000')
    if not kalibre and tavan.keys() != SONUC.keys():
        raise ValueError('Tavan kümesi eksik')
    for ad, nn in SONUC.items():
        kollar = 'K' if kalibre else 'KCR'+('H' if ad in ('mandelbrot', 'floyd') else '')
        for k in kollar:
            kaynak = uret(d, ad, k)
            if k == 'K':
                say = komut(d, ad, kaynak[0])
                print(ad, say, sep='\t', flush=True)
                if kalibre:
                    continue
                sinir(ad, say, int(tavan[ad]))
            exe = bagla(d/(ad+k), kaynak, k)
            for n in nn:
                dogrula(ad, n, kos(exe, str(n)))
            if k == 'H':
                for n in ('1', '31', '33', '65'):
                    if kos(exe, n) != kos(d/(ad+'C'), n):
                        raise ValueError(('Artan satır veya sütun', ad, n))
            for n in ('0', '-1', '500000000'):
                p = sp.run([exe, n], capture_output=True, timeout=10)
                if (p.returncode, p.stdout, p.stderr) != (2, b'', b''):
                    raise ValueError((ad, k, n, p))
        if not kalibre:
            boz(d, ad)
    if not kalibre:
        tavan_boz(d, int(tavan['vezir']))
        ek_dongu(d)


if __name__ == '__main__':
    sinirla()
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir='build', prefix='kapi211-') as td:
        if '--say' not in sys.argv:
            kanit(Path(td))
        dene(Path(td), '--say' in sys.argv)
    if '--say' not in sys.argv:
        print('Lig 211 geçti', round(monotonic()-bas, 2), 'sn')
