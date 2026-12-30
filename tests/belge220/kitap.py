"""Kitapta sınanmayan KEMGU parçalarına izin verme."""
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path("tools/belge").resolve()))
from ornek_denetle import dene, oku


def tara(yol):
    metin = yol.read_text(encoding="utf-8")
    ornekler = oku(yol)
    if any(o.tur == "parca" for o in ornekler):
        raise ValueError("Sınanmayan parça")
    if len(ornekler) != len(re.findall(r"^ *(?:`{3,}|~{3,}) *(?:kemgu|kem)\b", metin, re.M)):
        raise ValueError("Tanınmayan kod çiti")
    return ornekler


def kirmizi(islem, iz):
    try:
        islem()
    except ValueError as hata:
        if iz not in str(hata):
            raise
        print("Kırmızı ·", iz)
        return
    raise ValueError("Bozma kaçtı " + iz)


if __name__ == "__main__":
    kitap = Path("belgeler/kitap")
    yollar = sorted(kitap.glob("*.md"))
    tumu = []
    for yol in kitap.rglob("*.md"):
        if yol in yollar and yol.name != "tani-dizini.md":
            tumu.extend(tara(yol))
        elif re.search(r"^ *(?:`{3,}|~{3,}) *(?:kemgu|kem)\b", yol.read_text(encoding="utf-8"), re.M):
            raise ValueError(f"Kitap kapısının dışında örnek {yol}")
    print(len(tumu), "örnek,", sum(o.tur == "ret" for o in tumu), "ret")
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        p = dizin / "ders.md"
        s = (kitap / "22-cekirdek.md").read_text(encoding="utf-8")
        p.write_bytes((s + "\n<!-- parca deneme -->\n```kemgu\nişlev f() {}\n```\n").encode())
        kirmizi(lambda: tara(p), "Sınanmayan parça")
        p.write_bytes((s + "\n~~~kemgu\nişlev f() {}\n~~~\n").encode())
        kirmizi(lambda: tara(p), "Tanınmayan kod çiti")
        p.write_bytes(s.replace("durum(3)", "durum(1)").encode())
        kirmizi(lambda: dene(tara(p)[0], "codegen", dizin), "beklenen (0,")
