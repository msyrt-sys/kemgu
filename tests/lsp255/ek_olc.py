"""Kısa ve uzun gövdelerde aynı adın bütün başvurularını ölç."""
from time import perf_counter_ns
import sys
from olc import konum, kaynak, oturum, denetle, URI


def olc(komut):
    uzun = "işlev yine(x: tam32) -> tam32 {\n" + "    yazdir_tam(x);\n" * 1000 + "    ver x;\n}"
    for metin, yer, adet in [(kaynak(40000), konum(39998, 11), 800),
                             (uzun, konum(0, len("işlev yine(")), 1002)]:
        with oturum(komut) as o:
            tani = o.ac(metin)
            denetle(not tani, tani)
            for tur in ("references", "rename"):
                sure = []
                for _ in range(3):
                    bas = perf_counter_ns()
                    cevap = o.belge(tur, yer, newName="yeni")
                    sure.append((perf_counter_ns()-bas)/1e6)
                    sonuc = cevap if tur == "references" else cevap["changes"][URI]
                    denetle(len(sonuc) == adet, len(sonuc))
                print(adet, tur, "en az ms", round(min(sure), 3), flush=True)


if __name__ == "__main__":
    olc(sys.argv[1:] or [sys.executable, "-B", "tools/lsp/sunucu.py"])
