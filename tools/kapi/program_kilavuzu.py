"""Program kılavuzunun kaynak bloklarını gerçek kullanıcı programlarından üret."""
import argparse
from pathlib import Path
import re

DIZIN = Path("test/kullanici/kilavuz")
BELGE = Path("belgeler/KEMGU_OS_Program_Yazma.md")
BLOK = re.compile(r"^<!-- program: (\w+) -->\n```kem\n.*?^```$", re.M | re.S)


def denetle(yaz=False):
    metin = BELGE.read_text(encoding="utf-8")
    kaynaklar = {p.stem: p for p in DIZIN.glob("*.kem")}
    adlar = BLOK.findall(metin)
    if (not adlar or len(adlar) != metin.count("```kem") or
            sorted(adlar) != sorted(kaynaklar) or len(adlar) != metin.count("<!-- program:")):
        raise ValueError(f"Program blokları eksik veya tekrarlı: {adlar}")

    def doldur(m):
        kod = kaynaklar[m[1]].read_text(encoding="utf-8").rstrip()
        return f"<!-- program: {m[1]} -->\n```kem\n{kod}\n```"

    yeni = BLOK.sub(doldur, metin)
    if yeni != metin:
        if not yaz:
            raise ValueError("Program metni bayat. python3 tools/kapi/program_kilavuzu.py --yaz")
        BELGE.write_text(yeni, encoding="utf-8")
    return kaynaklar


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    print("Programlar:", ", ".join(sorted(denetle(p.parse_args().yaz))))
