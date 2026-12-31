"""G540 • Isınmış oturumda kalıcı RSS büyümesini yakala."""
import argparse
import sys

from olc import egim, olc


def sinir(adet):
    # En kısa çift yarım koşumdur. Tek 64 KiB basamağın bu aralıktaki
    # eğimini tolere et. 20 bin adımda 6,5536 B/adım, 100 binde 1,31072.
    return 65536 / (adet // 2)


def denetle(adet):
    # Sayfa sınırında duran sabit bellek geçmeli, 16 B/adım büyüyen
    # merdiven 4 KiB ve 64 KiB sayfalarda da yakalanmalı.
    for sayfa in (4096, 65536):
        x = range(0, adet + 1, adet // 100)
        sabit = [(i, sayfa * (i >= adet // 2)) for i in x]
        artan = [(i, (16 * i // sayfa) * sayfa) for i in x]
        if not egim(sabit) <= sinir(adet) < egim(artan):
            raise ValueError(f"Eğim denetimi bozuk, sayfa={sayfa}")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("kem")
    a.add_argument("--uzun", action="store_true")
    sec = a.parse_args()
    adet = 100000 if sec.uzun else 20000
    denetle(adet)
    if not sys.platform.startswith("linux"):
        print("ATLANDI: LSP168 RSS ölçümü için Linux /proc gerekli")
    else:
        veri = olc(sec.kem, "didChange", adet, sure=180 if sec.uzun else 20)
        hiz = egim(veri)
        print(f"LSP168 {adet} adım, {len(veri)} RSS örneği, "
              f"eğim {hiz:.2f} B/adım, sınır {sinir(adet):.2f} B/adım")
        if hiz > sinir(adet):
            raise SystemExit("LSP168 KIRMIZI: oturum belleği büyüyor")
