"""Üretken sınamanın bulduğu, henüz onarılmamış kusurlar (`test/uretken_acik`).

İlk satır doğru davranıştır: `// beklenen: RET` ya da `// beklenen: <çıkış> [stdout]`. Kapı her örneğin HÂLÂ yanlış
olduğunu denetler. Doğru sonuç veren örnek kapanmıştır: `cg_korpus` ya da `check_korpus`a taşınmadan kapı yeşil olmaz.
İlk satırı böyle başlamayan dosya, örneklerin içe aktardığı modüldür.
"""
import argparse, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sinirli

DIZIN = Path('test/uretken_acik')
ON = '// beklenen: '


def dogru_mu(a, yol, bek, ikili):
    """Her süreç `sinirli.kos`tan geçer: açık kusurların bir bölümü derleyiciyi sınırsız büyütür (g158, g159)."""
    c = sinirli.kos([a.derleyici, '--check', yol], 60)
    if bek == 'RET':
        return c.kod == 1 and not c.durum
    if c.kod or c.durum:
        return False
    ll = ikili.with_suffix('.ll')
    with open(ll, 'wb') as f:
        i = sinirli.kos([a.derleyici, '--llvm', yol], 60, stdout=f)
    if i.kod or i.durum:
        return False
    if sinirli.kos(['clang', '-w', '-O0', '-x', 'ir', ll, '-x', 'none', a.runtime, '-lm', '-lpthread', '-o', ikili], 60).kod:
        return False
    r = sinirli.kos([ikili], 10)
    kod, _, metin = bek.partition(' ')
    return not r.durum and r.kod == int(kod) and r.cikti.decode('utf-8', 'replace').split() == metin.split()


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
