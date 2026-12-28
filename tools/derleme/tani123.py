"""Dalga 123. Depo kökünden, 2 GiB systemd kapsamında seri çalıştırılır."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time


def bellek():
    while int(re.search(r'MemAvailable:\s+(\d+)', Path('/proc/meminfo').read_text())[1]) < 10485760:
        time.sleep(5)


def dokum(derleyici, yol):
    bellek()
    sonuc = subprocess.run([derleyici, '--checkdump', yol], capture_output=True,
                           check=True, timeout=120)
    veri = sonuc.stdout.decode('utf-8')
    if not re.fullmatch(r'OK\n|(?:[A-Z][A-Za-z0-9_]*\t\d+\t\d+\n)+', veri):
        raise ValueError((yol, sonuc.stderr[:200], veri[:200]))
    return [veri, sonuc.stderr.hex()]


def tara(derleyici, hedef, taban):
    dosyalar = subprocess.check_output(['git', 'ls-files', '-z', '*.kem']).decode().split('\0')[:-1]
    once = json.loads(taban.read_text(encoding='utf-8')) if taban else {}
    if taban and not once.keys() <= set(dosyalar):
        raise ValueError('Tabandan dosya eksildi')
    veri = {}
    bas = time.monotonic()
    for i, yol in enumerate(dosyalar, 1):
        if yol not in once and taban:
            once[yol] = dokum('build/codegen', yol)
        veri[yol] = dokum(derleyici, yol)
        if taban and veri[yol] != once[yol]:
            raise ValueError((yol, once[yol][:500], veri[yol][:500]))
        if i % 250 == 0:
            print(i, yol, round(time.monotonic()-bas, 2), flush=True)
    hedef.write_text(json.dumps(veri, ensure_ascii=False), encoding='utf-8', newline='')
    print(len(veri), 'dosya, kabul', sum(v[0] == 'OK\n' for v in veri.values()), 'süre', time.monotonic()-bas)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('hedef', type=Path)
    p.add_argument('--taban', type=Path)
    a = p.parse_args()
    tara(a.derleyici, a.hedef, a.taban)
