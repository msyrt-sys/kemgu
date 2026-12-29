"""Belgedeki EBNF'yi oku ve her dal için dosya kökünden bir tanık türet."""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import re

BELGE = Path("belgeler/dil/gramer.md")


@dataclass(eq=False)
class Dugum:
    tur: str
    ad: str = ""
    alt: tuple = ()


def oku(metin):
    govde = "\n".join(re.findall(r"^```ebnf\n(.*?)^```$", metin, re.M | re.S))
    simgeler = deque(re.findall(r'"[^"]+"|\?[^?]+\?|\w+|\S', govde))
    kapanis = {"(": ")", "[": "]", "{": "}"}

    def al(beklenen=None):
        if not simgeler or (beklenen and simgeler[0] != beklenen):
            raise ValueError(f"EBNF: {beklenen} bekleniyor, kalan {list(simgeler)[:5]}")
        return simgeler.popleft()

    def grup(son):
        secenekler = []
        while True:
            dizi = []
            while simgeler and simgeler[0] not in (son, "|"):
                s = al()
                if s in kapanis:
                    ic = grup(kapanis[s])
                    dizi.append(ic if s == "(" else Dugum(s, alt=(ic,)))
                elif s.startswith(('"', '?')):
                    dizi.append(Dugum(s[0], s[1:-1].strip()))
                elif s.isidentifier():
                    dizi.append(Dugum("ad", s))
                else:
                    raise ValueError(f"EBNF: beklenmeyen {s}")
            if not dizi:
                raise ValueError("Boş seçenek")
            secenekler.append(dizi[0] if len(dizi) == 1 else Dugum("sıra", alt=tuple(dizi)))
            if al() == son:
                break
        return secenekler[0] if len(secenekler) == 1 else Dugum("|", alt=tuple(secenekler))

    kurallar = {}
    while simgeler:
        ad = al()
        if not ad.isidentifier() or ad in kurallar:
            raise ValueError(f"EBNF: geçersiz ya da yinelenen {ad}")
        al("=")
        kurallar[ad] = grup(";")
    return kurallar


def dallar(d):
    if d.tur == "|":
        return [(c,) for c in d.alt]
    if d.tur in ("[", "{"):
        return [(), d.alt]
    return [d.alt]


# Yalnız ?...?'daki tarayıcı ve bağlam örnekleri. Sayıların içi de EBNF'den gelir.
ORNEK = {"ad": "x", "karakter": "'a'", "normal": '"x"', "ham": 'r##"x"##',
         "koşul": "x", "desen": "1", "rakam": "1", "hextane": "a", "sekiz": "2"}


def taniklar(kurallar):
    """Her düğüm için en kısa sonlu açılımı ve kökten bir erişim yolunu bul.

    Yoldaki tek seçimi zorla. Kardeşleri en kısa açılımla bitirerek
    yinelemeli kuralları bile derinlik kesmesi olmadan kapsa.
    """
    kok = kurallar["dosya"]
    ust = {kok: None}
    sira = deque([kok])
    sahip = {d: ad for ad, d in kurallar.items()}
    kisa = {}
    while sira:
        d = sira.popleft()
        if d.tur == '"':
            kisa[d] = d.ad
        elif d.tur == "?":
            kisa[d] = ORNEK[sahip[d]]
        cocuklar = (kurallar[d.ad],) if d.tur == "ad" else d.alt
        for c in cocuklar:
            if c not in ust:
                sahip.setdefault(c, sahip[d])
                ust[c] = d
                sira.append(c)
    if set(kurallar.values()) - ust.keys():
        raise ValueError("Erişilemeyen üretim")

    def birlestir(d, dal, hedef=None, parca=None):
        ayir = "" if sahip[d] in ("tam", "kesir", "üs", "onluk", "hex", "sekiz", "iki") else " "
        return ayir.join(x for c in dal if (x := parca if c is hedef else kisa[c]))

    degisti = True
    while degisti:
        degisti = False
        for d in reversed(ust):
            if d.tur in ('"', "?"):
                continue
            yollar = [(kurallar[d.ad],)] if d.tur == "ad" else dallar(d)
            for dal in yollar:
                if all(c in kisa for c in dal):
                    x = birlestir(d, dal)
                    if d not in kisa or len(x) < len(kisa[d]):
                        kisa[d] = x
                        degisti = True
    if len(kisa) != len(ust):
        raise ValueError("Sonlu türetimi olmayan kural")

    def gez(ad, d, yer):
        if not yer or d.tur in ("|", "[", "{"):
            for i, dal in enumerate(dallar(d), 1):
                x = birlestir(d, dal) if d.alt else kisa[d]
                c = d
                while (p := ust[c]) is not None:
                    if p.tur == "sıra":
                        x = birlestir(p, p.alt, c, x)
                    c = p
                yield f"{ad}{yer}:{i}", x
        for j, alt in enumerate(d.alt, 1):
            yield from gez(ad, alt, f"{yer}.{j}")

    for ad, d in kurallar.items():
        yield from gez(ad, d, "")
