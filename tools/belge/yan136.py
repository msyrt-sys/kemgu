"""Birleşik önerinin altınlarını, belgelerini ve iki tüketicisini temiz kopyada doğrula."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from envanter136 import DIZIN, KAYNAK, oku
from oneri136 import kos
from tani136 import kurallar


def hazirla(d, derleyici):
    # İçe aktarılan modüller de gerekir. Eksik modül yeni T040 üreterek sonucu değiştirir.
    yollar = subprocess.check_output([
        'git', 'ls-files', '-z', '--', '*.kem', 'test', 'stdlib', 'tools/altin', 'tools/belge',
        'tools/lsp', 'tools/kural', 'tests/derleyici', 'tests/girdi98', 'tests/kural', 'tests/altin',
        'belgeler/dil', 'belgeler/kitap', 'docs/drivers/codex82_c_testleri.tsv',
    ]).decode().rstrip('\0').split('\0')
    for yol in yollar + ['selfhost/konak.kem']:
        hedef = d / yol
        hedef.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(yol, hedef)
    for ad in ('p', 't', 'g', 'k', 'altin', 'belge', 'kural', 'girdi98'):
        yama = DIZIN / (ad + '.patch')
        kos('git', 'apply', '--check', yama)
        ek = ['-C0'] if ad in ('t', 'g', 'k') else []
        kos('git', 'apply', *ek, '--directory=' + str(d), yama)
    if (d / KAYNAK).read_bytes() != (derleyici.parent / KAYNAK).read_bytes():
        raise ValueError('İkili yanındaki kaynak dört yamayla uyuşmuyor')
    (d / 'build').mkdir()
    shutil.copy(derleyici, d / 'build/kemgu')


def dogrula(d):
    for s in oku(d / 'tools/belge/tani_nedenleri.tsv').splitlines():
        k, m = s.split('\t')
        if list(kurallar(k, m)):
            raise ValueError(s)
    kos(sys.executable, '-B', 'tools/belge/dil_uret.py', cwd=d)
    kitap = d / 'belgeler/kitap/tani-dizini.md'
    once = kitap.read_bytes()
    kos(sys.executable, '-B', 'tools/belge/tani_dizini.py', cwd=d)
    if once != kitap.read_bytes():
        raise ValueError('Kitap dizini güncel değil')
    for arac in ['tests/derleyici/cli_kahin.py', 'tools/lsp/kos.py', 'tools/altin/miras.py', 'tools/altin/cikti.py']:
        ek = ['--isci', '2'] if arac.endswith('cikti.py') else []
        kos(sys.executable, '-B', arac, '--derleyici', 'build/kemgu', *ek, cwd=d)
    kos(sys.executable, '-B', '-c', """
import sys
sys.path.insert(0, 'tests/girdi98')
from kapi import Kayit, yarim, kurtarma, nul, denetle
k = Kayit()
yarim(k)
kurtarma()
nul(k)
rc, t = denetle('işlev f(){ değişken sepet = 1; sepeti; }'.encode())
if rc != 1 or len(t) != 1 or 'mi demek istediniz?' not in t[0][3]:
    raise ValueError(t)
""", cwd=d)
    kos(sys.executable, '-B', '-c', """
import sys
sys.path.insert(0, 'tools/kural')
from isaretle import KAYNAK, isaretle
from pathlib import Path
_, a = isaretle(Path(sys.argv[1]).read_text(encoding='utf-8'))
kaynak, b = isaretle(KAYNAK.read_text(encoding='utf-8'))
def kayit(n):
    return {(i, p.kod, p.islev, p.tur) for i, p in n.items()}
if kayit(a) != kayit(b):
    raise ValueError('Ölçüm noktaları değişti')
print(len(b), 'ölçüm noktası korundu')
KAYNAK.with_name('isaretli.kem').write_text(kaynak, encoding='utf-8', newline='')
""", KAYNAK.resolve(), cwd=d)
    kos('build/kemgu', '--llvm', '--tahliye', 'selfhost/isaretli.kem', cwd=d, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='yan-', dir='build/oneri') as td:
        dizin = Path(td).resolve().relative_to(Path.cwd())
        hazirla(dizin, Path(sys.argv[1]))
        dogrula(dizin)
