"""Her bozmayı ayrı kopyada çalıştır, yalnız beklenen iddia düşerse kabul et."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def dene(dizin, kaynak, eski, yeni, komut, ileti):
    metin = Path(kaynak).read_text(encoding='utf-8')
    if metin.count(eski) != 1:
        raise ValueError(f'Bozma yeri tek değil: {eski}')
    hedef = dizin / kaynak
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_bytes(metin.replace(eski, yeni).encode())
    sonuc = subprocess.run(komut, cwd=dizin, capture_output=True, timeout=10, encoding='utf-8')
    cikti = sonuc.stdout + sonuc.stderr
    if sonuc.returncode != 1 or ileti not in cikti:
        raise AssertionError((ileti, sonuc.returncode, cikti))
    print(f'Bozma yakalandı · rc=1 · {ileti}')


def kos(dizin):
    for ad in ['lsp153/istemci.test.js', 'lsp153/duzenleyici.js', 'lsp160/pencere.py']:
        yol = Path('tests') / ad
        (dizin / yol).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(yol, dizin / yol)
    istemci = 'editor/vscode-kemgu/istemci.js'
    node = ['node', '--test', '--test-name-pattern=kendiliğinden yayın', 'tests/lsp153/istemci.test.js']
    dene(dizin, istemci, 'const belge = acik.get(uri);',
         'if (!kuyruk.size) return; const belge = acik.get(uri);',
         node, 'beklemeyen belgeye yayın kayboldu')
    dene(dizin, istemci, 'version != null && version !== surum', 'false',
         node, 'eski sürüm güncel tanıyı sildi')

    # Yalnız değişen iki modülü kopyala. Diğer kâhinler depodan salt okunur.
    (dizin / 'tests/qemu').mkdir()
    shutil.copyfile('tests/qemu/belge15_kahin.py', dizin / 'tests/qemu/belge15_kahin.py')
    python = [sys.executable, '-B', '-X', 'utf8', '-c',
              f'import sys, runpy; sys.path.append({str(Path("tests/qemu").resolve())!r}); '
              'runpy.run_path("tests/lsp160/pencere.py", run_name="__main__")']
    kaynak = 'tests/qemu/dalga33_pencere_kahin.py'
    dene(dizin, kaynak, 'kapat = x + w - ARA - DUGME', 'kapat = x + w - ARA - DUGME + 1',
         python, "pencere (262,27) beklenen b91c1c görülen 326fb2")
    dene(dizin, kaynak, 'renkler.KAPAT,', '0xba4c58,',
         python, "pencere (262,27) beklenen b91c1c görülen ba4c58")


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build') as td:
        kos(Path(td))
