"""KEMGU sözcüklerini C tablolarından ve gerçek --token çıktısından üret."""
import ast
import json
import os
from pathlib import Path
import re
import string
import subprocess

DIZIN = Path(__file__).resolve().parent
KOK = DIZIN.parents[1]
SOZLUK = DIZIN / "kemgu_sozcukler.json"


def kaynak(ad):
    return (KOK / "src" / ad).read_text(encoding="utf-8")


def tablo(metin, ad):
    govde = metin.split(ad + "[] = {", 1)[1].split("};", 1)[0]
    govde = re.sub(r"/\*.*?\*/", "", govde, flags=re.S)
    sonuc = {}
    for satir in govde.splitlines():
        if not satir.strip():
            continue
        m = re.fullmatch(r'\s*\{((?:"[^"]*"\s*)+),\s*(\d+),\s*(\w+)\s*\},\s*', satir)
        if not m:
            raise ValueError(satir)
        # C'de bitişik dizgiler ve Türkçe harfleri oluşturan bayt kaçışları.
        veri = b"".join(ast.literal_eval("b" + s) for s in re.findall(r'"[^"]*"', m[1]))
        kelime = veri.decode()
        if len(veri) != int(m[2]) or kelime in sonuc:
            raise ValueError(kelime)
        sonuc[kelime] = m[3]
    if not sonuc:
        raise ValueError(ad)
    return sonuc


def olc(parcalar):
    veri = "\n".join(parcalar).encode()
    arac = KOK / "build" / ("kemgu.exe" if os.name == "nt" else "kemgu")
    cikti = subprocess.run([arac, "--token"], input=veri, check=True,
                           capture_output=True).stdout
    for satir in cikti.splitlines():
        tur, _, _, konum, boy = satir.split(b"\t")
        i = int(konum)
        if int(boy):
            yield veri[i:i+int(boy)].decode(), tur.decode()


def uret():
    anahtar = tablo(kaynak("anahtar_kelime.c"), "tablo")
    if dict(olc(anahtar)) != {k: v[4:] for k, v in anahtar.items()}:
        raise ValueError("C tablosu ile --token farklı")
    tipler = tablo(kaynak("tip_kontrol.c").split("static int basit_tip_adindan(")[1], "tbl")
    ifade = kaynak("ifade.c")
    dizi = re.search(r'!nitelikli_yol .*?memcmp\(ad, "(\w+)",', ifade)[1]
    kurucular = set(re.findall(r"if \(t.tip == (TOK_\w+)\)",
                               ifade[ifade.index("if (t.tip == TOK_TEKKEZ)"):ifade.index("/* === boş")]))
    tipler = sorted({dizi, *tipler, *(k for k, v in anahtar.items() if v in kurucular)})
    # Tek, çift ve üçlü operatörleri lexer'ın kendi en uzun eşleşmesiyle ölç.
    imler = string.punctuation.translate(str.maketrans("", "", "_'\""))
    aday = [*imler, *(a+b for a in imler for b in imler if a+b not in ("//", "/*")), "..."]
    simgeler = {k: v for k, v in olc(aday) if v != "HATALI"}
    ornek = ["0xA_B", "0b10", "0o17", "1_000", "1.2e-3", "2.", "'ş'", r"'\n'",
             r'"a\"b"', 'r"a"', 'r##"a"#"##', '// yorum', '/* a /* b */ c */', '@', '#']
    return {"anahtar": {k: v[4:] for k, v in anahtar.items()}, "tipler": tipler,
            "simgeler": simgeler, "ornekler": dict(olc(ornek)),
            "yorum": [s for s in ornek if not list(olc([s]))]}


def json_yaz(yol, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    json_yaz(SOZLUK, uret())
