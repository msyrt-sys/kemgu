"""Çalışma zamanını ve bütün LLVM işlevlerini ASan ile kur. Linux, 8 MiB yığın."""
import os
from pathlib import Path
import resource
import sys
from tempfile import TemporaryDirectory

import asan130
import dogrula130
from olcum138 import birlestir
from olcum import yaz
from kapi import grafik


def ana(taban, ir):
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    dogrula130.TABAN = taban
    with TemporaryDirectory(dir="build", prefix="asan138-") as td:
        d = Path(td)
        kabuk = birlestir(d)
        # Dalga 130 aracı kabuk yolunu üçüncü argümandan okur.
        sys.argv[2] = str(kabuk)
        asan130.dene(ir, d)
        # Son sekiz grafik eşiği sıfıra ayarlar. Zinciri ve büyük bir girdiyi
        # aynı koşulda, gerçek kabuk IR'ını ise olağan eşikte karşılaştır.
        for ad in ("çağrı", "yelpaze"):
            p = grafik(ad, 400)
            p["ana"] = "//" + "a"*600000 + "\n" + p["ana"]
            yol = yaz(d / ("uzun-" + ad), p)
            dogrula130.esle(d / "asan", "--llvm", yol)
            print("ASan sıfır eşik", ad, "400 OK", flush=True)
        os.environ.pop("KEMGU_TAHLIYE_ESIK", None)
        dogrula130.esle(d / "asan", "--llvm", "--mimari", "x86_64-none", kabuk)
        print("ASan kabuk --llvm OK", flush=True)


if __name__ == "__main__":
    ana(Path(sys.argv[1]), Path(sys.argv[2]))
