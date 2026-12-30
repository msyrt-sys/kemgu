"""Kitaplık bildirimlerini ve modül sonundaki /// belge yorumlarını oku."""
from collections import Counter
from pathlib import Path
import re

from dataclasses import dataclass

from stdlib import imzalar, oku, temizle

AYRAC = "/// @başvuru\n"


def kaynaklar():
    for yol in sorted(Path("stdlib").rglob("*.kem")):
        govde, ayrac, ek = oku(yol).partition(AYRAC)
        bildirim = list(imzalar(temizle(govde)))
        if not bildirim and not ayrac:
            continue
        if ayrac and (not ek or any(not s.startswith("/// ") for s in ek.splitlines())):
            raise ValueError(f"{yol} belge yorumu bekleniyor")
        yield yol, govde, bildirim, [s[4:] for s in ek.splitlines()]


@dataclass(frozen=True)
class Ornek:
    baslik: str
    kod: str
    cikti: str
    panik: bool

    def kullanim(self, tur, ad):
        desen = rf"\b{re.escape(ad)}\b" + (r"\s*\(" if tur == "işlev" else "")
        return bool(re.search(desen, temizle(self.kod)))


@dataclass
class Modul:
    yol: Path
    bildirim: list
    bilgi: dict
    ornekler: list

    @property
    def ad(self):
        return "::".join(self.yol.with_suffix("").parts)

    @property
    def kripto(self):
        return "kripto" in self.yol.parts


def yorumlar(yol, ek):
    bilgi, ornekler = {}, []
    i = 0
    while i < len(ek) and ek[i].startswith("@ad "):
        m = re.fullmatch(r"@ad (\w+) (\S.*\.) \| (\S.*\.)", ek[i])
        if not m or m[1] in bilgi:
            raise ValueError(f"{yol} bozuk veya çift açıklama {ek[i]}")
        bilgi[m[1]] = m[2], m[3]
        i += 1
    while i < len(ek):
        m = re.fullmatch(r"@örnek (\S.*)", ek[i])
        if not m:
            raise ValueError(f"{yol} örnek başlığı bekleniyor {ek[i]}")
        son = ek.index("@son", i + 1)
        blok = ek[i + 1:son]
        isaret = [s for s in blok if s.startswith("@")]
        if isaret not in (["@çıktı"], ["@çıktı panik"]):
            raise ValueError(f"{yol} çıktı işareti {isaret}")
        j = blok.index(isaret[0])
        if not j or j == len(blok) - 1:
            raise ValueError(f"{yol} boş program veya çıktı")
        modul = "::".join(yol.with_suffix("").parts)
        kod = "\n".join([f"kullan {modul}::*;", *blok[:j], ""])
        ornekler.append(Ornek(m[1], kod, "\n".join(blok[j + 1:]) + "\n", isaret[0].endswith("panik")))
        i = son + 1
    return bilgi, ornekler


def denetle(modul):
    adlar = [ad for _, ad, _ in modul.bildirim]
    if not adlar or len(set(adlar)) != len(adlar) or set(adlar) != set(modul.bilgi):
        raise ValueError(f"{modul.ad} adlar uyuşmuyor {set(adlar) ^ set(modul.bilgi)}")
    if modul.kripto:
        return
    for tur, ad, _ in modul.bildirim:
        if not any(o.kullanim(tur, ad) for o in modul.ornekler):
            raise ValueError(f"{modul.ad} örneksiz {ad}")


def moduller():
    sozlesme = {}
    for satir in oku("tools/belge/sozlesme.tsv").splitlines():
        ad, anlam, kosul, _ = satir.split("\t")
        if ad in sozlesme:
            raise ValueError(f"Çift sözleşme {ad}")
        sozlesme[ad] = anlam, kosul
    sonuc = []
    for yol, _, bildirim, ek in kaynaklar():
        m = Modul(yol, bildirim, *yorumlar(yol, ek))
        for _, ad, _ in bildirim:
            mevcut = sozlesme.pop(f"{yol.stem}.{ad}")
            if m.kripto:
                m.bilgi[ad] = mevcut
        denetle(m)
        sonuc.append(m)
    if sozlesme or not sonuc:
        raise ValueError(f"Kaynaksız sözleşme {list(sozlesme)}")
    return sonuc


def say():
    toplam = Counter()
    for yol, kod, bildirim, ek in kaynaklar():
        bitisik = set(re.findall(r"^//[^\n]*\w[^\n]*\ngenel\s+\w+\s+(?:tekkez\s+)?(\w+)", kod, re.M))
        bilgi, ornekler = yorumlar(yol, ek)
        for tur, ad, _ in bildirim:
            toplam[tur] += 1
            toplam["kripto" if "kripto" in yol.parts else "diğer"] += 1
            toplam["bitişik"] += ad in bitisik
            toplam["belge"] += ad in bilgi
            toplam["örnekli ad"] += any(o.kullanim(tur, ad) for o in ornekler)
        toplam["modül"] += 1
        toplam["program"] += len(ornekler)
    print(dict(toplam))


if __name__ == "__main__":
    say()
