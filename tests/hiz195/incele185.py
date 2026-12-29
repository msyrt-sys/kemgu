"""Dalga 185'in ayrı teşhis koşumu. Özgün kapıdaki iki gözlem noktasını güncelle."""
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

from ortak import KOK, oku, sinirla


def degistir(p, once, sonra):
    s = oku(p)
    if s.count(once) != 1:
        raise ValueError((p, once))
    p.write_text(s.replace(once, sonra), encoding="utf-8", newline="")


def dene(d):
    p = d / "hiz185"
    shutil.copytree(KOK.parent / "hiz185", p)
    # D-1136 iç simgeleri -O3 sırasında kaldırabilir.
    degistir(p / "serit.kem.in", "işlev serit185(", "dışa işlev serit185(")
    # Dizi erişiminin k sonekli biçimini de say. Tavanlar aynen kalır.
    for ad in ("al", "yaz"):
        degistir(p / "kapi.py", ad + "h?", ad + "[hk]?")
    sp.run([sys.executable, "-B", p / "kapi.py"], check=True, timeout=90)


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="incele185-") as td:
        dene(Path(td))
