"""Kapı başına wait4 toplamını, alt araçları ve tekrarlanan çekirdek IR'larını dök."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys


def siralama(gunluk):
    rapor = gunluk.read_text(encoding="utf-8").rsplit("=== ZAMAN RAPORU:", 1)[-1]
    return re.findall(r"^ +.*? sn  % *[\d.]+  (calistir_\w+)", rapor, re.M)


def oku(dizinler):
    kayitlar = defaultdict(list)
    for dizin in dizinler:
        for yol in dizin.glob("calistir_*.json"):
            satir = json.loads(yol.read_bytes())
            kayitlar[satir["kapi"]].append(satir)
    return kayitlar


def dokum(kayitlar, kapilar):
    # Sıralama rapordaki kapı sırasıdır. Tekrar sayısını paralel işlerin bitiş sırası etkilemez.
    gorulen = set()
    yield "sira kapi rc cpu_sn duvar_sn kaynak_sn ir_sn clang_sn bag_sn imaj_sn qemu_sn denetim_sn cekirdek tekrar_ir qemu_adet".split()
    for sira, kapi in enumerate(kapilar, 1):
        satirlar = kayitlar.get(kapi)
        if not satirlar:
            continue
        cpu = sum(s["cpu"] for s in satirlar)
        duvar = max(s["son"] for s in satirlar) - min(s["bas"] for s in satirlar)
        rc = next((s["rc"] for s in satirlar if s["rc"]), 0)
        sure = Counter()
        derleme = tekrar = konuk = 0
        for s in satirlar:
            for tur, ad, ozet, arg, saniye, _ in s["alt"]:
                if tur != "denetim":
                    sure[tur] += saniye
                if tur == "qemu" and not {"-version", "--version", "-help", "--help"}.intersection(arg.split()):
                    konuk += 1
                # Önbellek kapısındaki küçük asm sınaması da cekirdek.ll adını kullanır.
                # Süresi clang toplamında kalır ama bu bir konuk çekirdeği değildir.
                if kapi == "calistir_cekirdek_onbellek" and "/deney/cekirdek.ll " in arg:
                    continue
                if ozet and re.search(r"(?:^|/)(?:k|cekirdek|kem_os|kem_os_x86)\.ll(?: |$)", arg):
                    derleme += 1
                    tekrar += ozet in gorulen
                    gorulen.add(ozet)
        # Kapsayıcı bash/python'ın beklediği çocuklar toplamda zaten var.
        kalan = cpu - sum(sure.values())
        if kalan < -0.001:
            raise ValueError(f"{kapi} alt süreç CPU toplamı tarifi aşıyor")
        olcum = [cpu, duvar, *(sure[t] for t in ("kaynak", "ir", "clang", "bag", "imaj", "qemu")), kalan]
        yield [sira, kapi, rc, *(f"{s:.3f}" for s in olcum), derleme, tekrar, konuk]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gunluk", type=Path)
    p.add_argument("dizin", type=Path, nargs="+")
    p.add_argument("--adet", type=int, default=40)
    a = p.parse_args()
    kapilar = siralama(a.gunluk)[:a.adet]
    if len(set(kapilar)) != a.adet:
        p.error("Zaman raporu eksik veya kapı tekrarlı")
    kayitlar = oku(a.dizin)
    eksik = set(kapilar) - kayitlar.keys()
    if eksik:
        p.error(f"Ölçülmeyen kapılar {sorted(eksik)}")
    csv.writer(sys.stdout, delimiter="\t", lineterminator="\n").writerows(dokum(kayitlar, kapilar))
