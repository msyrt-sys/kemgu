"""Annotasyon silme sınaması [G97]: her `değişken x: T = v` için `: T` silinir.

Denetleyici silinmiş programı kabul ediyorsa program ya aynı sonucu vermeli ya da derlenmemelidir;
farklı sonuç SESSİZ YANLIŞ'tır ve hiçbir listeyle bağışlanmaz. Derlenmeyenler (geçersiz IR) bilinen açık
listesinde (`test/olcum/anotasyon_acik.tsv`) olmalıdır; bayat satır da hatadır.
"""
import argparse, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from onbellek188 import Onbellek, acik

KOK = Path(__file__).resolve().parents[2]
ACIK = KOK / 'test/olcum/anotasyon_acik.tsv'
DIZINLER = ('test/cg_korpus', 'test/snapshots', 'test/ornekler')
EN_BUYUK = 20000        # bayt; büyük örnekler çekirdek/ağ programlarıdır
EN_AZ = 1200            # geçerli varyant; boş tarama yeşil vermesin
DESEN = re.compile(r'(değişken (\w+)): ([^=;{}]+?)( = )')


def kos(derleyici, kaynak, ikili):
    """'RED' | 'GECERSIZ' | 'ZAMAN' | (çıkış, stdout)"""
    i = subprocess.run([derleyici, '--llvm', str(kaynak)], capture_output=True, cwd=KOK)
    if i.returncode:
        return 'RED'
    # Eşdeğer yazım ve anotasyon kapıları aynı kaynakları deniyor. Yalnız
    # nesneyi paylaş. Çalışma zamanını yeniden bağla, her varyantı çalıştır.
    nesne = ikili.with_name(ikili.name + '.o')
    bayrak = ['-w', '-O0']

    def uret():
        subprocess.run(['clang', *bayrak, '-x', 'ir', '-', '-c', '-o', nesne],
                       input=i.stdout, capture_output=True, cwd=KOK, check=True)

    try:
        if acik():
            Onbellek().al(i.stdout, bayrak, nesne, uret)
        else:
            uret()
        subprocess.run(['clang', nesne, 'build/kdl_runtime.o', '-lm', '-lpthread', '-o', ikili],
                       capture_output=True, cwd=KOK, check=True)
    except subprocess.CalledProcessError:
        return 'GECERSIZ'
    finally:
        nesne.unlink(missing_ok=True)
    try:
        r = subprocess.run([str(ikili)], capture_output=True, timeout=30, stdin=subprocess.DEVNULL, cwd=KOK)
    except subprocess.TimeoutExpired:
        return 'ZAMAN'
    finally:
        ikili.unlink()
    return r.returncode, r.stdout


def dosya(derleyici, yol, dizin):
    s = yol.read_text(encoding='utf-8')
    kok = kos(derleyici, yol, dizin / yol.stem)
    if not isinstance(kok, tuple):
        return 0, []
    n, fark = 0, []
    for j, m in enumerate(DESEN.finditer(s)):
        y = dizin / f'{yol.stem}_{j}.kem'
        y.write_text(s[:m.end(1)] + s[m.start(4):], encoding='utf-8', newline='')
        b = kos(derleyici, y, y.with_suffix('.out'))
        y.unlink()
        if b == 'RED':
            continue
        n += 1
        if b != kok:
            satir = s.count('\n', 0, m.start()) + 1
            fark.append((yol.name, m[2], m[3], satir, kok[0], b if isinstance(b, str) else b[0]))
    return n, fark


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--is', dest='isci', type=int, default=min(10, os.cpu_count() or 1))
    p.add_argument('--dosya', nargs='*', type=Path, help='yalnız bu kaynaklar; liste ve sayı denetimi yapılmaz')
    a = p.parse_args()
    if os.name == 'nt':
        print('ATLANDI (Windows: ~4000 süreç başlatır): anotasyon; aynı üretici Linux ve ARM64 takımında ölçülür')
        return 0
    derleyici = str(Path(a.derleyici).resolve())
    kaynak = a.dosya or [f for d in DIZINLER for f in sorted((KOK / d).glob('*.kem'))
                         if f.stat().st_size < EN_BUYUK and 'işlev main' in f.read_text(encoding='utf-8')]
    with tempfile.TemporaryDirectory(dir=KOK / 'build', prefix='anotasyon-') as td, ThreadPoolExecutor(a.isci) as h:
        sonuc = list(h.map(lambda f: dosya(derleyici, f, Path(td)), kaynak))
    say, fark = sum(n for n, _ in sonuc), [x for _, f in sonuc for x in f]
    acik = set() if a.dosya else {tuple(s.split('\t')) for s in ACIK.read_text(encoding='utf-8').splitlines()
                                  if s and not s.startswith('#')}
    hata, gorulen = 0, set()
    for ad, x, tip, satir, bek, olc in fark:
        k = (ad, x, tip)
        if olc == 'GECERSIZ' and k in acik:
            gorulen.add(k)
            continue
        hata += 1
        tur = 'GEÇERSİZ IR (listede yok)' if olc == 'GECERSIZ' else 'SESSİZ YANLIŞ'
        print(f'🔴 {tur} {ad}:{satir} `{x}: {tip}` silinince {bek} → {olc}')
    for k in sorted(acik - gorulen):
        hata += 1
        print('🔴 bayat açık satırı, silin:', *k)
    if not a.dosya and say < EN_AZ:
        hata += 1
        print(f'🔴 yalnız {say} geçerli varyant (en az {EN_AZ})')
    print(f'=== annotasyon silme: {len(kaynak)} kaynak, {say} varyant, {len(gorulen)} bilinen açık, {hata} hata ===')
    return 1 if hata else 0


if __name__ == '__main__':
    sys.exit(main())
