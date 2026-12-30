"""Üç ardışık katlamada aynı işlevlerin kendi blok maliyetini karşılaştır."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from olc import girdiler, kur, metin, olc, yaz


def islevler(olcum):
    toplam = Counter()
    for evre in olcum.values():
        toplam.update({ad: v[0] for ad, v in evre.items()})
    return toplam


def kaynak(ad, n):
    if ad == "sabit":
        return "işlev main() -> tam32 { ver " + " + ".join(["1"]*n) + "; }\n"
    if ad == "yerel":
        return ("işlev main() -> tam32 {\n" +
                "".join(f"değişken x{i}: tam32 = {i};\n" for i in range(n)) +
                f"ver x{n-1}; }}\n")
    if ad == "islev":
        return "".join(f"işlev f{i}() -> tam32 {{ ver {i}; }}\n" for i in range(n)) + \
               "işlev main() -> tam32 { ver f0(); }\n"
    if ad == "ciplak":
        ornek = metin(Path("test/cg_korpus/cg_ciplak.kem"))
        bas = ornek.index("çıplak işlev tahsis(")
        son = ornek.index("işlev main()")
        return ornek[:bas] + "".join(ornek[bas:son].replace("tahsis(", f"t{i}(")
                                     for i in range(n)) + ornek[son:].replace("tahsis(", "t0(")
    raise ValueError(ad)


def katla(d, adlar, ad):
    boy = 32 if ad == "sabit" else 64
    seri = []
    p = d/"kat.kem"
    for i in range(4):
        yaz(p, kaynak(ad, boy << i))
        seri.append(islevler(olc(d, adlar, [p])))
    print(ad, boy, [sum(t.values()) for t in seri])
    for fn, _ in seri[-1].most_common():
        v = [t[fn] for t in seri]
        if v[0] and all(3.5 <= b/a <= 4.5 for a, b in zip(v, v[1:])):
            print(fn, v)
    return seri


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="olcek245-") as td:
        d = Path(td)
        adlar = kur(d, metin(Path(sys.argv[1] if sys.argv[1:] else "build/codegen.ll")))
        toplam = Counter()
        for ad, args in girdiler(d).items():
            s = islevler(olc(d, adlar, args))
            toplam.update(s)
            print(ad, s.most_common(15), flush=True)
        print("Toplam", toplam.most_common(15))
        for ad in ("yerel", "islev", "ciplak", "sabit"):
            katla(d, adlar, ad)
