#!/bin/sh
set -eu
exec python3 -B - "$0" "$@" <<'PY'
"""Doğrulanmış bir ağacı tek bağ değişimiyle etkinleştir."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

kaynak = Path(sys.argv[1]).resolve().parent
p = argparse.ArgumentParser(prog="kur.sh")
p.add_argument("--hedef", type=Path, required=True)
p.add_argument("--kaldir", action="store_true")
a = p.parse_args(sys.argv[2:])
hedef = a.hedef.expanduser().absolute()
giris = hedef / "kemgu"


def dosyalar(kok):
    liste = kok / "SHA256SUMS"
    if liste.is_symlink():
        sys.exit("Özet listesi bağ olamaz.")
    veri = liste.read_bytes()
    sonuc = {"SHA256SUMS": hashlib.sha256(veri).hexdigest()}
    for satir in veri.decode().splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  ([^\\]+)", satir)
        if not m or m[2] in sonuc or {"", ".", ".."} & set(m[2].split("/")):
            sys.exit("Geçersiz özet listesi.")
        sonuc[m[2]] = m[1]
    if not {"kemgu", "bin/kemgu", "SURUM", "runtime/kdl_runtime.o", "kur.sh"} <= sonuc.keys():
        sys.exit("Eksik paket.")
    for ad, ozet in sonuc.items():
        yol = kok / ad
        if (not yol.is_file() or yol.resolve() != kok.resolve() / ad
                or hashlib.sha256(yol.read_bytes()).hexdigest() != ozet):
            sys.exit(f"Sağlama hatası: {ad}")
    return sonuc


def mevcut():
    if not giris.is_symlink():
        if giris.exists():
            sys.exit("Hedefte kullanıcı dosyası var.")
        return None, {}, False
    m = re.fullmatch(r"(\.kemgu-([0-9a-f]{64})(-y)?)/kemgu", os.readlink(giris))
    if not m or (hedef / m[1]).is_symlink():
        sys.exit("Yabancı kurulum bağı.")
    eski = hedef / m[1]
    kayit = dosyalar(eski)
    if kayit["SHA256SUMS"] != m[2]:
        sys.exit("Kurulu özet listesi değişmiş.")
    return eski, kayit, bool(m[3])


def kur(olusturdu):
    eski, kayit, sahip = mevcut()
    if a.kaldir:
        if not eski:
            sys.exit("Kurulum bulunamadı.")
        giris.unlink()
    else:
        liste = dosyalar(kaynak)
        ad = ".kemgu-" + liste["SHA256SUMS"] + ("-y" if sahip or olusturdu else "")
        yeni = hedef / ad
        if eski == yeni:
            return
        if yeni.is_symlink() or (yeni.exists() and dosyalar(yeni) != liste):
            sys.exit("Sürüm dizini dolu.")
        with tempfile.TemporaryDirectory(dir=hedef, prefix=".kur-") as td:
            ara = Path(td) / "paket"
            for yol in liste:
                cikti = ara / yol
                cikti.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(kaynak / yol, cikti)
                cikti.chmod(0o755 if yol in ("kemgu", "bin/kemgu", "kur.sh") else 0o644)
            if dosyalar(ara) != liste:
                sys.exit("Kopyalama sırasında paket değişti.")
            bag = Path(td) / "kemgu"
            bag.symlink_to(ad + "/kemgu")
            # Önceki deneme iki atomik taşımanın arasında durmuş olabilir.
            if not yeni.exists():
                ara.rename(yeni)
            bag.replace(giris)
    if eski:
        # Yalnız doğrulanan üyeleri ve onların boş kalan dizinlerini kaldır.
        for yol in kayit:
            (eski / yol).unlink()
        dizinler = {ust for yol in kayit for ust in Path(yol).parents}
        for dizin in sorted(dizinler, key=lambda d: len(d.parts), reverse=True):
            if not any((eski / dizin).iterdir()):
                (eski / dizin).rmdir()
    if a.kaldir and sahip and not any(hedef.iterdir()):
        hedef.rmdir()


try:
    if hedef.is_symlink():
        sys.exit("Hedef simgesel bağ olamaz.")
    yeni_hedef = not hedef.exists()
    if not a.kaldir:
        hedef.mkdir(parents=True, exist_ok=True)
    fd = os.open(hedef, os.O_DIRECTORY | os.O_NOFOLLOW)
    fcntl.flock(fd, fcntl.LOCK_EX)
    kur(yeni_hedef)
except OSError as hata:
    sys.exit(str(hata))
PY
