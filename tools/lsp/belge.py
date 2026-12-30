"""Açık belgenin UTF-16 konumları ve satırlar arası artımlı sözcük dizini."""
from bisect import bisect_left
from functools import lru_cache
import re

HARF = "a-zA-Z_çÇğĞıİöÖşŞüÜ"
AD = re.compile(f"[{HARF}][{HARF}0-9]*")
PARCA = re.compile(r"""//|/\*|r\#*"|"(?:[^"\\]|\\.)*"?|'(?:\\''|[^']*'?)|"""
                   + AD.pattern + r"|[0-9]\w*|::|->|=>|\S")
YORUM = re.compile(r"/\*|\*/")
TURLER = {"işlev": 3, "yapı": 22, "çeşit": 13, "sabit": 21, "değişken": 6,
          "özellik": 8, "modül": 9, "kullan": 9}
BAS = (0, 0, "")


def birim(s):
    return len(s) if s.isascii() else len(s.encode("utf-16-le")) // 2


def sutun(s, k):
    if s.isascii():
        return min(len(s), max(0, k))
    for i, c in enumerate(s):
        if k <= 0:
            return i
        k -= 1 + (ord(c) > 65535)
    return len(s)


def tara(s, durum):
    # Ham metnin son imi veya iç içe yorum sayısı bir sonraki satıra taşınır.
    kip, kat, bekle = durum
    soz, ust = [], []
    i = 0
    while i < len(s):
        if isinstance(kip, str):
            j = s.find(kip, i)
            if j < 0:
                break
            i, kip = j + len(kip), 0
        elif kip:
            m = YORUM.search(s, i)
            if not m:
                break
            kip += 1 if m[0] == "/*" else -1
            i = m.end()
        else:
            m = PARCA.search(s, i)
            if not m or m[0] == "//":
                break
            a, i = m[0], m.end()
            if a == "/*":
                kip = 1
                continue
            if a.startswith("r") and a.endswith('"'):
                kip = '"' + a[1:-1]
                a = '""'
            if bekle and AD.fullmatch(a):
                ust.append((a, m.start(), bekle))
            bekle = a if kat == 0 and a in TURLER else ""
            if a == "{":
                kat += 1
            elif a == "}":
                kat = max(0, kat - 1)
            soz.append((a, m.start()))
    # Tamamlanmış, kapsam açmayan ve ad bağlamayan bir ifade satırından
    # ad aramasına yalnız son ayraç katılabilir.
    sade = (kat > 0 and soz and soz[-1][0] == ";" and
            not any(a in ("{", "}", "değişken", "sabit", "için") for a, _ in soz))
    return tuple(soz), tuple(ust), (kip, kat, bekle), bool(sade)


# Uzun satırları veya çok uzun ham metin ayraçlarını önbellekte tutma.
kisa_tara = lru_cache(1024)(tara)


def bol(s):
    return s.replace("\r\n", "\n").replace("\r", "\n").split("\n")


class Belge:
    def __init__(self, metin):
        self.satir = bol(metin)
        self.dizin = []
        self.baslar = []
        self.adlar = None
        durum = BAS
        for i, s in enumerate(self.satir):
            islem = kisa_tara if len(s) <= 512 and not durum[0] else tara
            kayit = islem(s, durum)
            self.dizin.append(kayit)
            if kayit[1]:
                self.baslar.append(i)
            durum = kayit[2]

    def yenile(self, ilk, eski, yeni):
        durum = self.dizin[ilk-1][2] if ilk else BAS
        self.dizin[ilk:ilk+eski] = [None] * yeni
        i = ilk
        baslar = []
        while i < len(self.satir):
            s = self.satir[i]
            once = self.dizin[i]
            islem = kisa_tara if len(s) <= 512 and not durum[0] else tara
            kayit = islem(s, durum)
            self.dizin[i] = kayit
            if kayit[1]:
                baslar.append(i)
            durum = kayit[2]
            i += 1
            if i >= ilk + yeni and once and once[2] == durum:
                break
        # Değişen dilimden sonraki satırların belirteçleri göreli konumlu.
        fark = yeni - eski
        a = bisect_left(self.baslar, ilk)
        b = bisect_left(self.baslar, i - fark)
        if fark or b != a or baslar:
            self.adlar = None
        if fark:
            self.baslar[a:] = baslar + [n + fark for n in self.baslar[b:]]
        else:
            self.baslar[a:b] = baslar
        return i - ilk

    def yer(self, nokta):
        n = max(0, nokta["line"])
        if n >= len(self.satir):
            return len(self.satir)-1, len(self.satir[-1])
        return n, sutun(self.satir[n], nokta["character"])

    def degistir(self, fark):
        if "range" not in fark:
            self.__init__(fark["text"])
            return len(self.satir)
        r = fark["range"]
        i, a = self.yer(r["start"])
        j, b = max((i, a), self.yer(r["end"]))
        satirlar = bol(self.satir[i][:a] + fark["text"] + self.satir[j][b:])
        self.satir[i:j+1] = satirlar
        return self.yenile(i, j-i+1, len(satirlar))

    def ustler(self):
        for i in self.baslar:
            for ad, k, tur in self.dizin[i][1]:
                yield ad, (i, k), tur

    def aralik(self, yer, ad):
        i, k = yer
        a = birim(self.satir[i][:k])
        return dict(start=dict(line=i, character=a), end=dict(line=i, character=a + birim(ad)))
