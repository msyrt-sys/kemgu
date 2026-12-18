"""Konuk üreticisini kurarken kullanılan gerçek derleme birimini say."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
from surec_elf import ORTAK, ir_parcalari

PARCA = Path('test/kullanici/parcalar/ir_elf.kem')


def kaynak(w, d):
    birim = w / 'uret.kem'
    birim.write_bytes(b''.join(Path(p).read_bytes() for p in (*ORTAK, PARCA)))
    ir_parcalari(w, d, PARCA, birim)
    return birim


def olc(ir):
    veriler = Counter()
    ad = None
    for satir in ir.decode().splitlines():
        if satir.startswith('define '):
            ad = satir.split('@', 1)[1].split('(', 1)[0]
            veriler['işlev'] += 1
            veriler['main'] += int(ad == 'main')
        elif satir == '}':
            ad = None
        elif ad is None:
            if satir.startswith('@.str.'):
                veriler['dizgi'] += 1
            elif satir.startswith('@') and 'global ' in satir:
                veriler['küresel'] += 1
        else:
            komut = re.sub(r'^%\d+ = ', '', satir.strip())
            m = re.match(r'(and|or|xor|ptrtoint|inttoptr|select|insertvalue|extractvalue) ', komut)
            if m:
                veriler[m[1]] += 1
            elif re.match(r'call \w+ asm ', komut):
                veriler['asm'] += 1
    return dict(veriler)


def kos(w, d):
    komut = [d, '--llvm', '--mimari', 'x86_64-none']
    tek = subprocess.run([*komut, PARCA], capture_output=True)
    assert tek.returncode == 1 and b'T002' in tek.stderr, (d, tek.returncode)
    birim = kaynak(w, d)
    ir = subprocess.check_output([*komut, birim])
    sayi = olc(ir)
    assert len(ir) > 65536 and sayi['main'] == 0 and sayi['işlev'] > 128
    print(d, PARCA.stat().st_size, birim.stat().st_size, len(ir), sayi)


if __name__ == '__main__':
    for d in ('build/kemgu', 'build/codegen'):
        with TemporaryDirectory(dir='build') as gecici:
            kos(Path(gecici), d)
