"""Derleyicinin metin çıktılarının sabit özeti (H1): sözcükler, AST, tanılar, arayüz, bağımlılık.

Satır: dosya, kip, kaynak karması, çıkış, çıktı karması, C görüşü ("=" aynıydı, "≠" ayrışıyordu, "-" sorulmadı).
C derleyicisi depodan çıkmadan önce iki uygulama karşılaştırılarak kuruldu; sonra tek uygulamanın değişimini izler.
Yenileme:  python3 -B -X utf8 tools/altin/cikti.py --derleyici build/codegen --yenile
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

TABLO = Path("test/altin/cikti.tsv")
BASLIK = "dosya\tkip\tkaynak_sha256\tçıkış\tçıktı_sha256\tc"
TANI = ("test/snapshots", "test/ornekler/eski", "test/stdlib", "test/asan_matris", "test/crossfile", "stdlib")


def kem(kok, derin=False):
    yol = sorted(Path(kok).rglob("*.kem") if derin else Path(kok).glob("*.kem"))
    if not yol:
        raise ValueError(f"boş korpus: {kok}")
    return yol


# Gerçek programlar: iki uygulama bunlarda da sözcük sözcük, düğüm düğüm eşitti (eski *_bootstrap ve snapshot kapıları).
# Sürücü ve çekirdek kaynakları bilerek dışarıda: sık değişirler, donuk çıktı orada yalnız bayatlık üretir.
GENIS = ("test/snapshots", "test/ornekler/eski", "test/cg_korpus", "stdlib")


def girdiler():
    yield from ((y, "token") for y in kem("test/lex_korpus"))
    yield from ((y, "ast") for y in kem("test/parse_korpus"))
    for kok in GENIS:
        for y in kem(kok, True):
            if y.name != "konak.kem":   # üretilen dosya
                yield y, "token"
                yield y, "ast"
    for kok in TANI:
        for y in kem(kok):
            yield y, "tanı"
    for kok in ("test/check_korpus", "test/gomulu_korpus", "test/moduller"):
        for y in kem(kok, True):
            yield y, "insan"
    for kok in ("test/arayuz", "test/moduller", "stdlib"):
        for y in kem(kok, True):
            yield y, "arayüz"
    for y in kem("test/moduller"):
        if "işlev main" in y.read_text(encoding="utf-8"):
            yield y, "bağımlılık"


BAYRAK = {"token": ["--token"], "ast": ["--ast"], "tanı": ["--checkdump", "--mimari", "arm64"],
          "insan": ["--check", "--mimari", "arm64"], "arayüz": ["--arayuz"], "bağımlılık": ["--bagimliliklar"]}


def ozet(veri):
    return sha256(veri.replace(b"\r\n", b"\n")).hexdigest()


def olc(ikili, yol, kip):
    p = subprocess.run([ikili, *BAYRAK[kip], yol.as_posix()], stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
    if p.returncode not in (0, 1):
        raise ValueError(f"{yol} {kip}: rc={p.returncode} {p.stderr[:200]!r}")
    cikti = p.stdout + (p.stderr if kip == "insan" else b"")
    if kip == "bağımlılık":
        cikti = cikti.replace(b"\\", b"/")
    return str(p.returncode), ozet(cikti)


def iletisiz():
    """Derleyicide geçen her tanı kodunun iletisi olmalı (`tani_metni`)."""
    kaynak = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    kodlar = set(re.findall(r'"([A-Z]{1,4}[0-9]{3})"', kaynak))
    iletili = set(re.findall(r'^    eğer metin_esit\(k, "([A-Z]{1,4}[0-9]{3})"\)', kaynak, re.M))
    if not iletili or kodlar - iletili:
        raise ValueError(f"iletisi olmayan tanı kodu: {sorted(kodlar - iletili)}")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--derleyici", required=True)
    a.add_argument("--c")
    a.add_argument("--yenile", action="store_true")
    a.add_argument("--isci", type=int, default=6)
    a = a.parse_args()
    iletisiz()
    eski = {}
    if TABLO.exists():
        satirlar = TABLO.read_text(encoding="utf-8").splitlines()
        if satirlar[0] != BASLIK:
            raise ValueError("tablo başlığı tanınmıyor")
        for s in satirlar[1:]:
            h = s.split("\t")
            eski[h[0], h[1]] = h[2:]

    def bir(girdi):
        yol, kip = girdi
        rc, cikti = olc(a.derleyici, yol, kip)
        onceki = eski.get((yol.as_posix(), kip))
        c = onceki[3] if onceki and onceki[1:3] == [rc, cikti] else "-"
        if a.c and kip != "insan":   # ileti metni iki uygulamada zaten farklıydı (checker_diff normalleştirip ölçüyordu)
            c = "=" if olc(a.c, yol, kip) == (rc, cikti) else "≠"
        return (yol.as_posix(), kip), [ozet(yol.read_bytes()), rc, cikti, c]

    with ThreadPoolExecutor(a.isci) as h:
        yeni = dict(h.map(bir, list(girdiler())))
    fark = 0
    for k in sorted(eski.keys() | yeni.keys()):
        e, y = eski.get(k), yeni.get(k)
        if e and y and e[:3] == y[:3]:
            continue
        neden = "yeni girdi" if e is None else "girdi silindi" if y is None else \
            "kaynak değişti" if e[0] != y[0] else f"ÇIKTI DEĞİŞTİ (çıkış {e[1]} → {y[1]})"
        fark += 1
        if fark <= 40:
            print(f"  {'·' if a.yenile else '🔴'} {k[1]} {k[0]}: {neden}")
    if a.yenile:
        TABLO.write_bytes((BASLIK + "\n" + "".join("\t".join([*k, *v]) + "\n" for k, v in sorted(yeni.items()))).encode())
        print(f"yazıldı: {len(yeni)} satır, {fark} değişik, C'den ayrışan {sum(v[3] == '≠' for v in yeni.values())}")
        return 0
    print(f"=== sabit çıktı özeti: {len(yeni)} satır, {fark} fark ===")
    if fark:
        print("Farkları incele; bilinçliyse: python3 -B -X utf8 tools/altin/cikti.py --derleyici build/codegen --yenile")
    return fark != 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.TimeoutExpired) as h:
        sys.exit(f"🔴 {h}")
