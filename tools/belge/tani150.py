"""EBNF düğümlerinden sıralı seçimli, geri izlemeli bir tanıyıcı kur."""
import json
from pathlib import Path
import re

SOZ = json.loads(Path("tools/editor/kemgu_sozcukler.json").read_text(encoding="utf-8"))
HARF = "A-Za-z_ÇĞİÖŞÜçğıöşü"
ISARET = "|".join(map(re.escape, sorted(SOZ["simgeler"], key=len, reverse=True)))
SIMGE = re.compile(
    r'(?P<ara>[ \r\n\t]+|//[^\r\n]*)|(?P<yorum>/\*)|(?P<ham>r(?P<im>\#*)")'
    r'|(?P<normal>"(?:[^"\\\n\r]|\\[^\n\r])*")|(?P<karakter>\'[^\']\')'
    rf'|(?P<ad>[{HARF}][{HARF}0-9]*)|(?P<işaret>{ISARET})')
YORUM = re.compile(r"/\*|\*/")


def sayi_deseni(kurallar, ad):
    """Sayı üretimleri karakterler üstünde çalışır, dosya üretimleri simgeler üstünde."""
    def cevir(d):
        if d.tur == "ad":
            return cevir(kurallar[d.ad])
        if d.tur == '"':
            return re.escape(d.ad) + (r"(?!\.)" if d.ad == "." else "")
        if d.tur == "?":
            return {"ASCII 0…9": "[0-9]", "ASCII 0…7": "[0-7]",
                    "ASCII a…f veya A…F": "[a-fA-F]"}[d.ad]
        govde = ("|" if d.tur == "|" else "").join(map(cevir, d.alt))
        return "(?:" + govde + ")" + {"[": "?", "{": "*"}.get(d.tur, "")
    d = kurallar[ad]
    return [re.compile(cevir(c)) for c in (d.alt if d.tur == "|" else [d])]


