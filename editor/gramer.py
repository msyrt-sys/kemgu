"""Uzantı için depodaki ortak TextMate üreticisini kullan."""
from pathlib import Path
import re
import sys

DIZIN = Path(__file__).resolve().parent
sys.path.insert(0, str(DIZIN.parent / "tools/editor"))
from gramer_uret import SOZ, gramer, json_yaz

HEDEF = DIZIN / "vscode-kemgu/syntaxes/kemgu.tmLanguage.json"


def uret():
    metin = (DIZIN.parent / "belgeler/dil/anahtar.md").read_text(encoding="utf-8")
    tablo = dict(re.findall(r"^\| (\w+) \| ([A-Z_]+) \|$", metin, re.M))
    if tablo != SOZ["anahtar"]:
        raise ValueError("Dil başvurusu ve sözcük tablosu farklı")
    return gramer()


if __name__ == "__main__":
    json_yaz(HEDEF, uret())
