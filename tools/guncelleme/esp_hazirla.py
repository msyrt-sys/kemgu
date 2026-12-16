#!/usr/bin/env python3
"""x86_64 ESP çekirdek yuvalarını yeni bir konak dizininde hazırla."""

import argparse
from pathlib import Path
import shutil
import struct
import zlib

from paketle import AZAMI, ELF_ADI, MIMARILER


def kayit(surum, boy):
    veri = bytearray(512)
    struct.pack_into("<8sQIII", veri, 0, b"KEMAB41", surum, boy, 0, 2)
    struct.pack_into("<I", veri, 508, zlib.crc32(veri[:508]))
    return veri


def kapasite(n):
    if not 64 <= n <= AZAMI:
        raise ValueError("Geçersiz ayırma boyutu")
    return (n + 511) // 512 * 512


def hazirla(cikti, efi, cekirdek, ayar, surum, ayrilan, yerler):
    if not 1 <= surum < 2**63:
        raise ValueError("Geçersiz başlangıç sürümü")
    ayrilan = kapasite(ayrilan)
    with cekirdek.open("rb") as f:
        elf = f.read(ayrilan + 1)
    if (not 64 <= len(elf) <= ayrilan or elf[:7] != b"\x7fELF\x02\x01\x01"
            or struct.unpack_from("<H", elf, 18)[0] != MIMARILER["x86_64"]):
        raise ValueError("Çekirdek ayrılan alana sığan bir x86_64 ELF64 olmalı")
    with efi.open("rb") as f:
        yukleyici = f.read(1024*1024 + 1)
    if not yukleyici.startswith(b"MZ") or len(yukleyici) > 1024*1024:
        raise ValueError("UEFI yükleyicisi geçersiz")
    ds = {}
    for secenek in yerler:
        ad, ayrac, boy = secenek.partition(":")
        ad = ad.upper()
        if not ayrac or not ELF_ADI.fullmatch(ad) or ad in ds or ad == "CEKIRDEK.ELF":
            raise ValueError(f"Geçersiz veya yinelenen uygulama alanı {secenek}")
        ds[ad] = kapasite(int(boy))
    if len(ds) > 15 or ayrilan + sum(ds.values()) > AZAMI:
        raise ValueError("Bir yuvanın ayrılan çekirdek ve uygulama alanı 16 MiB sınırını aşıyor")

    satirlar = [] if ayar is None else ayar.read_text(encoding="utf-8").splitlines()
    satirlar = [s for s in satirlar if not s.startswith("cekirdek_yuvasi=")]
    metin = ("\n".join([*satirlar, "cekirdek_yuvasi=otomatik"]) + "\n").encode("utf-8")
    if len(metin) > 256 or b"\0" in metin:
        raise ValueError("AYAR.TXT en çok 256 bayt olabilir ve NUL içeremez")

    cikti.mkdir()
    try:
        kemgu = cikti / "EFI" / "KEMGU"
        kemgu.mkdir(parents=True)
        boot = cikti / "EFI" / "BOOT"
        boot.mkdir()
        (boot / "BOOTX64.EFI").write_bytes(yukleyici)
        (kemgu / "KEMGU.EFI").write_bytes(yukleyici)
        (kemgu / "AYAR.TXT").write_bytes(metin)
        for yuva in ("A", "B"):
            (kemgu / f"KERN-{yuva}.ELF").write_bytes(elf.ljust(ayrilan, b"\0"))
            (kemgu / f"YUVA-{yuva}.DAT").write_bytes(kayit(surum, len(elf)))
            dizin = kemgu / yuva
            dizin.mkdir()
            for ad, boy in ds.items():
                (dizin / ad).write_bytes(bytes(boy))
    except OSError:
        shutil.rmtree(cikti)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--efi", required=True, type=Path)
    p.add_argument("--cekirdek", required=True, type=Path)
    p.add_argument("--ayar", type=Path)
    p.add_argument("--surum", type=int, default=1)
    p.add_argument("--kapasite", type=int, default=4 * 1024 * 1024)
    p.add_argument("--yer", action="append", default=[], metavar="AD.ELF:BAYT")
    p.add_argument("cikti", type=Path)
    a = p.parse_args()
    try:
        hazirla(a.cikti,a.efi,a.cekirdek,a.ayar,a.surum,a.kapasite,a.yer)
    except (OSError, ValueError) as hata:
        p.exit(2, f"HATA {hata}\n")


if __name__ == "__main__":
    main()
