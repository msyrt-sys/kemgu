"""Aynı boyutlarla Dalga 112'nin altı programını ve dizi işini yeniden ölç."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from deney112 import KOK, bagla, oku
from dilsinama110_ortak import RT, derle
from dilsinama110_program import ADLAR, c_derle
from dongu113 import uzman
from kucuk112 import kucuk
from olcum112 import buyut, olc


def ana():
    cpu = max(os.sched_getaffinity(0))
    for ad in ["dizi", *ADLAR]:
        with TemporaryDirectory(dir="build", prefix="tekrar113-") as td:
            d = Path(td)
            g = d / "g"
            c_derle(d, "sure")
            if ad == "dizi":
                x, ek = kucuk(d, ad, RT, g, True)
                yeni = uzman(oku(d / "temel.ll"))
                x = {"C": x["C"], "K": x["K"], "D": bagla(d, "deney", yeni, RT)}
                olc(d, cpu, ad, x, g, ek)
            else:
                g.write_bytes(buyut(ad))
                x = {"C": c_derle(d, ad), "K": derle(d, oku(KOK / (ad + ".kem")))}
                olc(d, cpu, ad, x, g)


if __name__ == "__main__":
    ana()
