"""RT tanıları iki sürücüde, sayısal çevrimler ölçüm kopyasında sınanır."""
import argparse
import subprocess
import tempfile
from pathlib import Path

KORPUS = Path("test/rt_korpus")


def olc(derleyici, kip, sonda=False):
    tanilar, maliyetler = [], []
    for dosya in sorted(KORPUS.glob("*.kem")):
        for mimari in ("arm64", "x86_64"):
            p = subprocess.run([derleyici, kip, "--mimari", mimari, dosya.as_posix()],
                               capture_output=True, check=True, timeout=15)
            satirlar = p.stdout.decode("utf-8").splitlines()
            if not satirlar or (p.stderr and not sonda):
                raise ValueError(f"{dosya}: boş çıktı veya stderr {p.stderr[:120]!r}")
            for satir in satirlar:
                tani = "OK\t-\t-" if satir == "OK" else satir
                tanilar.append(f"{dosya.name}\t{mimari}\t{tani}")
            for cevrim in p.stderr.decode("utf-8").splitlines():
                maliyetler.append(f"{dosya.name}\t{mimari}\t{cevrim}")
    return tanilar, maliyetler


def sonda_derle(dizin, cc, nesneler, fark):
    # C sürücüsü dönüş değerini atıyor. Yalnız geçici kopyada işlev başına
    # satır ve çevrimi stderr'e geçir. Özgün --checkdump ayrıca karşılaştırılır.
    kaynak = Path("src/wcet.c").read_text(encoding="utf-8")
    yer = "wk->aktif_islev = eski;"
    if kaynak.count(yer) != 1 or kaynak.count("op = 30;") != 1:
        raise ValueError("WCET ölçüm noktası değişti")
    kaynak = kaynak.replace(yer, yer + '\n    fprintf(stderr, "%d\\t%lld\\n", islev->satir, (long long)r);')
    if fark:
        kaynak = kaynak.replace("op = 30;", f"op = {30 + fark};")
    kopya = dizin / "wcet.c"
    kopya.write_text(kaynak, encoding="utf-8")
    ikili = dizin / "sonda.exe"
    subprocess.run([cc, "-std=c11", "-Isrc", kopya, *nesneler, "-o", ikili], check=True)
    return ikili


def denetle(ad, sonuc):
    beklenen = (KORPUS / ad).read_text(encoding="utf-8").splitlines()[1:]
    if beklenen and beklenen == sonuc:
        print(f"RT {ad} {len(sonuc)} satır GEÇTİ")
        return True
    for i in sorted(set(beklenen) - set(sonuc))[:8]:
        print("beklenen", i)
    for i in sorted(set(sonuc) - set(beklenen))[:8]:
        print("gelen", i)
    print(f"{ad} KALDI (sıra ve tekrarlar dahil)")
    return False


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--derleyici", required=True)
    a.add_argument("--self", action="store_true", help="KEMGU --check düz tanı kipi")
    a.add_argument("--cc", default="gcc")
    a.add_argument("--sapma", type=int, choices=(-1, 1), default=0)
    a.add_argument("--nesneler", nargs="+")
    sec = a.parse_args()
    tanilar, _ = olc(sec.derleyici, "--check" if sec.self else "--checkdump")
    tamam = denetle("beklenen.tsv", tanilar)
    if sec.nesneler:
        with tempfile.TemporaryDirectory(dir="build") as td:
            sonda = sonda_derle(Path(td), sec.cc, sec.nesneler, sec.sapma)
            tekrar, maliyetler = olc(sonda, "--checkdump", True)
            tamam &= denetle("cevrim.tsv", maliyetler) and tekrar == tanilar
    elif sec.sapma:
        a.error("--sapma için --nesneler gerekli")
    else:
        print("Yalnız tanılar ölçüldü. Sürücü çevrim sayısı vermiyor.")
    return int(not tamam)


if __name__ == "__main__":
    raise SystemExit(main())
