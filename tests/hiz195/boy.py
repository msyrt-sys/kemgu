"""Yalnız içe aktarmanın bağlı ikiliye eklediği kodu ölç."""
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from ortak import bagla, derle, oku, sinirla
from secmeli import kur


def boy(ll, *bayrak):
    exe = bagla(ll, *bayrak)
    sp.run([exe], check=True, timeout=5)
    arac = shutil.which("llvm-size") or "size"
    tablo = sp.check_output([arac, exe], encoding="utf-8", timeout=5)
    return int(tablo.splitlines()[1].split()[0])


def dene(d):
    kur(d)
    main = "işlev main() -> tam32 { ver 0; }\n"
    bos = derle(d, "boy_bos", main)
    ayikla = ("-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections")
    taban = boy(bos)
    kucuk = boy(bos, *ayikla)
    for ad in ("json", "metin", "regex", "dizi", "gruplu", "paralel"):
        yol = ad if ad in ("gruplu", "paralel") else "stdlib::" + ad
        ll = derle(d, "boy_" + ad, f"kullan {yol}::*;\n" + main)
        if "@" + yol.replace("::", ".") + "." not in oku(ll):
            raise ValueError(ad + " IR içinde yok")
        fark = boy(ll) - taban
        gc = boy(ll, *ayikla) - kucuk
        print(ad, "yalnız ithalat (bayt), düz", fark, "ayıklanan", gc, flush=True)
        # C195-001. Kurulu kitaplıktaki tüm modüller düz bağlamada da
        # sınırı geçmeli. Görevli şablon yalnız ayıklamayla kullanılabilir.
        if gc > 4096 or (ad != "paralel" and fark > 4096):
            raise ValueError(ad + " ithalat maliyeti")


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="boy195-") as td:
        dene(Path(td))
