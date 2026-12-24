"""İmajdaki düz metin, okurun kılavuzda gördüğü kısa yardım listesidir."""
from pathlib import Path


def kisa_yardim():
    metin = Path("belgeler/KEMGU_OS_Kullanici_Kilavuzu.md").read_text(encoding="utf-8")
    _, kalan = metin.split("<!-- kısa yardım -->\n")
    liste, _ = kalan.split("<!-- yardım sonu -->")
    satirlar = liste.splitlines()
    if not 1 <= len(satirlar) <= 7 or not all(
            s.startswith("- ") and 2 < len(s) <= 39 for s in satirlar):
        raise ValueError("Özet tek Düzenle penceresine sığmalı")
    return "".join(s[2:] + "\n" for s in satirlar).encode()
