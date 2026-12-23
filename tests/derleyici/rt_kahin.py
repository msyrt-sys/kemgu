"""Gerçek zaman kurallarının tanıları iki hedefte donuk tabloyla karşılaştırılır."""
import argparse
import subprocess
from pathlib import Path

KORPUS = Path("test/rt_korpus")


def olc(derleyici):
    for dosya in sorted(KORPUS.glob("*.kem")):
        for mimari in ("arm64", "x86_64"):
            p = subprocess.run([derleyici, "--checkdump", "--mimari", mimari, dosya.as_posix()],
                               capture_output=True, check=True, timeout=15)
            satirlar = p.stdout.decode("utf-8").splitlines()
            if not satirlar or p.stderr:
                raise ValueError(f"{dosya}: boş çıktı veya stderr {p.stderr[:120]!r}")
            for satir in satirlar:
                yield f"{dosya.name}\t{mimari}\t" + ("OK\t-\t-" if satir == "OK" else satir)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--derleyici", required=True)
    sonuc = list(olc(a.parse_args().derleyici))
    beklenen = (KORPUS / "beklenen.tsv").read_text(encoding="utf-8").splitlines()[1:]
    if beklenen and beklenen == sonuc:
        print(f"RT beklenen.tsv {len(sonuc)} satır GEÇTİ")
        return 0
    for ad, fark in (("beklenen", set(beklenen) - set(sonuc)), ("gelen", set(sonuc) - set(beklenen))):
        for i in sorted(fark)[:8]:
            print(ad, i)
    print("beklenen.tsv KALDI (sıra ve tekrarlar dahil)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
