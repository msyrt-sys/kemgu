"""Birleşik girdi ve çocuk süreç ölçümü. Önyükleme ve disk gerekmez."""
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


def hazirla(d):
    subprocess.run(["cc", "-O2", "-Wall", "-Wextra", Path(__file__).with_name("olc.c"),
                    "-o", d / "olc"], check=True)


def olc(x, arg, d):
    # Alt sürecin CPU ve RSS değerleri. Ölçüm satırı dışındaki stderr aynen korunur.
    with (d / "cik").open("w+b") as cik, (d / "hata").open("w+b") as hata:
        r = subprocess.run([d / "olc", x, *arg], stdout=cik, stderr=hata)
        cik.seek(0)
        hata.seek(0)
        ileti, ayrac, olcum = hata.read().rpartition(b"\nM138 ")
        if not ayrac:
            raise ValueError((arg, r.returncode, olcum[:200]))
        cpu, rss = map(int, olcum.split())
        return (r.returncode, cik.read(), ileti), cpu, rss