class Tanima:
    def __init__(self, kurallar):
        self.sayilar = {ad: sayi_deseni(kurallar, ad) for ad in ("tam", "kesir")}
        self.kural = {ad: self.derle(d, ad) for ad, d in kurallar.items()}
        for ad in self.sayilar:
            self.kural[ad] = lambda i, izin, tur=ad: i+1 if self.dizi[i][0] == tur else -1
        self.iz = None

    def tara(self, metin):
        i = int(metin.startswith("\ufeff"))
        if "\0" in metin:
            raise ValueError("Kaynakta NUL")
        while i < len(metin):
            if "0" <= metin[i] <= "9":
                # Her dalın en uzun eşleşmesini karşılaştır. Eksik önek
                # veya üs ayrı bir ad olarak kurtarılamaz (DT-SOZ-002).
                son, tur = max(((m.end(), ad) for ad, dallar in self.sayilar.items()
                                for desen in dallar if (m := desen.match(metin, i))), default=(i, ""))
                parca = metin[i:son]
                if (son == i or (parca == "0" and metin[son:son+1].lower() in {"x", "o", "b"})
                        or (metin[son:son+1].lower() == "e" and "e" not in parca.lower())):
                    raise ValueError(f"Sayı: {metin[i:i+15]}")
                yield tur, parca
                i = son
                continue
            m = SIMGE.match(metin, i)
            if not m:
                raise ValueError(f"Simge: {metin[i:i+25]!r}")
            tur, s, i = m.lastgroup, m[0], m.end()
            if tur == "ara":
                continue
            if tur == "yorum":
                derinlik = 1
                while derinlik:
                    ayir = YORUM.search(metin, i)
                    if not ayir:
                        raise ValueError("Kapanmayan yorum")
                    derinlik += 1 if ayir[0] == "/*" else -1
                    i = ayir.end()
                continue
            if tur == "ham":
                son = '"' + m["im"]
                j = metin.find(son, i)
                if j < 0:
                    raise ValueError("Kapanmayan ham metin")
                i = j + len(son)
                s = metin[m.start():i]
            if tur == "ad" and s in SOZ["anahtar"]:
                tur = "anahtar"
            yield tur, s

    def tani(self, kaynak, iz=None):
        self.iz = iz
        self.dizi_ici = {}
        self.en_ileri = 0
        try:
            self.dizi = []
            for t in self.tara(kaynak):
                self.dizi.append(t)
                # İki sanal konum. Kaydırma ikisini birden, tip kapanışı birini tüketir.
                if t[1] == ">>":
                    self.dizi.append(("ikinci", ">"))
        except ValueError as hata:
            self.hata = str(hata)
            return False
        son = len(self.dizi)
        self.dizi.extend([("son", "")] * 2)
        bitti = self.kural["dosya"](0, True)
        self.hata = " ".join(s for _, s in self.dizi[max(0, self.en_ileri-5):self.en_ileri+6])
        return bitti == son

    def basvuru(self, ad, i, izin):
        if ad == "kurulum" and not izin:
            return -1
        if ad == "ifade" and self.dizi[i-1][1] in ("(", "[", ","):
            izin = True
        if ad == "desen" and self.dizi[i][1] == "_":
            return i + 1
        j = self.kural[ad](i, izin)
        if j < 0:
            return -1
        if ad == "tip":
            if self.dizi[j-1][0] == "ad" and self.dizi[j][1] in ("<", "::"):
                return -1
            # İç içe Dizi tiplerini ikinci kez çözmeden ilk argümanın sonunu al.
            if self.dizi[i-1][1] == "<" and self.dizi[i-2][1] == "Dizi":
                self.dizi_ici[i] = j
            if self.dizi[i][1] == "Dizi" and self.dizi[i+1][1] == "<":
                bitis = self.dizi_ici.get(i+2, -1)
                if bitis < 0 or bitis + int(self.dizi[bitis][1] == ",") != j-1:
                    return -1
        if ad == "sayaç" and self.dizi[i][0] == "tam":
            s = self.dizi[i][1].replace("_", "")
            if int(s, 0 if s[:2].lower() in ("0x", "0o", "0b") else 10) & (1 << 63):
                return -1
        if ad == "asm":
            for k in range(j-2, i, -1):
                if self.dizi[k][1] == "şablon" and self.dizi[k+1][1] == ":":
                    if re.fullmatch(r'(?:r(#*)""\1|"")', self.dizi[k+2][1]):
                        return -1
                    break
        if self.iz is not None:
            self.iz.append((ad, i, j))
        return j

    def derle(self, d, ad):
        if d.tur == "ad":
            return lambda i, izin: self.basvuru(d.ad, i, izin)
        if d.tur == '"':
            def terminal(i, izin):
                self.en_ileri = max(i, self.en_ileri)
                s = self.dizi[i][1]
                if d.ad == "opak" and self.dizi[i+1][0] != "ad":
                    return -1
                if s == ">>" and d.ad == ">" and ad != "sıra":
                    return i + 1
                return i + 1 + int(s == ">>") if s == d.ad else -1
            return terminal
        if d.tur == "?":
            if ad == "koşul":
                return lambda i, izin: self.kural["ifade"](i, False)
            if ad == "desen":
                return lambda i, izin: self.kural["ifade"](i, izin) if self.kural["literal"](i, izin) >= 0 else -1
            return lambda i, izin: i+1 if self.dizi[i][0] == ad else -1
        alt = [self.derle(c, ad) for c in d.alt]

        def dene(i, izin):
            if d.tur == "sıra":
                for f in alt:
                    i = f(i, izin)
                    if i < 0:
                        break
                return i
            if d.tur == "|":
                for f in alt:
                    j = f(i, izin)
                    if j >= 0:
                        return j
                return -1
            while True:
                j = alt[0](i, izin)
                if j < 0:
                    return i
                if d.tur == "[":
                    return j
                if j == i:
                    raise ValueError(f"Boş yineleme: {ad}")
                i = j
        return dene
