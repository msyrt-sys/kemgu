"""Çevrimdışı başvuru. --yaz verilmedikçe izlenen dosyalar değişmez."""
import argparse
from collections import defaultdict
from html import escape
from pathlib import Path
import re

from basvuru260 import moduller
from stdlib import oku

DIZIN = Path("belgeler/kitaplik")
ENVANTER = Path("docs/drivers/codex260_adlar.tsv")


def yol(m):
    return "-".join(m.yol.with_suffix("").parts[1:]) + ".html"


def bag(hedef, ad):
    return f'<a href="{escape(hedef)}">{escape(ad)}</a>'


def sayfa(baslik, icerik):
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(baslik)} · KEMGU</title>
<link rel="stylesheet" href="okuma.css">
</head>
<body>
<header><nav><strong>KEMGU</strong>
<a href="index.html">Kitaplık</a>
<a href="index.html#moduller">Modüller</a>
<a href="index.html#adlar">Genel adlar</a></nav></header>
<main id="ust">
<h1>{escape(baslik)}</h1>
{chr(10).join(icerik)}
</main>
<footer><a href="#ust">Başa dön</a><a href="../kilavuz/README.md">Kılavuz</a>
<a href="../stdlib/README.md">Süre ve sözleşmeler</a>
<a href="../../tools/belge/sayfa260.py">Sayfa üreticisi</a></footer>
</body></html>
"""


def liste(baslik, kimlik, ogeler):
    yield f'<h2 id="{kimlik}">{baslik}</h2><ul>'
    for oge in ogeler:
        yield f"<li>{oge}</li>"
    yield "</ul>"


def dizin(ms, adlar):
    n = sum(len(m.bildirim) for m in ms)
    k = sum(len(m.bildirim) for m in ms if m.kripto)
    o = sum(len(m.ornekler) for m in ms)
    yield f"<p>{len(ms)} modül · {n} genel ad · {o} çalışan program</p>"
    yield (f"<p>İmza ve kullanım koşulları için adı seç. Örnek bağlantısı tam programa ve beklenen "
           f"çıktıya götürür. Birlikte kullanılan işlevler aynı programı paylaşır. "
           f"{n-k} ad örnekli. Kripto modüllerindeki {k} ad için yalnız başvuru var.</p>")
    yield """<form hidden role="search">
