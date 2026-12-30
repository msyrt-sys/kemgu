"""Tarayıcıya giden program, çıktı, bağlantı ve çapaları üreticiden bağımsız oku."""
from html.parser import HTMLParser
from pathlib import Path

import sayfa260


class Sayfa(HTMLParser):
    def __init__(self, metin):
        super().__init__()
        self.kimlikler = set()
        self.baglar = []
        self.ornekler = []
        self.blok = None
        self.ornek = False
        self.feed(metin)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.kimlikler:
                raise ValueError(f"Çift çapa {a['id']}")
            self.kimlikler.add(a["id"])
        for ad in ("href", "src"):
            if ad in a:
                self.baglar.append(a[ad])
        if tag == "section":
            self.ornek = True
        if tag == "pre" and self.ornek:
            self.blok = ""

    def handle_data(self, data):
        if self.blok is not None:
            self.blok += data

    def handle_endtag(self, tag):
        if tag == "pre" and self.ornek:
            self.ornekler.append(self.blok)
            self.blok = None
        if tag == "section":
            self.ornek = False


def dogrula(ms, sayfalar):
    dizin = sayfa260.DIZIN
    baglar = sayfalar[dizin / "index.html"].baglar
    for m in ms:
        yol = sayfa260.yol(m)
        s = sayfalar[dizin / yol]
        if s.ornekler != [v for o in m.ornekler for v in (o.kod, o.cikti)]:
            raise ValueError(f"{yol} program veya çıktı farklı")
        for _, ad, _ in m.bildirim:
            if baglar.count(yol + "#" + ad) != 1:
                raise ValueError(f"{yol} dizinde eksik veya çift {ad}")
    for p, s in sayfalar.items():
        for bag in s.baglar:
            ad, _, capa = bag.partition("#")
            hedef = p.parent / ad if ad else p
            if not hedef.is_file() or (capa and capa not in sayfalar[hedef].kimlikler):
                raise ValueError(f"{p} kırık bağ {bag}")
    return sum(len(s.baglar) for s in sayfalar.values())


def dene(ms):
    sayfa260.denetle(ms)
    sayfalar = {p: Sayfa(p.read_text(encoding="utf-8")) for p in sayfa260.DIZIN.glob("*.html")}
    print(f"{dogrula(ms, sayfalar)} bağ ve tüm örnek blokları doğrulandı")
    return sayfalar
