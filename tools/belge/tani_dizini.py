"""Tanı kodlarını, nedenlerini ve bunlara değinen dersleri bir Markdown dizinine yaz.

Bir kod birden çok nedenle verilebilir; ayrıntılı nedenler `tani_nedenleri.tsv`dedir (kod, ileti). Derleyici kısa
iletiyi basar (`selfhost/codegen.kem` içindeki `tani_metni`). Yeni kodun nedeni elle eklenir."""
from collections import defaultdict
from html import escape
from pathlib import Path
import re

KITAP = Path("belgeler/kitap")
HEDEF = KITAP / "tani-dizini.md"
KOD = r"[A-Z]+[0-9]{2,3}[a-z]?"   # G42 iki rakamlı


def tani_metinleri():
    """Derleyicinin bastığı ileti: kod → metin."""
    kem = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    alan = kem.split("işlev tani_metni(")[1].split("\n}")[0]
    sonuc = dict(re.findall(rf'metin_esit\(k, "({KOD})"\) {{ ver "(.*?)"; }}', alan))
    if not sonuc or len(sonuc) != alan.count('metin_esit(k, "'):
        raise ValueError("tani_metni çözülemedi")
    bozuk = [k for k, m in sonuc.items() if not m.strip() or re.fullmatch(KOD, m.strip())]
    if bozuk:
        raise ValueError(f"açıklama yerine kod ya da boş ileti: {bozuk}")
    return sonuc


def nedenler():
    sonuc = defaultdict(set)
    for satir in Path(__file__).with_name("tani_nedenleri.tsv").read_text(encoding="utf-8").splitlines():
        kod, ileti = satir.split("\t")
        if not re.fullmatch(KOD, kod) or not ileti.strip():
            raise ValueError(f"geçersiz neden: {satir}")
        sonuc[kod].add(ileti)
    # Nedeni henüz yazılmamış kod derleyicinin kısa iletisiyle görünür.
    for kod, ileti in tani_metinleri().items():
        if kod not in sonuc:
            sonuc[kod].add(ileti)
    return sonuc


def uret():
    gecen = defaultdict(list)
    for dosya in sorted(KITAP.glob("*.md")):
        if dosya == HEDEF:
            continue
        for kod in set(re.findall(rf'\b{KOD}\b', dosya.read_text(encoding="utf-8"))):
            gecen[kod].append(f"[{dosya.stem}]({dosya.name})")
    satirlar = [
        "# Tanı kodları dizini", "",
        "`tools/belge/tani_nedenleri.tsv` ve derleyicinin iletilerinden `tools/belge/tani_dizini.py` ile üretilir.",
        "Bir kod birden fazla denetimde kullanılabilir. `%s` gibi alanları derleyici doldurur.",
        "Son sütundaki çizgi, kodun henüz bir derste geçmediğini gösterir.", "",
        "| Kod | Nedenler | Kitapta geçtiği yer |", "|---|---|---|",
    ]
    for kod, metinler in sorted(nedenler().items()):
        metin = "<br>".join("<code>" + escape(x, quote=False).replace("|", "&#124;").replace("`", "&#96;")
                            + "</code>" for x in sorted(metinler))
        satirlar.append(f"| {kod} | {metin} | {', '.join(gecen[kod]) or '—'} |")
    return "\n".join(satirlar) + "\n"


if __name__ == "__main__":
    HEDEF.write_text(uret(), encoding="utf-8")
