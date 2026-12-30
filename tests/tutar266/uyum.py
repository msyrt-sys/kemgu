"""Yerel karşılaştırma. Geçmişi bulunmayan CI koşumunda Başvuru260 kullanılır."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

from aritmetik import kosum

TABAN = "520de9d516cff8c81b01a461874b92d93f613dd5"


def eski_ornekler():
    yollar = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", TABAN, "stdlib"])
    for ad in yollar.decode().splitlines():
        yol = Path(ad)
        if yol.suffix != ".kem" or "kripto" in yol.parts:
            continue
        veri = subprocess.check_output(["git", "show", TABAN + ":" + ad]).decode()
        _, _, ek = veri.partition(kosum.belge.AYRAC)
        _, ornekler = kosum.belge.yorumlar(yol, [s[4:] for s in ek.splitlines()])
        for o in ornekler:
            yield yol, o


def denetle():
    ozet = sha256()
    adet = 0
    for yol, o in eski_ornekler():
        with tempfile.TemporaryDirectory(dir="build", prefix="uyum266-") as td:
            ikili = kosum.derle(Path(td), o.kod)
            r = kosum.calistir(ikili, yol.stem == "ag", o.panik)
            kosum.dogrula(o, r)
            if adet == 0:
                try:
                    kosum.dogrula(replace(o, cikti=o.cikti + "x"), r)
                except ValueError:
                    print("KIRMIZI eski çıktı sonuna bir bayt eklendi")
                else:
                    raise AssertionError("Sessiz çıktı bozması")
            ozet.update(repr((o.kod, r.returncode, r.stdout, r.stderr)).encode())
            adet += 1
    if adet != 52:
        raise ValueError(f"Taban örnekleri eksik veya fazla {adet}")
    print(adet, ozet.hexdigest())


if __name__ == "__main__":
    denetle()
