"""Belgeden üretilen programları gerçek derleyiciyle karşılaştır."""
import argparse
from collections import Counter
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.belge.gramer150 import BELGE, oku, taniklar
from tools.derleme.gramer150_derleyici import Derleyici
from tools.belge.tani150 import Tanima
from karsilastir150 import korpus, degistir
from oncelik150 import oncelik, sinirlar


TABLO = Path("tests/belge/gramer150.tsv")


def uret(kurallar, der):
    programlar = {}
    sayilar = Counter()
    for dal, kaynak in taniklar(kurallar):
        programlar.setdefault(kaynak, []).append(dal)
        sayilar[dal.split(":")[0].split(".")[0]] += 1
    if set(sayilar) != kurallar.keys():
        raise ValueError("Tanıksız üretim")
    hatalar = []
    for kaynak, dallar in programlar.items():
        red = der.dene(kaynak)
        if red:
            hatalar.append((dallar, kaynak, sorted(red)))
    if hatalar:
        raise ValueError(f"Belgeden derleyiciye {len(hatalar)} fark: {hatalar}")
    print(f"{len(sayilar)} üretim, {sum(sayilar.values())} dal, {len(programlar)} ayrı program geçti.",
          file=sys.stderr)
    return programlar


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tablo", action="store_true", help="Başarılı koşumda dal, kaynak ve sonucu TSV olarak yaz")
    p.add_argument("--uzun", action="store_true", help="İzlenen bütün kaynaklar ve 3000 değişik")
    args = p.parse_args()
    sys.setrecursionlimit(15000)
    kurallar = oku(BELGE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir="build") as td:
        der = Derleyici(td)
        der.dogrula()
        kaynaklar = uret(kurallar, der)
        tani = Tanima(kurallar)
        for kaynak, dallar in kaynaklar.items():
            if not tani.tani(kaynak):
                raise ValueError(("Kendi tanığını tanımadı", dallar, kaynak, tani.hata))
        oncelik(der, tani)
        sinirlar(der, tani)
        degistir(der, tani, kaynaklar, args.uzun)
        korpus(der, tani, args.uzun)
        # Bir dalın silinmesi hem üreteci hem tanıyıcıyı aynı anda
        # daraltır. Önceki tanıklar bu ortak kaybı görünür kılar.
        tablo = "".join(f"{dal}\t{kaynak}\tkabul\n"
                        for kaynak, dallar in kaynaklar.items() for dal in dallar)
        if args.tablo:
            sys.stdout.write(tablo)
        elif TABLO.read_text(encoding="utf-8") != tablo:
            raise ValueError("Dal tanıkları değişti. --tablo ile farkları inceleyin.")
        print("GRAMER150 geçti", file=sys.stderr)


if __name__ == "__main__":
    main()