<label for="ara">Modül, işlev veya tip ara</label>
<input id="ara" type="search" placeholder="Örneğin dizi ilk">
<output for="ara"></output></form>
<script src="ara.js" defer></script>"""
    yield from liste("Modüller", "moduller", (
        f'{bag(yol(m), m.ad[8:])} <small>{len(m.bildirim)} ad</small>' for m in ms))
    yield from liste("Genel adlar", "adlar", (
        f'{bag(yol(m)+"#"+ad, ad)} <small>{m.ad[8:]}</small>'
        for ad in sorted(adlar, key=str.casefold) for m in adlar[ad]))
    yield '<h2>Yeniden üretme</h2>'
    yield ('<p>Depo kökünde <code>python3 -B tools/belge/sayfa260.py --yaz</code> çalıştır. '
           'Örnekleri <code>make -f Makefile -f tests/drivers/mk/260-basvuru.mk '
           'calistir_basvuru260</code> ile doğrula.</p>')


def bolum(m, adlar):
    yield f'<p>{bag("../../"+m.yol.as_posix(), "Kaynak")} · {len(m.bildirim)} genel ad</p>'
    if m.kripto:
        yield ('<p>Yalnız başvuru. İmzalar kaynaktan, açıklamalar '
               '<a href="../../tools/belge/sozlesme.tsv">sözleşme tablosundan</a> gelir.</p>')
    else:
        yield '<p>Her programı ayrı bir dosyaya kopyala. İmzada parametreleri adları ve tipleriyle görebilirsin.</p>'
    yield from liste("Bu modülde", "icerik", (bag("#"+ad, ad) for _, ad, _ in m.bildirim))
    for tur, ad, imza in m.bildirim:
        anlam, kosul = m.bilgi[ad]
        yield f'<article id="{ad}"><h3>{bag("#"+ad, ad)}</h3>'
        yield f'<p>{escape(anlam)}</p><pre>{escape(imza)}</pre>'
        yield f'<p class="kosul"><b>Koşul ve hata</b> · {escape(kosul)}</p>'
        baglar = [bag(f"#ornek-{i}", f"Örnek {i} · {o.baslik}")
                  for i, o in enumerate(m.ornekler, 1) if o.kullanim(tur, ad)]
        baglar.extend(bag("#"+tip, tip) for t, tip, _ in m.bildirim
                      if t != "işlev" and ad != tip and re.search(rf"\b{tip}\b", imza))
        baglar.extend(bag(yol(d)+"#"+ad, d.ad[8:]+"::"+ad) for d in adlar[ad] if d != m)
        yield '<div class="baglar">' + " ".join(baglar + [bag("#icerik", "İçindekiler")]) + "</div></article>"
    for i, o in enumerate(m.ornekler, 1):
        yield f'<section id="ornek-{i}"><h2>Örnek {i} · {escape(o.baslik)}</h2>'
        if m.ad == "stdlib::ag":
            yield ("<p>İlk argüman yerel TCP sunucusunun portudur. Sunucu X baytını alınca Y yollar "
                   "ve bağlantının kapanmasını bekler. Kapı bu sunucuyu 127.0.0.1 üzerinde başlatır.</p>")
        if m.ad == "stdlib::dosya":
            yield "<p>Boş bir geçici dizinde çalıştır. Program dosyaları oluşturabilir, değiştirebilir veya silebilir.</p>"
        yield '<div class="baglar">' + " ".join(bag("#"+ad, ad) for t, ad, _ in m.bildirim
                                                if o.kullanim(t, ad)) + "</div>"
        yield f'<pre class="program"><code>{escape(o.kod)}</code></pre>'
        baslik = "Standart hata · beklenen panik" if o.panik else "Standart çıktı"
        yield f"<h3>{baslik}</h3><pre>{escape(o.cikti)}</pre></section>"


def uret(ms):
    adlar = defaultdict(list)
    for m in ms:
        for _, ad, _ in m.bildirim:
            adlar[ad].append(m)
    sayfalar = {DIZIN / "index.html": sayfa("Kitaplık başvurusu", dizin(ms, adlar))}
    kayit = ["modül\tad\ttür\tkaynak\tbelge kaynağı\tbaşvuru\törnekler"]
    for m in ms:
        p = DIZIN / yol(m)
        if p in sayfalar:
            raise ValueError(f"Yinelenen çıktı {p}")
        sayfalar[p] = sayfa(m.ad, bolum(m, adlar))
        kaynak = "sözleşme" if m.kripto else "belge yorumu"
        for tur, ad, _ in m.bildirim:
            ornekler = " ".join(f"{p}#ornek-{i}" for i, o in enumerate(m.ornekler, 1)
                                if o.kullanim(tur, ad)) or "yalnız başvuru"
            kayit.append(f"{m.ad}\t{ad}\t{tur}\t{m.yol}\t{kaynak}\t{p}#{ad}\t{ornekler}")
    sayfalar[ENVANTER] = "\n".join(kayit) + "\n"
    return sayfalar


def denetle(ms, yaz=False):
    sayfalar = uret(ms)
    if yaz:
        DIZIN.mkdir(exist_ok=True)
        for p, metin in sayfalar.items():
            p.write_text(metin, encoding="utf-8", newline="")
    fazlalik = set(DIZIN.glob("*.html")) - sayfalar.keys()
    fark = [str(p) for p, s in sayfalar.items() if not p.is_file() or oku(p) != s]
    if fazlalik or fark:
        raise ValueError(f"Bayat başvuru {fark}, fazladan {sorted(fazlalik)}")
    print(f"{len(ms)} bölüm, dizin ve envanter güncel")


if __name__ == "__main__":
    sec = argparse.ArgumentParser(description=__doc__)
    sec.add_argument("--yaz", action="store_true")
    denetle(moduller(), sec.parse_args().yaz)
