"""Beklentiyi değiştir. Her defasında aynı satırın yakalandığını kanıtla."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/altin"))
from miras import TABLO, denetle


def sina(derleyici):
    kaynak = TABLO.read_text(encoding="utf-8").splitlines()
    with TemporaryDirectory(dir="build") as d:
        tablo = Path(d) / TABLO.name
        for ad, eski, yeni in [
            ("lexer:30", "EGER", "DEGILSE"),
            ("parser:71", "ISLEV", "YAPI"),
            ("escape:149", "çağıran", "yerel"),
            ("tip_kontrol:221", "T002:1:37", "T002:1:38"),
            ("linear:1009", "L002:5:30", "L002:5:31"),
        ]:
            satir, = [s for s in kaynak if s.startswith(ad + "\t")]
            if satir.count(eski) != 1:
                raise AssertionError(f"{ad} bozma uygulanamadı")
            kopya = kaynak.copy()
            kopya[kopya.index(satir)] = satir.replace(eski, yeni)
            tablo.write_text("\n".join(kopya) + "\n", encoding="utf-8")
            try:
                denetle(derleyici, tablo)
            except ValueError as hata:
                if not str(hata).startswith(ad + " "):
                    raise
                print(f"{ad} {eski} → {yeni} (1) yakalandı")
            else:
                raise AssertionError(f"sessiz geçti: {ad}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", required=True)
    sina(p.parse_args().derleyici)
