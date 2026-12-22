"""C tanılarını ve bunlara değinen dersleri bir Markdown dizinine yaz."""
import ast
from collections import defaultdict
from html import escape
from pathlib import Path
import re

KITAP = Path("belgeler/kitap")
HEDEF = KITAP / "tani-dizini.md"
KOD = r"[A-Z]+[0-9]{3}[a-z]?"
DIZGI = r'"(?:\\.|[^"\\])*"'
BIRLESIK = rf'(?:{DIZGI}\s*)+'


def ayikla(metin):
    # Dizgilerin içindeki yorum işaretlerini koru.
    desen = rf"""{DIZGI}|'(?:\\.|[^'\\])*'|/\*.*?\*/|//[^\n]*"""
    return re.sub(desen, lambda m: " " if m[0].startswith("/") else m[0], metin, flags=re.S)


def coz(ifade):
    # Yan yana C dizgileri ve UTF-8 kaçışları.
    ham = b"".join(ast.literal_eval(x.encode("utf-8").decode("latin1")).encode("latin1")
                   for x in re.findall(DIZGI, ifade))
    return ham.decode("utf-8")


def iletiler():
    sonuc = defaultdict(set)
    kodlar = set()
    for yol in sorted(Path("src").glob("*.c")):
        s = ayikla(yol.read_text(encoding="utf-8"))
        kodlar.update(re.findall(rf'"({KOD})"', s))
        for kod, ileti in re.findall(rf'"({KOD})"\s*,\s*({BIRLESIK})', s):
            if not re.fullmatch(rf'"{KOD}"', ileti.strip()):
                sonuc[kod].add(coz(ileti))
        # Yetki ve lineer değer türüne göre birlikte seçilen kod ve ileti.
        for a, b, x, y in re.findall(
                rf'\?\s*"({KOD})"\s*:\s*"({KOD})";\s*[^;]+?\?\s*({DIZGI})\s*:\s*({DIZGI})', s):
            sonuc[a].add(coz(x))
            sonuc[b].add(coz(y))
        for kod, x, y in re.findall(rf'"({KOD})",\s*bir_mi\s*\?\s*({DIZGI})\s*:\s*({DIZGI})', s):
            sonuc[kod].update((coz(x), coz(y)))
        for ac, kapa in re.findall(r'parse_generic_listesi\(p, "(\w+)", "(\w+)"', s):
            for ad, kod in (("kod_ac", ac), ("kod_kapa", kapa)):
                for x in re.findall(rf'\b{ad},\s*({DIZGI})', s):
                    sonuc[kod].add(coz(x))
        # tip_hata'ya doğrudan dizgi yerine snprintf tamponu verilebiliyor.
        for m in re.finditer(r'tip_hata\([^;]+?"(\w+)", (m|msj|msg)\);', s):
            kod, ad = m.groups()
            bas = s.rfind(f"char {ad}[", 0, m.start())
            bicim = re.search(rf'snprintf\({ad}[^,]*, [^,]+,\s*({BIRLESIK})', s[bas:m.start()])
            if not bicim:
                raise ValueError(f"{yol} {kod} biçim dizgisi bulunamadı")
            ileti = coz(bicim[1])
            sonuc[kod].add(ileti + "…]" if ileti.endswith("[") else ileti)
    if not kodlar or kodlar != sonuc.keys():
        raise ValueError(f"İletisi çözülemeyen kodlar {sorted(kodlar ^ sonuc.keys())}")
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
        "`src/*.c` içindeki ileti kalıplarından `tools/belge/tani_dizini.py` ile üretilir.",
        "Bir kod birden fazla denetimde kullanılabilir. `%s` gibi alanları derleyici doldurur.",
        "Son sütundaki çizgi, kodun henüz bir derste geçmediğini gösterir.", "",
        "| Kod | C iletisi | Kitapta geçtiği yer |", "|---|---|---|",
    ]
    for kod, metinler in sorted(iletiler().items()):
        metin = "<br>".join("<code>" + escape(x, quote=False).replace("|", "&#124;").replace("`", "&#96;")
                            + "</code>" for x in sorted(metinler))
        satirlar.append(f"| {kod} | {metin} | {', '.join(gecen[kod]) or '—'} |")
    return "\n".join(satirlar) + "\n"


if __name__ == "__main__":
    HEDEF.write_text(uret(), encoding="utf-8")
