"""T3 beklentilerini bağımsız üret ve izlenen kaynaklarla karşılaştır."""
from pathlib import Path
import subprocess
import sys

DIZIN = Path(__file__).resolve().parent


def uret(ad):
    return subprocess.check_output(
        [sys.executable, "-B", DIZIN / ad], text=True, encoding="utf-8")


def denetle():
    stil = (DIZIN / "basamak.tsv").read_text(encoding="utf-8")
    if uret("basamak.py") != stil:
        raise ValueError("Stil beklentileri güncel değil")
    resim = (DIZIN.parent / "uygulama" / "t3_resim_bulanik_test.kem").read_text(encoding="utf-8")
    parca = resim.partition("kullan test::")[0]
    if uret("resim_ornek.py") != parca:
        raise ValueError("PNG örnekleri güncel değil")
    print("T3 stil ve PNG yeniden üretimi OK")


if __name__ == "__main__":
    denetle()
