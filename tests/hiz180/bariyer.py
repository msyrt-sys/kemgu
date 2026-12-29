"""Altın kapısının gerçek x86 ve ARM ölçücüsünü dalganın birleşik kaynağında da çalıştır."""
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/altin"))
from yapi import yapi


def denetle(yol, adet):
    sonuc = yapi("build/codegen", yol, "bariyer")
    if not isinstance(sonuc, dict) or sonuc["csdb"] != adet or sonuc["lfence"] != adet:
        raise ValueError((yol, adet, sonuc))
    print(yol.name, sonuc)


denetle(Path("test/cg_korpus/cg_sabitsure.kem"), 10)
with tempfile.TemporaryDirectory(dir="build") as td:
    kok = Path("stdlib/kripto")
    for ad, yollar, beklenen, acik in [
        ("ozet", ["karma", "blake3"], 38, 0),
        ("akis", ["cekirdek/sifre_cekirdek"], 25, 1),
    ]:
        kod = "\n".join((kok / (y + ".kem")).read_text(encoding="utf-8") for y in yollar)
        yol = Path(td, ad + ".kem")
        yol.write_text(kod, encoding="utf-8", newline="")
        govde = re.sub("//[^\n]*", "", kod)
        # Her sarma ve açma noktasında bir bariyer. Yalnız mevcut AEAD doğrulaması açılır.
        sarma = len(re.findall(r"\bsabitsüre_olustur\s*\(", govde))
        if sarma != beklenen or len(re.findall(r"\bifşa\s*\(", govde)) != acik:
            raise ValueError(ad + " sabit süre sınırları")
        denetle(yol, sarma + acik)
