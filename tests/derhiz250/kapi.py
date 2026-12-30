"""Kaynak yamalarının kısa kapısı. Bütün depo taraması kusak.py ile ayrı koşar."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kusak import ic_sinama, kusak
from kur import bagla, derle, kopyala
from yazanlar import yazanlar
from eslik import ESKI, ayni, sonuc
from olc import girdiler, kur, metin, olc, topla, yaz
from olcek import islevler, kaynak


def kazanc(ad, eski, yeni):
    if not 0 < yeni <= eski * 97 // 100:
        raise ValueError((ad, eski, yeni))


def olcum(d, ir):
    adlar = kur(d, ir.decode("utf-8"))
    g = girdiler(d)
    v = {}
    for ad, n in (("sabit", 256), ("ciplak", 512)):
        p = d / "kat.kem"
        yaz(p, kaynak(ad, n))
        isler = islevler(olc(d, adlar, [p]))
        v[ad] = sum(isler.values()) if ad == "sabit" else isler["ciplak_mi"]
    masa = olc(d, adlar, g["masa"])
    v["ad"] = sum(t.get("mangle", [0] * 5)[4] for t in masa.values())
    v["büyüme"] = sum(topla(t)[3] for t in masa.values())
    v["birleşim"] = sum(topla(t)[4] for t in olc(d, adlar, g["1000"]).values())
    return v


def dene(d):
    p = kopyala(d)
    yazanlar(metin(p))
    ic_sinama(d, p)
    ir = derle(p)
    aday = bagla(d, "aday", ir)
    ikinci = kusak(d, p, aday)
    for rc, ornek in enumerate(("işlev main() -> tam32 { ver 1 + 2; }",
                                "işlev main() -> tam32 { ver tanimsiz; }")):
        girdi = d / "ornek.kem"
        yaz(girdi, ornek + "\n")
        for mim in ([], ["--mimari", "arm64"], ["--mimari", "x86_64-none"]):
            args = [*mim, girdi]
            once = sonuc(ESKI, args)
            if once[0] != rc:
                raise ValueError((args, rc, once[0]))
            for x in (aday, ikinci):
                ayni(once, sonuc(x, args), args)
    once = olcum(d, Path("build/codegen.ll").read_bytes())
    sonra = olcum(d, ir)
    for ad, eski in once.items():
        kazanc(ad, eski, sonra[ad])
        # Aynı girdide aday geri alındığında ölçüm kırmızı olmalı.
        try:
            kazanc(ad, eski, eski)
        except ValueError:
            print(ad, eski, sonra[ad], flush=True)
        else:
            raise RuntimeError(ad)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="derhiz250-") as tmp:
        dene(Path(tmp))
    print("DERHIZ250 OK iki kuşak, üç hedef, beş kazanç")
