"""Ürün ağacına yazmadan birim testinin tam beklenen yerde düştüğünü kanıtla."""
from pathlib import Path
import subprocess
import tempfile

from kapi import derle

BOZMALAR = [
    ("ara", "say(i)", "say(i + 1)", 11),
    ("bicim", 'ek(girinti, "  ")', 'ek(girinti, " ")', 21),
    ("tablo", "x = -x;", "x = x;", 31),
    ("http", "say(metin_uzunluk(govde))", "say(metin_uzunluk(govde) + 1)", 41),
    ("depo", "v = a[2];", "v = a[1];", 51),
    ("depo", "i = d.sonraki[i - 1];", "i = 0;", 53),
    ("dizi", "adet = adet + 1;", "adet = adet + 2;", 61),
    ("ifade", "sol = sol * sag;", "sol = sol + sag;", 71),
    ("birim", "ofset: 32", "ofset: 31", 101),
    ("isin", "220 * h", "210 * h", 91),
    ("hamle", "iken b < 64", "iken b < 57", 81),
]


def main():
    for ad, eski, yeni, kod in BOZMALAR:
        with tempfile.TemporaryDirectory(dir="build", prefix="boz234_") as yol:
            d = Path(yol)
            s = Path(f"ornekler/atolye/{ad}.kem").read_text(encoding="utf-8")
            if s.count(eski) != 1:
                raise AssertionError((ad, eski))
            (d / f"{ad}.kem").write_text(s.replace(eski, yeni), encoding="utf-8")
            t = Path("tests/ornek234/birim.kem").read_text(encoding="utf-8")
            t = t.replace(f"ornekler::atolye::{ad}::", f"build::{d.name}::{ad}::")
            kaynak = d / "sinama.kem"
            kaynak.write_text(t, encoding="utf-8")
            ikili = derle(d, kaynak, "bozuk")
            rc = subprocess.run([ikili], timeout=5).returncode
            if rc != kod:
                raise AssertionError((ad, rc, kod))
            print(ad, "yakalandı", rc)


if __name__ == "__main__":
    main()
