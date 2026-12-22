"""Kurulumdaki paket kümelerini CI ve yerel kurulum tarifiyle karşılaştır."""
from pathlib import Path
import re


def bolum(metin, desen, ad):
    m = re.search(desen, metin, re.M)
    if not m or not m[1].strip():
        raise ValueError(f"{ad} paket listesi bulunamadı")
    return set(m[1].split())


def denetle():
    ci = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
    yerel = Path("CLAUDE.md").read_text(encoding="utf-8")
    belge = Path("belgeler/KURULUM.md").read_text(encoding="utf-8")
    apt = r"^\s*sudo apt-get install -y (.+)$"
    beklenen = {
        "Linux CI": bolum(ci.replace("\\\n", " "), apt, "ci.yml Linux"),
        "Linux ARM64": bolum(yerel.replace("\\\n", " "), apt, "CLAUDE.md"),
        "Windows": bolum(ci, r"^ +install: >-\n((?: +[\w.-]+\n)+)", "ci.yml Windows"),
    }
    fark = []
    for ad, kaynak in beklenen.items():
        yazili = bolum(belge, rf"^\| {ad} \| `([^`]+)` \|$", f"KURULUM.md {ad}")
        for yeri, eksik in (("kılavuzda", kaynak - yazili), ("kaynakta", yazili - kaynak)):
            if eksik:
                fark.append(f"{ad} {yeri} eksik {', '.join(sorted(eksik))}")
    if fark:
        raise ValueError("\n".join(fark))
    print("Kurulum paketleri CI ve CLAUDE.md ile eşit")


if __name__ == "__main__":
    try:
        denetle()
    except ValueError as hata:
        raise SystemExit(str(hata))
