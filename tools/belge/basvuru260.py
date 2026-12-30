"""Kitaplık bildirimlerini ve modül sonundaki /// belge yorumlarını oku."""
from collections import Counter
from pathlib import Path
import re

from stdlib import GENEL, imzalar, oku, temizle

AYRAC = "/// @başvuru\n"


def kaynaklar():
    for yol in sorted(Path("stdlib").rglob("*.kem")):
        govde, ayrac, ek = oku(yol).partition(AYRAC)
        bildirim = list(imzalar(temizle(govde)))
        if not bildirim and not ayrac:
            continue
        if ayrac and (not ek or any(not s.startswith("/// ") for s in ek.splitlines())):
            raise ValueError(f"{yol} belge yorumu bekleniyor")
        yield yol, govde, bildirim, [s[4:] for s in ek.splitlines()]


def say():
    toplam = Counter()
    sozlesme = {s.split("\t")[0] for s in oku("tools/belge/sozlesme.tsv").splitlines()}
    for yol, kod, bildirim, ek in kaynaklar():
        bitisik = set(re.findall(r"^//[^\n]*\w[^\n]*\ngenel\s+\w+\s+(?:tekkez\s+)?(\w+)", kod, re.M))
        belgeli = {s.split()[1] for s in ek if s.startswith("@ad ")}
        for tur, ad, _ in bildirim:
            sozlesme.remove(f"{yol.stem}.{ad}")
            toplam[tur] += 1
            toplam["kripto" if "kripto" in yol.parts else "diğer"] += 1
            toplam["bitişik"] += ad in bitisik
            toplam["belge"] += ad in belgeli
            toplam["örnek"] += any(re.search(rf"\b{ad}\s*\(", s) for s in ek if not s.startswith("@"))
        toplam["modül"] += 1
    if sozlesme or not toplam:
        raise ValueError(f"Bildirimlerle sözleşmeler farklı {sozlesme}")
    print(dict(toplam))


if __name__ == "__main__":
    say()
