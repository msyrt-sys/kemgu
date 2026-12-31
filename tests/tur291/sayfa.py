"""Turun çevrimdışı kopyası. Depo kökünde python3 -B tests/tur291/sayfa.py --yaz."""
from html import escape
from pathlib import Path
import re
import sys

sys.path.insert(0, "tests/html264")
from duzen import Duzen

BELGE = Path("belgeler/tur")
HTML = BELGE / "tur.html"
BASLIK = "KEMGU dil turu"
DILLER = ["c", "python", "rust"]
DERSLER = [f"{i:02}" for i in range(1, 26)]
UST = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><title>{BASLIK}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{{max-width:44rem;margin:auto;padding:1rem;color:#172f35;background:#faf9f5;font:17px/1.45 system-ui}}
h1,h2,h3{{color:#0a534f;line-height:1.2}} h2{{margin-top:2rem}}
a{{color:#075997;text-underline-offset:.17em}} a:focus{{outline:3px solid #cc6611}}
p{{margin:.45rem 0}} pre{{overflow:auto;padding:.8rem;background:#14343a;color:white;border-radius:.4rem}}
section{{margin-top:2em;border-top:1px solid #afc9c0}} :target{{border-color:#b44817}}
</style></head><body>"""


def bag(m):
    ad, yol = m.groups()
    if yol in ("../Ilk_Proje.md", "tur.html"):
        return ad
    if yol.endswith(".md"):
        hedef = yol[:-3]
    else:
        n, kaynak = yol.split("/")[-2:]
        hedef = n + kaynak.removesuffix(".kem")
    return f'<a href="#{hedef}">{ad}</a>'


def sayfa(ad):
    metin = (BELGE / (ad + ".md")).read_text(encoding="utf-8")
    for i, parca in enumerate(metin.split("```")):
        if i % 2:
            dil, kod = parca.split("\n", 1)
            if dil not in ("kem", "shell"):
                raise ValueError(dil)
            yield f"<pre><code>{escape(kod, quote=False)}</code></pre>"
            continue
        for satir in parca.splitlines():
            if not satir:
                continue
            etiket = "p"
            if satir.startswith("# "):
                etiket = "h1" if ad == "README" else "h2"
                satir = satir[2:]
            elif satir.startswith("## "):
                etiket, satir = "h3", satir[3:]
            elif satir.startswith("- "):
                satir = "• " + satir[2:]
            s = escape(satir, quote=False)
            s = re.sub(r"\[([^]]+)\]\(([^)]+)\)", bag, s)
            s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
            s = s.replace("**Dene**", "<strong>Dene</strong>")
            yield f"<{etiket}>{s}</{etiket}>"


def parcalar():
    yield UST
    for ad in ["README", *DERSLER, *DILLER]:
        yield f'<section id="{ad}">'
        yield from sayfa(ad)
        yield "</section>"
    for n in DERSLER:
        for dosya, isim in [("basla", "Başlangıç"), ("cozum", "Çözüm")]:
            kod = Path("ornekler/tur", n, dosya + ".kem").read_text(encoding="utf-8")
            yield f'<section id="{n}{dosya}"><h2>{n} · {isim}</h2>'
            yield f"<pre><code>{escape(kod, quote=False)}</code></pre>"
            yield f'<p><a href="#{n}">Derse dön</a> · <a href="#README">Dizin</a></p></section>'
    yield "</body></html>\n"


def denetle(s):
    d = Duzen(s)
    hedef = dict(d.capa)
    if len(hedef) != len(d.capa) or any(b[0] != "#" or b[1:] not in hedef for b in d.bag):
        raise ValueError("Kırık veya yinelenen çapa")
    if set(hedef) != {b[1:] for b in d.bag}:
        raise ValueError("Bağsız bölüm")
    # Ardışık iki çapa arasındaki satırlar bir ekranı aşmasın.
    satirlar = list(d.satirlar(79))
    boy = {}
    for (ad, bas), (_, son) in zip(d.capa, d.capa[1:]):
        if ad in DERSLER + DILLER:
            boy[ad] = sum(bas <= i < son for i, _ in satirlar)
    if len(boy) != 28 or max(boy.values()) > 24:
        raise ValueError(("ekran", boy))
    if len(s.encode()) > 65536:
        raise ValueError("Küçük sayfa sınırı")
    print(f"HTML {len(s.encode())} bayt, {len(d.bag)} bağ, {len(hedef)} çapa, en çok {max(boy.values())} satır")
    return d


def dogrula(yaz=False):
    s = "\n".join(parcalar())
    d = denetle(s)
    if yaz:
        HTML.write_text(s, encoding="utf-8", newline="")
    if HTML.read_text(encoding="utf-8") != s:
        raise ValueError("tur.html bayat. sayfa.py --yaz ile yenile.")
    return d


if __name__ == "__main__":
    dogrula(sys.argv[1:] == ["--yaz"])
