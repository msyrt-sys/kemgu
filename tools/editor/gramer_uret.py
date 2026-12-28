"""Sözcük tablosundan TextMate gramerini üret."""
import json
import re

from sozcuk_uret import DIZIN, SOZLUK, json_yaz

GRAMER = DIZIN / "kemgu.tmLanguage.json"
SOZ = json.loads(SOZLUK.read_text(encoding="utf-8"))
# Sözcük çözümleyici yalnız bu Unicode harflerini, ASCII harflerini ve alt çizgiyi alır.
HARF = "A-Za-z_ÇĞİÖŞÜçğıöşü"
SON = f"(?![{HARF}0-9])"
AD = f"[{HARF}][{HARF}0-9]*"
SINIF = {
    "keyword.control": "EGER DEGILSE ESLES ICIN IKEN VER",
    "keyword.operator.logical": "DEGIL VE VEYA",
    "keyword.operator.cast": "OLARAK",
    "keyword.other.memory": "BOLGE DELEGE GERI_AL GUVENSIZ IMHA KULLAN",
    "storage.modifier": "CIPLAK GERCEKZAMANLI SATIRICI_ASM",
    "storage.type.concurrent": "GOREV KANAL",
    "storage.type.memory": "SABITSURE TEKKEZ YETKI",
    "storage.type": "BOS SECIMLIK SONUC VEKTOR",
    "storage.type.declaration": "CESIT DEGISKEN DISA GENEL ISLEV KURESEL MODUL OZELLIK SABIT UYGULA YAPI",
    "constant.language": "DOGRU YANLIS HIC",
    "support.function.constructor": "DEGER HATA TAMAM",
    "variable.language": "KENDIN",
}


def siniflar(soz):
    ters = {v: k for k, v in soz["anahtar"].items()}
    sonuc = {ters[t]: ad for ad, turler in SINIF.items() for t in turler.split()}
    if sonuc.keys() != soz["anahtar"].keys():
        raise ValueError("Sınıflandırılmamış anahtar")
    for ad in soz["tipler"]:
        sonuc.setdefault(ad, "storage.type")
    return sonuc


def esle(ad, desen):
    return {"name": ad + ".kemgu", "match": desen}


def gramer():
    sozler = siniflar(SOZ)
    blok = {"include": "#blok"}
    kurallar = [
        esle("comment.line.double-slash", r"//[^\n]*"),
        blok,
        {"name": "string.quoted.other.raw.kemgu", "begin": 'r(#*)"', "end": r'"\1'},
        esle("string.quoted.double", r'"(?:[^"\\\n]|\\.)*"'),
        esle("string.quoted.single", r"'(?:[^'\\\n]'|\\'(?!'))"),
        esle("invalid.illegal.string", r'"[^\n]*|\'\\\'\'|\'[^\'\n]*\'?'),
        esle("invalid.illegal.number", r"0[xX]_*(?![0-9A-Fa-f_])|0[bB]_*(?![01_])|0[oO]_*(?![0-7_])|"
             r"[0-9][0-9_]*(?:\.(?!\.)[0-9_]*)?[eE](?:[+-]_*(?![0-9_])|_+(?![0-9_])|(?![0-9_+-]))"),
        esle("constant.numeric", r"0[xX][0-9A-Fa-f_]*|0[bB][01_]*|0[oO][0-7_]*|"
             r"[0-9][0-9_]*(?:\.(?!\.)[0-9_]*)?(?:[eE][+-]?[0-9_]*)?"),
    ]
    # Bildirimde ayrılmış sözcüğü ad olarak yutma.
    yasak = "(?!(?:" + "|".join(sozler) + ")" + SON + ")"
    for bildirim, kapsam in [("işlev", "function"), ("yapı|çeşit|özellik", "type")]:
        kurallar.append({
            "match": f"({bildirim})[ \\t]+({yasak}{AD})",
            "captures": {"1": {"name": "storage.type.declaration.kemgu"},
                         "2": {"name": f"entity.name.{kapsam}.kemgu"}},
        })
    for sinif in SINIF:
        adlar = sorted(k for k, v in sozler.items() if v == sinif)
        kurallar.append(esle(sinif, "(?:" + "|".join(adlar) + ")" + SON))
    simgeler = sorted(SOZ["simgeler"], key=lambda s: (-len(s), s))
    kurallar.extend([
        esle("support.function", AD + r"(?=[ \t]*(?:\(|::<))"),
        esle("entity.name.namespace", AD + "(?=::)"),
        esle("variable.other", AD),
        esle("punctuation.accessor.generic", "::(?=<)"),
        esle("punctuation.accessor", "::"),
        esle("keyword.operator", "|".join(re.escape(s) for s in simgeler if s != "::")),
    ])
    return {"name": "KEMGU", "scopeName": "source.kemgu", "fileTypes": ["kem"],
            "patterns": kurallar,
            "repository": {"blok": {"name": "comment.block.kemgu", "begin": r"/\*",
                                    "end": r"\*/", "patterns": [blok]}}}


if __name__ == "__main__":
    for yol in (GRAMER, DIZIN / "vscode-kemgu" / GRAMER.name):
        json_yaz(yol, gramer())
