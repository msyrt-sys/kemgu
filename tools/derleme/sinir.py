"""Derleyicinin sabit sınırlarının iki yanı (D-1329): zincir, dallanma ve derinlik ailelerini üretir.

Her örnek için beklenen tanı kodu (ilk satır) ailenin tanımından gelir; kabul edilenler derlenip koşar, çıkış 42 olmalıdır.
Süre sınırı üstel büyümeyi yakalar: düzeltmeden önce `dal14` 20 GB, `iki28` 60 saniyede bitmiyordu."""
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

KOD, OBJ, CC = sys.argv[1], sys.argv[2], sys.argv[3].split()
SURE = 60


def zincir(n, son, kat=1):
    g = ''.join(f'gerçekzamanlı işlev a{i}() -> tam32 {{ ver {" + ".join([f"a{i+1}()"]*kat)}; }}\n' for i in range(n))
    return {'ana': g+f'gerçekzamanlı işlev a{n}() -> tam32 {{ ver {son}; }}\nişlev main() -> tam32 {{ ver {'a0() - a0() + 42' if kat == 1 else '42'}; }}\n'}   # iki kat çağrı koşarken de üsteldir


def sabitler(n):
    g = ''.join(f'sabit S{i}: tam32 = S{i+1};\n' for i in range(n))+f'sabit S{n}: tam32 = 42;\n'
    return {'ana': g+'gerçekzamanlı işlev f() -> tam32 { ver S0; }\nişlev main() -> tam32 { ver f(); }\n'}


def yayim(n, yildiz, dal=False):
    ad = '*' if yildiz else '{f}'
    d = {f'm{n}': 'genel işlev f() -> tam32 { ver 42; }\n', 'ana': f'kullan m0::{ad};\nişlev main() -> tam32 {{ ver f(); }}\n'}
    for i in range(n):
        d[f'm{i}'] = f'genel kullan m{i+1}::{ad};\n' if not dal else f'genel kullan b{i}::*;\ngenel kullan c{i}::*;\n'
        if dal:
            d[f'b{i}'] = d[f'c{i}'] = f'genel kullan m{i+1}::*;\n'
    return d


def nitelikli(n):
    d = yayim(n, False)
    d['ana'] = 'kullan m0;\nişlev main() -> tam32 { ver m0::f(); }\n'
    return d


def cevrim():
    return {'m0': 'genel kullan m1::*;\n', 'm1': 'genel kullan m0::*;\n', 'ana': 'kullan m0::*;\nişlev main() -> tam32 { ver f(); }\n'}


def blok(n):
    return {'ana': 'işlev main() -> tam32 {\n'+'{ '*n+'}'*n+'\n    ver 42;\n}\n'}


def tip(n):
    return {'ana': f'işlev f(d: {"Dizi<"*n}tam32{">"*n}) -> tam32 {{ ver 42; }}\nişlev main() -> tam32 {{ ver f([]); }}\n'}


AILE = {
    'zincir33': (zincir(33, 1), 'OK'), 'zincir200': (zincir(200, 1), 'OK'), 'zincir400': (zincir(400, 1), 'RT005'),
    'cevrim33': (zincir(33, 'a0()'), 'RT003'), 'cevrim34': (zincir(34, 'a0()'), 'RT003'), 'cevrim200': (zincir(200, 'a0()'), 'RT003'),
    'ic_cevrim': (zincir(60, 'a30()', 2), 'RT003'), 'iki28': (zincir(28, 0, 2), 'OK'), 'iki200': (zincir(200, 0, 2), 'OK'),
    'sabit33': (sabitler(33), 'OK'), 'sabit200': (sabitler(200), 'OK'), 'sabit300': (sabitler(300), 'RT005'),
    'yayim8': (yayim(8, False), 'OK'), 'yayim9': (yayim(9, False), 'OK'), 'yayim40': (yayim(40, False), 'OK'),
    'nitel9': (nitelikli(9), 'OK'), 'nitel40': (nitelikli(40), 'OK'),
    'yildiz16': (yayim(16, True), 'OK'), 'yildiz17': (yayim(17, True), 'OK'), 'yildiz40': (yayim(40, True), 'OK'),
    'dal14': (yayim(14, True, True), 'OK'), 'yildiz_cevrim': (cevrim(), 'T002'),
    'blok126': (blok(126), 'OK'), 'blok128': (blok(128), 'P072'), 'blok20000': (blok(20000), 'P072'),
    'tip100': (tip(100), 'OK'), 'tip128': (tip(128), 'P072'), 'tip20000': (tip(20000), 'P072'),
}


def kos(*k):
    def sinirla():
        resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
        resource.setrlimit(resource.RLIMIT_STACK, (8 << 20, 8 << 20))
    return subprocess.run(k, capture_output=True, timeout=SURE, preexec_fn=sinirla if sys.platform == 'linux' else None)


def bir(d, ad, dosyalar, bek):
    for m, s in dosyalar.items():
        (d/f'{m}.kem').write_text(s, encoding='utf-8', newline='')
    ana = str(d/'ana.kem')
    try:
        r = kos(KOD, '--checkdump', ana)
    except subprocess.TimeoutExpired:
        return f'{ad}: denetim {SURE} saniyede bitmedi'
    kodlar = {x.split()[0].decode() for x in r.stdout.splitlines() if x.strip()}
    if r.returncode < 0 or bek not in kodlar or (bek == 'OK') != (kodlar == {'OK'}):
        return f'{ad}: beklenen {bek}, gelen {sorted(kodlar)} çıkış {r.returncode}'
    u = kos(KOD, '--llvm', ana)
    if (u.returncode == 0) != (bek == 'OK'):
        return f'{ad}: üretim çıkışı {u.returncode}, denetim {bek}'
    if bek == 'OK':
        (d/'a.ll').write_bytes(u.stdout)
        c = subprocess.run([*CC, '-w', '-x', 'ir', str(d/'a.ll'), '-x', 'none', OBJ, '-lm', '-lpthread', '-o', str(d/'a.out')], capture_output=True)
        if c.returncode:
            return f'{ad}: bağlanmadı: {c.stderr.decode(errors="replace")[:200]}'
        k = kos(str(d/'a.out')).returncode
        if k != 42:
            return f'{ad}: çıkış {k}, beklenen 42'
    return ''


def main():
    hata = []
    with tempfile.TemporaryDirectory() as t:
        for ad, (dosyalar, bek) in AILE.items():
            d = Path(t)/ad
            d.mkdir()
            if s := bir(d, ad, dosyalar, bek):
                hata.append(s)
    for s in hata:
        print('  ✗', s)
    print(f'sinir: {len(AILE)-len(hata)}/{len(AILE)}')
    return 1 if hata or len(AILE) < 25 else 0


if __name__ == '__main__':
    sys.exit(main())
