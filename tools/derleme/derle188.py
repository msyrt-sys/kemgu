"""Depo kökünden, build/kemgu ile program veya hazır ölçüm hedefi derle."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from olcum188 import ADLAR, hazirla, kaynak_ir
from onbellek188 import Onbellek, acik
from parca188 import derle


def ana():
    bas = perf_counter()
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--hedef", choices=ADLAR)
    g.add_argument("kaynak", nargs="?", type=Path)
    p.add_argument("-o", required=True, type=Path)
    p.add_argument("--kip", choices=["tek", "parca", "thin", "gelistir"], default="tek")
    p.add_argument("-j", type=int, choices=range(1, 9), default=2)
    p.add_argument("--temiz", action="store_true")
    a = p.parse_args()
    if a.o.is_symlink() or a.o.is_dir() or (a.kaynak and a.kaynak.resolve() == a.o.resolve()):
        p.error("Çıktı için ayrı bir dosya seçin")
    with TemporaryDirectory(dir=a.o.parent, prefix="derle188-") as tmp:
        d = Path(tmp)
        if a.kaynak:
            kaynak, ek, cc, bag = a.kaynak, [], ["-O2"], ["build/kdl_runtime.o"]
        else:
            kaynak, ek, cc, bag = hazirla(d, a.hedef)
        ir = kaynak_ir(d, kaynak, ek)
        if a.kip == "gelistir":
            cc = ["-O0" if f == "-O2" else f for f in cc if f != "-flto"]
            if a.hedef == "derleyici":
                bag = ["build/kdl_runtime.o"]
        n = a.j if a.kip in ("parca", "thin") else 1
        depo = None if a.temiz or not acik() else Onbellek()
        sonuc = derle(d, ir, cc, bag, n, n, a.kip == "thin", depo=depo)
        os.replace(d / "program", a.o)
        print(json.dumps(dict(kip=a.kip, toplam=perf_counter() - bas, **sonuc)))


if __name__ == "__main__":
    ana()
