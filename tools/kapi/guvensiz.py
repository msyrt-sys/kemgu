"""Kullanıcı programlarında dosya başına güvensiz blok tavanını denetler."""

import argparse
from pathlib import Path
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
TABAN = KOK / "tools/kapi/guvensiz.tsv"


def say(derleyici, yol):
    # Yorumları, kaçışları ve ham metinleri dilin kendi lexer'ı ayırır.
    sonuc = subprocess.check_output([derleyici, "--token", yol], cwd=KOK)
    adlar = [satir.partition(b"\t")[0] for satir in sonuc.splitlines()]
    if not adlar or adlar[-1] != b"DOSYA_SONU" or b"HATALI" in adlar:
        raise ValueError(f"{yol} için geçerli belirteç akışı alınamadı")
    return sum(a == b"GUVENSIZ" and b == b"SOL_SUSLU" for a, b in zip(adlar, adlar[1:]))


def envanter(derleyici, dizin):
    sonuc = {p.relative_to(dizin).as_posix(): say(derleyici, p)
             for p in sorted(dizin.rglob("*")) if p.name.endswith((".kem", ".kem.in")) and p.is_file()}
    if not sonuc:
        raise ValueError(f"{dizin} içinde kullanıcı programı yok")
    return sonuc


def tablo(sayilar):
    return "".join(f"{ad}\t{n}\n" for ad, n in sorted(sayilar.items()))


def denetle(derleyici, *, yaz=False, taban=TABAN, dizin=KOK / "test/kullanici"):
    simdi = envanter(derleyici, dizin)
    metin = taban.read_text(encoding="utf-8")
    once = {ad: int(n) for ad, n in (s.split("\t") for s in metin.splitlines())}
    if tablo(once) != metin or any(n < 0 for n in once.values()):
        raise ValueError(f"Bozuk veya yinelenen taban kaydı {taban}")
    print(f"güvensiz — {len(simdi)} kaynak, {sum(n > 0 for n in simdi.values())} dosyada "
          f"{sum(simdi.values())} blok")
    artis = False
    for ad in sorted(once.keys() | simdi.keys()):
        if once.get(ad) != simdi.get(ad):
            print(f"{ad}  {once.get(ad, 'yeni')} → {simdi.get(ad, 'silindi')}")
            artis |= simdi.get(ad, 0) > once.get(ad, 0)
    if artis:
        print("güvensiz tavanı aşıldı, taban korunuyor", file=sys.stderr)
        return 1
    if yaz:
        taban.write_text(tablo(simdi), encoding="utf-8", newline="\n")
    elif simdi != once:
        print("Tabanı python3 tools/kapi/guvensiz.py --yaz ile yenileyin", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", type=Path, default=Path("build/kemgu"))
    p.add_argument("--yaz", action="store_true", help="Yalnız artış yoksa tabanı yenile")
    args = p.parse_args()
    sys.exit(denetle(KOK / args.derleyici, yaz=args.yaz))
