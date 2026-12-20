"""Dalga 44 mutasyon envanterini, örnek ekranları ve izinli kapsamı denetle."""

import argparse
from pathlib import Path
import re
import struct
from dalga42_envanter import surucu_tarifleri

from dalga43_envanter import KOK, kapsam

BELGE = KOK / "docs/drivers/codex44_mutasyon.md"
EKRANLAR = KOK / "docs/drivers/dalga44_ekranlar"
KAPI = KOK / "tests/drivers/Makefile.drivers"
GÖRSEL = {"03", "06", "07", "08", "09", "11", "13", "ek02", "ek04"}
SATIR = re.compile(r"^\| (\d+|Ek \d+) \|")


def denetle(envanter, yerel):
    hedefler = set(re.findall(r"^([\w.-]+):", surucu_tarifleri(KAPI), re.M))
    sira = []
    for satir in envanter.read_text().splitlines():
        if not SATIR.match(satir):
            continue
        no, kapi, mutasyon, olcum, gunluk = (x.strip() for x in satir.split("|")[1:-1])
        sira.append(no)
        if kapi.strip("`") not in hedefler or not mutasyon or not olcum:
            raise ValueError(f"{no}. bölümde kapı veya ölçüm eksik")
        dosyalar = re.findall(r"`([\w.-]+\.log)`", gunluk)
        if not dosyalar:
            raise ValueError(f"{no}. bölümde ham günlük eksik")
        if yerel and any(not (p.is_file() and p.stat().st_size)
                         for p in (KOK / "build/dalga44" / ad for ad in dosyalar)):
            raise ValueError(f"{no}. bölümün ham günlükleri bulunamadı ({gunluk})")
    beklenen = [str(i) for i in range(1, 19)] + [f"Ek {i}" for i in range(1, 5)]
    if sira != beklenen:
        raise ValueError(f"1–18 veya ek havuz mutasyon sırası eksik veya farklı ({sira})")
    ekranlar = list(EKRANLAR.glob("*.png"))
    if len(ekranlar) != len(GÖRSEL) or {p.stem.split("_", 1)[0] for p in ekranlar} != GÖRSEL:
        raise ValueError("Bölüm ekranlarının dosya adları veya sayısı uyuşmuyor")
    for p in ekranlar:
        with p.open("rb") as dosya:
            h = dosya.read(24)
        if h[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" or not all(struct.unpack(">II", h[16:])):
            raise ValueError(f"PNG başlığı geçersiz ({p.name})")
    print(f"Dalga 44 envanteri {len(sira)} mutasyon, {len(ekranlar)} PNG ve {kapsam()} kapsam yolu")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--envanter", type=Path, default=BELGE)
    ap.add_argument("--yerel", action="store_true")
    a = ap.parse_args()
    try:
        denetle(a.envanter, a.yerel)
    except ValueError as hata:
        raise SystemExit(str(hata))
