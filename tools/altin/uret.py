"""KEMGU korpusundan konuma göre sıralı, sabit hedefli çıktı tablosu üretir."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import subprocess

KIPLER = ("--checkdump", "--ast", "--llvm")
BASLIK = ("dosya", "kaynak_sha256", "kip", "mimari", "rc", "stdout_sha256",
          "stdout_satır", "stderr_sha256", "stderr_satır", "ilk_satırlar")
HEDEF = "arm64"
UCLU = b'target triple = "aarch64-unknown-none-elf"'


def secenekler(aciklama):
    p = argparse.ArgumentParser(description=aciklama)
    p.add_argument("--derleyici", required=True)
    p.add_argument("--is", dest="is_sayisi", type=int, default=4, help="eşzamanlı dosya sayısı (seri için 1)")
    p.add_argument("--tablo", required=True, type=Path)
    p.add_argument("korpus", nargs="+", type=Path)
    return p


def kaynaklar(yollar):
    sonuc = set()
    for yol in yollar:
        dosyalar = list(yol.rglob("*.kem")) if yol.is_dir() else [yol]
        if not dosyalar:
            raise ValueError(f"boş korpus: {yol}")
        for d in dosyalar:
            if not d.is_file() or d.suffix != ".kem":
                raise ValueError(f"eksik dosya: {d}")
            sonuc.add(d.as_posix())
    return sorted(sonuc)


def ozet(veri):
    return hashlib.sha256(veri).hexdigest()


def calistir(ikili, yol, kip):
    p = subprocess.run([ikili, kip, "--mimari", HEDEF, yol], capture_output=True,
                       stdin=subprocess.DEVNULL, timeout=60)
    cikti, hata = (v.replace(b"\r\n", b"\n") for v in (p.stdout, p.stderr))
    if p.returncode not in (0, 1) or not (cikti or hata):
        raise ValueError(f"{yol} {kip}: rc={p.returncode}, çıktı={cikti[:90]!r} hata={hata[:90]!r}")
    if kip == "--llvm" and not p.returncode and UCLU not in cikti.splitlines():
        raise ValueError(f"{yol}: hedef üçlüsü yanlış veya eksik")
    return p.returncode, cikti, hata


def satir(yol, kaynak, kip, sonuc):
    rc, cikti, hata = sonuc
    ilk = [v[:160].decode("utf-8", errors="replace") for v in (cikti, hata)]
    return [yol, kaynak, kip, HEDEF, str(rc), ozet(cikti), str(len(cikti.splitlines())),
            ozet(hata), str(len(hata.splitlines())), json.dumps(ilk, ensure_ascii=False)]


def olc(ikili, yol):
    kaynak = ozet(Path(yol).read_bytes())
    return [satir(yol, kaynak, kip, calistir(ikili, yol, kip)) for kip in KIPLER]


def dosyalari_olc(ikili, yollar, is_sayisi):
    # map yalnız girdi sırasıyla teslim eder. Aynı dosyanın üç kipi sırayla
    # çalışır. Erken farkta henüz başlamamış çağrıları iptal et.
    if is_sayisi < 1:
        raise ValueError("iş sayısı pozitif olmalı")
    if is_sayisi == 1:
        for yol in yollar:
            yield olc(ikili, yol)
        return
    havuz = ThreadPoolExecutor(max_workers=is_sayisi)
    try:
        yield from havuz.map(lambda yol: olc(ikili, yol), yollar)
    finally:
        havuz.shutdown(wait=True, cancel_futures=True)


def uret(ikili, korpus, tablo, is_sayisi=4):
    yollar = kaynaklar(korpus)
    satirlar = [s for grup in dosyalari_olc(ikili, yollar, is_sayisi) for s in grup]
    with tablo.open("w", encoding="utf-8", newline="") as f:
        yazar = csv.writer(f, delimiter="\t", lineterminator="\n")
        yazar.writerow(BASLIK)
        yazar.writerows(satirlar)
    print(f"Altın: {len(yollar)} dosya, {len(satirlar)} satır, {tablo.stat().st_size} bayt")


if __name__ == "__main__":
    a = secenekler(__doc__).parse_args()
    try:
        uret(a.derleyici, a.korpus, a.tablo, a.is_sayisi)
    except (ValueError, OSError, subprocess.TimeoutExpired) as hata:
        raise SystemExit(str(hata))
