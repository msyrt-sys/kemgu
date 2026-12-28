"""Alan, dizi gözü ve yakalanan ad için n/4n. PGM çıktısı bağımsız hesaplanır."""
from pathlib import Path
import sys
from deney121 import BELGE, derle, olc, sinir, calistir


def main(d):
    derleyiciler = ["build/codegen", d / "k"]
    sinir(d, d / "k", "sinir")
    kaynak = (BELGE / "metin.kem").read_text(encoding="utf-8")
    for ad in ("alan", "goz", "yakalanan", "pgm"):
        f = d / (ad + ".kem")
        if ad == "pgm":
            f = BELGE / "pgm.kem"
        else:
            f.write_text(kaynak.replace("m = alan(n, satir)", f"m = {ad}(n, satir)"), encoding="utf-8")
        ikili = [derle(d, c, f, ad + str(i)) for i, c in enumerate(derleyiciler)]
        if ad == "pgm":
            print(ad, end=" ")
            olc([[x] for x in ikili], (b"P2 6 4096 255 " + b"0 96 96 255 255 255 " * 4096 + b"\n", b""), tekrar=8)
            continue
        for n, ek in ((2048, []), (8192, ["x"])):
            print(ad, n, end=" ")
            olc([[x, *ek] for x in ikili], (f"{3 + 4*n}\n OK \n".encode(), b""), tekrar=8)
        for i, c in enumerate(derleyiciler):
            x = derle(d, c, f, ad + "_as" + str(i), True)
            t = calistir([x, "x", "y"], capture_output=True)
            assert t.stdout == b"ilk\nilk OK \naaaaaaaaaaaa\n32771\n OK \n" and not t.stderr, t
            print(x, "ASan OK")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
