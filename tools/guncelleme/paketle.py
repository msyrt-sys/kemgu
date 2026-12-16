#!/usr/bin/env python3
"""Çekirdek ve kullanıcı ELF'lerinden imzalı KEMUPD2 paketi üret."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import struct

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


MIMARILER = {"x86_64": 62, "aarch64": 183}
AZAMI = 16 * 1024 * 1024 - 4096
ELF_ADI = re.compile(r"[A-Z0-9_-]{1,8}\.ELF\Z")


def paketle(anahtar, mimari, surum, cekirdek, uygulamalar, cikti):
    if not 2 <= surum < 2**63:
        raise ValueError("Sürüm 2 ile 2⁶³−1 arasında olmalı")
    if len(uygulamalar) > 15:
        raise ValueError("En çok 15 kullanıcı ELF'i verilebilir")
    makine = MIMARILER[mimari]
    yollar = [("CEKIRDEK.ELF", cekirdek)]
    yollar.extend(sorted((yol.name.upper(), yol) for yol in uygulamalar))
    kalan = AZAMI - 4 - 52 * len(yollar)
    tablo = bytearray(struct.pack("<I", len(yollar)))
    dosyalar = []
    adlar = set()
    for ad, yol in yollar:
        if ad in adlar or not ELF_ADI.fullmatch(ad):
            raise ValueError(f"Geçersiz veya yinelenen ELF adı {ad}")
        adlar.add(ad)
        if not yol.is_file():
            raise ValueError(f"ELF girdisi normal dosya olmalı ({yol})")
        with yol.open("rb") as f:
            veri = f.read(kalan + 1)
        if len(veri) > kalan:
            raise ValueError("Toplam paket boyutu sınırı aşıldı")
        if (len(veri) < 64 or veri[:7] != b"\x7fELF\x02\x01\x01"
                or struct.unpack_from("<H", veri, 18)[0] != makine):
            raise ValueError(f"{yol} hedef mimariye ait little-endian ELF64 olmalı")
        tablo.extend(struct.pack("<16sI32s", ad.encode("ascii"), len(veri), sha256(veri).digest()))
        dosyalar.append(veri)
        kalan -= len(veri)

    icerik = b"".join([tablo, *dosyalar])
    baslik = struct.pack("<8sHHIQQ32s", b"KEMUPD2\0", 1, makine, 0, surum,
                         len(icerik), sha256(icerik).digest())
    with anahtar.open("rb") as f:
        imza = Ed25519PrivateKey.from_private_bytes(f.read(33)).sign(baslik)
    with cikti.open("xb") as f:
        f.write(baslik + imza)
        f.write(icerik)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--anahtar", type=Path, required=True)
    p.add_argument("--mimari", choices=MIMARILER, required=True)
    p.add_argument("--surum", type=int, required=True)
    p.add_argument("--cekirdek", type=Path, required=True)
    p.add_argument("--uygulama", type=Path, action="append", default=[])
    p.add_argument("cikti", type=Path)
    a = p.parse_args()
    try:
        paketle(a.anahtar, a.mimari, a.surum, a.cekirdek, a.uygulama, a.cikti)
    except (OSError, ValueError) as hata:
        p.exit(2, f"HATA {hata}\n")


if __name__ == "__main__":
    main()
