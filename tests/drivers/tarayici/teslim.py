"""Spark tam takım günlüğünde her T3 örneğinin bir kez çalıştığını denetle."""
import argparse
from collections import Counter
from pathlib import Path
import re


def denetle(yol):
    s = yol.read_text(encoding="utf-8", errors="replace")
    beklenen = {p.name for p in Path("tests/drivers/uygulama").glob("t3_*_test.kem")}
    bulunan = Counter(re.findall(
        r"^CHATGPT_DOGRULA OK tests/drivers/uygulama/(t3_\w+_test[.]kem)$", s, re.M))
    if not beklenen or bulunan != Counter(beklenen):
        raise ValueError(f"Eksik {beklenen-bulunan.keys()}, fazla {bulunan-Counter(beklenen)}")
    if "Takım kipi: yerel" not in s or "Geçici dizin: önce 0, sonra 0, yeni 0" not in s:
        raise ValueError("Yerel takım veya geçici dizin sonucu eksik")
    kopru = re.findall(r"ChatGPT köprüsü: kart [+] (\d+) test GEÇTİ", s)
    # Başka kapılar aynı doğrulayıcı ile ek testler çalıştırır.
    blok = s.partition("=== ChatGPT köprüsü: dil kartı +")[2].partition("=== ChatGPT köprüsü: kart +")[0]
    basarili = re.findall(r"^CHATGPT_DOGRULA OK tests/drivers/.*$", blok, re.M)
    if kopru != [str(len(basarili))] or len(set(basarili)) != len(basarili):
        raise ValueError("Köprü sayısı farklı")
    print(yol, "T3", len(beklenen), "köprü", len(basarili), "ATLANDI", s.count("ATLANDI"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gunluk", nargs="+", type=Path)
    for yol in p.parse_args().gunluk:
        denetle(yol)
