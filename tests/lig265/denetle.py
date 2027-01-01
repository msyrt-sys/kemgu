"""Üretim izi, bağımsız sonuç, panik sırası ve tek taraflı bozmalar."""
from pathlib import Path
import re
import struct
import subprocess as sp
import sys
import tempfile
from time import monotonic

from tablo import denetle_tablo

KOK = Path(__file__).resolve().parent
KORPUS = Path('test/cg_korpus/cg_lig265.kem')
RT = Path('build/kdl_runtime.o')
ZAMAN = '\ngerçekzamanlı işlev kapat265() -> tam32 { ver 1; }\n'
GIZLI = '\nişlev giz265(x: sabitsüre<tam32>) -> sabitsüre<tam32> { ver x; }\n'


def yaz(f, metin):
    f.write_text(metin, encoding='utf-8', newline='')


def kos(*args):
    return sp.run(args, check=True, stdout=sp.PIPE, timeout=40, encoding='utf-8').stdout


def govde(ir, ad):
    m = re.search(r'^define [^\n]*@' + ad + r'265\(.*?^}', ir, re.M | re.S)
    if not m:
        raise ValueError(ad)
    return m[0]


def izler(ir):
    s, k, t = (govde(ir, ad) for ad in ('satir', 'kirp', 'tur'))
    return (s.count('add nsw i32') == 1 and 'icmp sle i64' in s and
            bool(re.search(r'add nsw i32 %\d+, 1\n', s)) and
            bool(re.search(r'add i32 %\d+, 1\n', s)),
            # D-1731: iki yanlı kırpma art arda iki select yerine doğrudan smin ve smax olur.
            all(re.search(r'@llvm\.' + f + r'\.i32\(i32 %\d+, i32 ' + c + r'\)', k) for f, c in (('smin', '13'), ('smax', '-7'))),
            bool(re.search(r'call void @ekle265\(.*\) alwaysinline', t)))


def denetle(ir):
    iz = izler(ir)
    if not all(iz):
        raise ValueError(('Eksik kural', iz))
    ters = govde(ir, 'ters')
    if any(s in ters for s in ('add nsw', 'alwaysinline', 'i32 -7, i32 %', 'i32 12, i32 %')):
        raise ValueError('Olumsuz örnekte kural izi')


def bagla(d, ir, kip, *ek):
    ll = d / 'k.ll'
    exe = d / 'k'
    yaz(ll, ir)
    exe.unlink(missing_ok=True)
    kos('clang', '-Wno-override-module', kip, ll, *ek, RT, '-lm', '-o', exe)
    return exe


def sonuc(exe):
    p = sp.run([exe], capture_output=True, timeout=5)
    return p.returncode, p.stdout, p.stderr


def panik(exe):
    for ad, ilk, son in [('satir', 1, 16), ('kirp', 0, 16), ('tur', 0, 3)]:
        for n in range(ilk, son):
            p = sp.run([exe, ad, str(n)], capture_output=True, timeout=5)
            iz = [20] * 16
            for i in range(ilk, n):
                iz[i] = {'satir': 20*(i+1), 'kirp': 13, 'tur': 21}[ad]
            hata = f'PANIK: dizi sınır ihlali (i={n}, boyut={n})\n'.encode()
            if (p.returncode, p.stdout, p.stderr) != (86, struct.pack('=16I', *iz), hata):
                raise ValueError((ad, n, p))


def ikizler(f, ikili, kod):
    # Her eşte tek önkoşul değişir. Sonuç yerine yalnız üretim izini
    # soruyoruz. Kimi ikizler çalıştırılırsa bilerek sınırda durur.
    for i, (a, b) in enumerate([
        ('i <= n', 'i < n'),
        ('b[i] = a[i-1] + b[i];', 'eğer i > 0 { b[i] = a[i-1] + b[i]; }'),
        ('x > 13 { x = 13;', 'x > 13 { x = 12;'),
        ('x = -7; }\n        a[i]', 'x = -8; }\n        a[i]'),
        ('ekle265(a, 0, 3);', 'ekle265(a, 0, n);'),
        ('değişken i = ilk;', 'değişken i = ilk; iken i < 0 { i = i + 1; }'),
    ]):
        if kod.count(a) != 1:
            raise ValueError(a)
        yaz(f, kod.replace(a, b))
        kos(ikili, '--check', f)
        iz = izler(kos(ikili, '--llvm', f))
        if iz != tuple(j != i//2 for j in range(3)):
            raise ValueError((b, iz))


def kapi(d, ikili):
    denetle_tablo()
    kod = KORPUS.read_text(encoding='utf-8')
    kos(ikili, '--check', KORPUS)
    ir = kos(ikili, '--llvm', KORPUS)
    denetle(ir)
    for hedef in ('arm64', 'x86_64-none'):
        if any(izler(kos(ikili, '--llvm', '--mimari', hedef, KORPUS))):
            raise ValueError(hedef)
    f = d / 'k.kem'
    ikizler(f, ikili, kod)
    for ek in (ZAMAN, GIZLI):
        yaz(f, kod + ek)
        if any(izler(kos(ikili, '--llvm', f))):
            raise ValueError(ek)
    for kip in ('-O0', '-O3'):
        if sonuc(bagla(d, ir, kip)) != (42, b'', b''):
            raise ValueError(kip)
    # Kırpma üst sınırını bir azalt. Bozulmuş IR derlenmeli ve yalnız
    # beklenen çıktı sınamasında düşmeli.
    degisik, adet = re.subn(r'(@llvm\.smin\.i32\(i32 %\d+, i32 )13\)', r'\g<1>12)', ir)
    if not adet or sonuc(bagla(d, degisik, '-O3')) != (3, b'', b''):
        raise ValueError('Bozma beklenen sonucu ayırt etmedi')
    print('KIRMIZI kırpma 13 → 12, çıkış 3')
    for ek in ('', ZAMAN):
        yaz(f, kod.split('işlev main()', 1)[0] + ek)
        exe = bagla(d, kos(ikili, '--llvm', f), '-O3', KOK / 'kahin.c')
        if sonuc(exe) != (0, b'100000\n', b''):
            raise ValueError('Sarma veya takma ad')
        panik(exe)
    print('3 kural, olumsuz biçimler, 2 × 100000 eşlik ve 2 × 34 panik izi')


if __name__ == '__main__':
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir='build', prefix='kapi265-') as td:
        kapi(Path(td), sys.argv[1] if len(sys.argv) > 1 else 'build/kemgu')
    print(f'LIG265 OK {monotonic()-bas:.2f} s')
