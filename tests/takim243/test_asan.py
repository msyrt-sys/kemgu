"""Derleyici çağrılarını bir günlükle say, ilk hatanın kaybolmadığını sına."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

BETIK = Path('tools/kosucu/asan243.sh')
BAYRAK = '-fsanitize=address,undefined'
KAYNAKLAR = ('runtime/kdl_runtime.c', 'runtime/kdl_runtime_mmio.c')


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux ASan tarifi')
class Asan(unittest.TestCase):
    def izle(self, metin, hata=''):
        with TemporaryDirectory(dir='build') as td:
            w = Path(td).resolve()
            (w / 'ortam').write_text(metin, encoding='utf-8')
            arac = w / 'clang'
            arac.write_text('''#!/bin/bash
echo "$@" >> "$TMP/iz"
if [[ -n $HATA && $* == *"$HATA"* ]]; then exit 17; fi
touch "${!#}"
''', encoding='utf-8')
            arac.chmod(0o755)
            ortam = dict(os.environ, PATH=f'{w}:{os.environ["PATH"]}', BASH_ENV=str(w / 'ortam'),
                         TMP=str(w), HATA=hata)
            kod = '''set -eu
for i in a b; do
    clang -fsanitize=address,undefined -x ir "$i.ll" -x none runtime/kdl_runtime.c runtime/kdl_runtime_mmio.c -o "$i.exe"
done
clang -O2 -o c.exe
'''
            r = subprocess.run(['bash', '-c', kod, 'test/asan_e2e_denetim.sh'], cwd=w, env=ortam)
            return r.returncode, (w / 'iz').read_text(encoding='utf-8').replace(str(w), 'TMP').splitlines()

    def dogrula(self, metin):
        kod, iz = self.izle(metin)
        self.assertEqual(kod, 0)
        nesneler = ['TMP/' + Path(p).name + '.o' for p in KAYNAKLAR]
        bek = [f'{BAYRAK} -c {p} -o {o}.tmp' for p, o in zip(KAYNAKLAR, nesneler)]
        bek += [f'{BAYRAK} -x ir {i}.ll -x none {" ".join(nesneler)} -o {i}.exe' for i in 'ab']
        self.assertEqual(iz, bek + ['-O2 -o c.exe'])

    def test_paylasim(self):
        metin = BETIK.read_text(encoding='utf-8')
        self.dogrula(metin)
        for eski, yeni in (('command clang "$1" -c', 'command clang -c'),
                           ('! -f $nesne', '-n $nesne')):
            self.assertEqual(metin.count(eski), 1)
            with self.assertRaises(AssertionError):
                self.dogrula(metin.replace(eski, yeni))

    def test_hata(self):
        for hata in (*KAYNAKLAR, 'a.ll'):
            kod, iz = self.izle(BETIK.read_text(encoding='utf-8'), hata)
            self.assertNotEqual(kod, 0)
            self.assertIn(hata, iz[-1])
