"""KEMGU gramerinin kullandığı TextMate alt kümesi. Konumlar karakter cinsinden."""
import re


def derle(desen):
    # Python 3.11 iyelik niceleyicisini kabul eder. Ortak alt kümeyi ayrıca sınırla.
    if re.search(r"(?<!\\)(?:[+*?]|\{\d+(?:,\d*)?\})\+|\(\?(?![:=!])|\\[GKRXpP]", desen):
        raise ValueError(f"Taşınabilir olmayan düzenli ifade: {desen}")
    try:
        ifade = re.compile(desen)
    except re.error as hata:
        raise ValueError(desen) from hata
    if ifade.match(""):
        raise ValueError(f"Boş eşleşme: {desen}")
    return ifade


class Belirtec:
    def __init__(self, gramer):
        self.depo = gramer["repository"]
        self.kurallar = {}
        self.ic = {}
        parcalar = []
        indis = 1
        for k in gramer["patterns"]:
            k = self.coz(k)
            desen = k.get("begin", k.get("match"))
            if desen is None:
                raise ValueError(k)
            n = derle(desen).groups
            if "begin" in k:
                derle(self.son(k, ("#",) * n))
                # Bu gramerde tek alt kural blok yorumun kendisidir.
                alt = [self.coz(a) for a in k.get("patterns", [])]
                if any(a is not k for a in alt):
                    raise ValueError(k)
                if alt:
                    self.ic[id(k)] = derle(k["begin"] + "|" + k["end"])
            self.kurallar[indis] = k
            parcalar.append("(" + desen + ")")
            indis += n + 1
        # Arama sırası önce en soldaki eşleşme, eşitlikte gramer sırasıdır.
        self.ara = re.compile("|".join(parcalar)).search

    def coz(self, kural):
        if "include" not in kural:
            return kural
        return self.depo[kural["include"].removeprefix("#")]

    @staticmethod
    def son(k, gruplar):
        # TextMate end, begin içinde yakalanan # dizisini kullanır.
        return re.sub(r"\\([1-9])", lambda m: re.escape(gruplar[int(m[1])-1]), k["end"])

    def kapat(self, k, m, metin):
        i = m.end()
        if id(k) not in self.ic:
            son = self.son(k, m.groups()[m.lastindex:])
            bitis = re.compile(son).search(metin, i)
            return bitis.end() if bitis else len(metin)
        derinlik = 1
        for ayirac in self.ic[id(k)].finditer(metin, i):
            derinlik += 1 if re.fullmatch(k["begin"], ayirac[0]) else -1
            if not derinlik:
                return ayirac.end()
        return len(metin)

    def tara(self, metin):
        i = 0
        while (m := self.ara(metin, i)) is not None:
            if not m[0]:
                raise ValueError("İlerlemeyen kural")
            i = m.end()
            k = self.kurallar[m.lastindex]
            if "captures" in k:
                for no, oz in k["captures"].items():
                    yield (*m.span(m.lastindex + int(no)), oz["name"])
            else:
                if "begin" in k:
                    i = self.kapat(k, m, metin)
                yield m.start(), i, k["name"]
