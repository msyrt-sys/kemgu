"""Hangi girdinin değiştiğini bilerek temiz ve artımlı yapımları karşılaştır."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from ortak import BUILD, artimli
from uret import TOHUM


@dataclass
class Durum:
    govde: int = 31
    sabit: int = 5
    uzun: bool = False
    ek: int = 0
    ad: str = "alt"
    ters: bool = False

    def yaz(self, d):
        param, arg, katki = ("n: tam32", "7", " + n") if self.uzun else ("", "", "")
        alt, ust = ("sol", "sag") if self.ters else ("sag", "sol")
        kaynak = {
            self.ad: f"""genel sabit EK: tam32 = {self.sabit};
genel işlev oku({param}) -> tam32 {{ ver {self.govde}{katki}; }}""",
            alt: f"""kullan {self.ad};
genel işlev al() -> tam32 {{ ver {self.ad}::oku({arg}) + {self.ad}::EK; }}""",
            ust: f"""kullan {alt};
genel işlev al() -> tam32 {{ ver {alt}::al() * {3 if self.ters else 2}; }}""",
            "ana": f"""kullan {ust};
{"kullan ek;" if self.ek else ""}
işlev main() -> tam32 {{
    değişken x = {ust}::al(){" + ek::pay()" if self.ek else ""};
    yazdir_tam(x);
    ver x % 97;
}}""",
        }
        if self.ek:
            kaynak["ek"] = f"genel işlev pay() -> tam32 {{ ver {self.ek}; }}"
        for f in d.glob("*.kem"):
            if f.stem not in kaynak:
                f.unlink()
        for ad, kod in kaynak.items():
            yol = d / (ad + ".kem")
            if not yol.exists() or yol.read_text(encoding="utf-8") != kod:
                yol.write_text(kod, encoding="utf-8")
        x = (self.govde + self.sabit + 7 * self.uzun) * (3 if self.ters else 2) + self.ek
        return (x % 97, f"{x}\n".encode()), kaynak.keys() - {"ana"} | {"__giris__"}

    def degistir(self, islem, rng):
        if islem == "gövde":
            self.govde += rng.randrange(1, 90)
        elif islem == "sabit":
            self.sabit += rng.randrange(1, 90)
        elif islem == "imza":
            self.uzun = not self.uzun
        elif islem == "yön":
            self.ters = not self.ters
        elif islem == "ad":
            self.ad = "dip" if self.ad == "alt" else "alt"
        elif islem == "dosya":
            self.ek = 0 if self.ek else rng.randrange(1, 80)
            return "ekle" if self.ek else "sil"
        elif islem != "aynı":
            raise ValueError(islem)
        return islem


def temiz(d, bek, adlar):
    with TemporaryDirectory(dir=d) as td:
        der, atla = artimli(d, bek, ob=Path(td), cikti="temiz")
        if der != adlar or atla:
            raise ValueError(f"Temiz birimler: {der} {atla}")
        return {ad: (Path(td) / "birim" / (ad + ".o")).read_bytes() for ad in der}


def olc(tur):
    tablo = defaultdict(Counter)
    rng = Random(TOHUM)
    durum = Durum()
    with TemporaryDirectory(dir=BUILD, prefix="deg96.") as td:
        d = Path(td)
        bek, adlar = durum.yaz(d)
        temiz(d, bek, adlar)
        if artimli(d, bek) != (adlar, set()):
            raise ValueError("İlk yapım eksik")
        for _ in range(tur):
            sira = ["gövde", "imza", "sabit", "dosya", "dosya", "ad", "yön", "aynı"]
            rng.shuffle(sira)
            for adim in sira:
                islem = durum.degistir(adim, rng)
                bek, adlar = durum.yaz(d)
                once = {p.stem: p.read_bytes() for p in (d / "ob/birim").glob("*.o")}
                yeni = temiz(d, bek, adlar)
                der, atla = artimli(d, bek)
                if der | atla != adlar:
                    raise ValueError(f"{islem}: birim kümesi farklı")
                # Aynı nesneyi yeniden üretmek maliyet ölçüsüdür, ret gerekçesi olmaz.
                tablo[islem].update(adim=1, derlenen=len(der), isabet=len(atla),
                                    ayni=sum(once.get(ad) == yeni[ad] for ad in der))
    print("işlem\tadım\tderlenen\tisabet\taynı nesne tekrar")
    for islem, say in sorted(tablo.items()):
        print(islem, say["adim"], say["derlenen"], say["isabet"], say["ayni"], sep="\t")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--genis", action="store_true")
    olc(12 if ap.parse_args().genis else 1)
