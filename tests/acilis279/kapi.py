"""İki olc modülünü ayrı süreçlerde yükle. Her seferinde tek konuk çalışsın."""
import subprocess
import sys

YOLLAR = ['tests/acilis223', 'tests/qemu', 'tests/drivers/uart', 'tests/drivers/disk',
          'tests/drivers/ag', 'tools', 'tools/codex']


if __name__ == '__main__':
    for mimari, ad in [('aarch64', 'arm'), ('x86_64', 'pc')]:
        komut = [sys.executable, '-B', '-u', '-X', 'utf8', 'tools/kapi/konak.py', 'yalniz:'+mimari]
        for betik, yollar in [('piksel', ['tests/x86ilkel253']), ('olcum', YOLLAR)]:
            subprocess.run([*komut, *yollar, '--', f'tests/acilis279/{betik}.py', ad], check=True)
