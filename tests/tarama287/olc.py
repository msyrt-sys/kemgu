"""Dalga 287. Kökten sinirli.sh içinde çalıştır. Yalnız build altına yazar."""
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

KOK = Path(__file__).resolve().parent
HIZ = KOK.parent / 'hiz172'
ISLER = ['satir', 'sayi', 'json', 'yol', 'sozcuk']
RT = Path('build/kdl_runtime.o')


def kos(*komut, girdi=None):
    return sp.run(komut, input=girdi, check=True, stdout=sp.PIPE,
                  encoding='utf-8', timeout=25).stdout


def yaz(f, s):
    f.write_text(s, encoding='utf-8', newline='')
    return f


def oku(f):
    return f.read_text(encoding='utf-8')


def uret(d, arac):
    t = yaz(d/'tarama.kem', '\n'.join(oku(HIZ/(ad+'.kem.in')) for ad in ('tarama', 'ana')))
    return [kos(arac, '--llvm', f) for f in (KOK/'ornek.kem.in', t)]


def derle(hedef, veri, dil='ir', ek=()):
    return kos('clang', '--target='+hedef+'-linux-gnu', '-O2', '-S', '-Wno-override-module',
               *ek, '-x', dil, '-', '-o', '-', girdi=veri)


def sayac(asm):
    # AArch64, tek iş parçacığı. Her bloğa ilk komutundan önce uzunluğunu ekle.
    # NZCV değişmez. x16 ve x17 geri konur. Çağrılan dış yordamlar sayılmaz.
    kod = []
    bas = adet = 0

    def kapat():
        if adet:
            kod.insert(bas, f"""    stp x16, x17, [sp, #-16]!
    adrp x16, komut287
    ldr x17, [x16, :lo12:komut287]
    add x17, x17, #{adet}
    str x17, [x16, :lo12:komut287]
    ldp x16, x17, [sp], #16""")

    for satir in asm.splitlines():
        s = satir.split('//')[0].strip()
        if s.endswith(':'):
            kapat()
            adet = 0
        kod.append(satir)
        if s and not s.startswith('.') and not s.endswith(':'):
            if not adet:
                bas = len(kod)-1
            adet += 1
            if re.fullmatch(r'b(\.\w+|r|l|lr)?|[ct]bn?z|ret|brk', s.split()[0]):
                kapat()
                adet = 0
    kapat()
    return '\n'.join(kod)+'\n'


def dinamik(d, irler, ek=()):
    c = oku(KOK/'karsilik.c')
    asm = [derle('aarch64', ir, ek=ek) for ir in irler]
    asm += [derle('aarch64', c, 'c'), kos('clang', '-O2', '-S', HIZ/'tarama.c', '-o', '-')]
    yollar = [yaz(d/f'{i}.s', sayac(a)) for i, a in enumerate(asm)]
    exe = d/'say'
    kos('clang', '-O2', yollar[0], yollar[2], KOK/'kahin.c', RT, '-lm', '-o', exe)
    satirlar = [list(map(int, s.split())) for s in kos(exe).splitlines()]
    if len(satirlar) != len(ISLER):
        raise ValueError(satirlar)
    # main dönüşünden sonra toplamı oku. Tur sayısı yedinin katı.
    son = yaz(d/'son.c', '''#include <stdio.h>
unsigned long long komut287;
__attribute__((destructor)) static void son(void) { printf("%llu\\n", komut287); }
''')
    m = '12,7,345,82,137,916,45,394,795,441,9,92,424,'
    beklenen = 500 * sum(int(x or '0') for j in range(7) for x in m[j:].split(','))
    sonuclar = []
    for f in (yollar[1], yollar[3]):
        kos('clang', f, son, RT, '-lm', '-o', exe)
        sonuc, sayi = map(int, kos(exe, '3500', '24').split())
        if sonuc != beklenen:
            raise ValueError((f, sonuc))
        sonuclar.append(sayi)
    satirlar.append([sonuc, *sonuclar])
    for ad, (sonuc, k, c) in zip(ISLER+['tarama'], satirlar, strict=True):
        if min(k, c) <= 0:
            raise ValueError(ad)
    return dict(zip(ISLER+['tarama'], satirlar, strict=True))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='olc287-') as td:
        d = Path(td)
        for ad, (sonuc, k, c) in dinamik(d, uret(d, sys.argv[1]), sys.argv[2:]).items():
            print(ad, sonuc, k, c, f'{k/c:.5f}', sep='\t')
