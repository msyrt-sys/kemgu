"""Yalnız birleşik KEMGU kaynağını üret. Önyükleme ve disk gerekmez."""
from pathlib import Path
import re
import subprocess
import sys


def birlestir(d, kabuk=True):
    if kabuk:
        s = Path("test/bm_x86_uefi_harness.sh").read_text(encoding="utf-8")
        yollar = re.search(r'^RT="([^"]+)"', s, re.M)[1].split()
        yollar.append("runtime/kem_tahliye.kem")
        yollar.extend(re.search(r'kem_os_x86_kabuk.kem\) RT="\$RT ([^"]+)"', s)[1].split())
        yollar.append("test/ornekler/kem_os_x86_kabuk.kem")
    else:
        s = Path("Makefile").read_text(encoding="utf-8")
        yollar = re.search(r'@cat ([^\n]+) > \$\(BUILD\)/kem_os_comb.kem', s)[1].split()
    p = d / ("kabuk.kem" if kabuk else "cekirdek.kem")
    p.write_bytes(b"".join(Path(yol).read_bytes() for yol in yollar))
    subprocess.run([sys.executable, "test/x86_heap_bagla.py", *([] if kabuk else ["--arm"]), p],
                   check=True)
    return p
