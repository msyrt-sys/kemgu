"""Üretken sınamanın bulduğu, henüz onarılmamış kusurlar (`test/uretken_acik`).

İlk satır doğru davranıştır: `// beklenen: RET` ya da `// beklenen: <çıkış> [stdout]`. Kapı her örneğin HÂLÂ yanlış
olduğunu denetler. Doğru sonuç veren örnek kapanmıştır: `cg_korpus` ya da `check_korpus`a taşınmadan kapı yeşil olmaz.
İlk satırı böyle başlamayan dosya, örneklerin içe aktardığı modüldür.
"""
import argparse, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIZIN = Path('test/uretken_acik')
ON = '// beklenen: '


def dogru_mu(a, yol, bek, ikili):
    def kos(*k, **o):
        return subprocess.run([str(x) for x in k], capture_output=True, timeout=60, **o)
    c = kos(a.derleyici, '--check', yol)
    if bek == 'RET':
        return c.returncode == 1
    i = kos(a.derleyici, '--llvm', yol)
    if c.returncode or i.returncode:
        return False
    if kos('clang', '-w', '-O0', '-x', 'ir', '-', '-x', 'none', a.runtime, '-lm', '-lpthread', '-o', ikili,
           input=i.stdout).returncode:
        return False
    r = kos(ikili)
    kod, _, metin = bek.partition(' ')
    return r.returncode == int(kod) and r.stdout.decode('utf-8', 'replace').split() == metin.split()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--runtime', default='build/kdl_runtime.o')
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir='build') as td, ThreadPoolExecutor(4) as h:
        def bir(yol):
            ilk = yol.read_text(encoding='utf-8').split('\n', 1)[0]
            if not ilk.startswith(ON):
                return None
            return yol.name, dogru_mu(a, yol, ilk[len(ON):].strip(), Path(td) / (yol.stem + '.exe'))
        s = [x for x in h.map(bir, sorted(DIZIN.glob('*.kem'))) if x]
    kapanan = [ad for ad, tamam in s if tamam]
    for ad in kapanan:
        print(f'KAPANMIŞ {ad}: korpusa taşı')
    print(f'Üretken açıklar: {len(s) - len(kapanan)} açık, {len(kapanan)} kapanmış')
    return bool(kapanan)


if __name__ == '__main__':
    sys.exit(main())
