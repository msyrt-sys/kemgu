"""G191 ölçümü. build/g116/dur dosyası sonraki hedefe geçişi durdurur."""
import argparse
import os
import re
import subprocess
import sys
from graphlib import TopologicalSorter
from pathlib import Path
from time import monotonic, sleep

from genis109 import ATLAMA, KOK, MK, make_programi

sys.path.insert(0, str(KOK / "tools/kapi"))
from kayit_denetimi import dalga, genis_hedefleri
from make_tarifleri import tarifleri_oku

D = KOK / "build/g116"
BASLIK = "hedef\trc\tsaniye\ttepe_KiB\tatlama\tson_satır"


def hedefler():
    kok = tarifleri_oku(KOK)
    surucu = tarifleri_oku(KOK, "Makefile", MK)
    adlar = genis_hedefleri(kok, surucu)
    if len(adlar) < 311:
        raise ValueError("Geniş takım eksik")
    return sorted(adlar, key=lambda k: (not dalga(k), k))


def bellek():
    while int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) < 10485760:
        sleep(10)


# Sadece bu süreçte rc=0 ve atlama=0 ile sonuçlanan önkoşullar paylaşılır.
# Önceki TSV, başka commit veya yarım ölçüm ortak kanıt olamaz.
PAYLAS = {"dalga43-kapilari", "dalga43-kilavuz", "dalga62-qemu",
          "calistir_bm_x86_rtc_stres", "dalga60-envanter", "dalga61-envanter",
          "dalga62-konak", "dalga63-konak"}


def plan(adlar):
    eski = os.environ.get("KEMGU_TARIF_EK", "")
    try:
        os.environ["KEMGU_TARIF_EK"] = eski+" D84_BIRLIKTE=1"
        t = tarifleri_oku(KOK, "Makefile", MK)
    finally:
        os.environ["KEMGU_TARIF_EK"] = eski
    # Yeni bir önkoşulu kendi başına ölçmüyorsak make yine çalıştırır.
    secim = set(adlar)
    once = {ad: [k for k in t[ad].onkosullar if k in secim] if ad in PAYLAS else []
            for ad in adlar}
    if {"dalga53-arm", "dalga56-arm"} <= secim:
        # --ir ortak korpusu bitirdikten sonra ek denetimleri başlatır.
        once["dalga53-arm"] = ["dalga56-arm"]
    return {ad: once[ad] for ad in TopologicalSorter(once).static_order()}


def paylasilan(ad, once, yesil):
    ortak = [k for k in once if k in yesil]
    if ad == "dalga53-arm" and "dalga56-arm" in ortak:
        return ortak, ["_dalga53-arm-ilk"]
    ek = []
    if ad in PAYLAS:
        ek.append("D84_BIRLIKTE=1")
        for on in ortak:
            ek.extend(["-o", on])
    return ortak, [*ek, ad]


def olc(ad, once, yesil):
    bellek()
    gunluk = D / (ad + ".log")
    rss = D / (ad + ".rss")
    ortam = dict(os.environ, KEMGU_ELF_ONBELLEK="1", UEFI_ACILIS_ISCISI="1",
                 PYTHONDONTWRITEBYTECODE="1", SINIR="2G")
    for anahtar in ("MAKEFLAGS", "GNUMAKEFLAGS", "MFLAGS", "MAKELEVEL", "MAKEOVERRIDES"):
        ortam.pop(anahtar, None)
    komut = ["/usr/bin/time", "-o", rss, "-f", "%M", make_programi(), "-j1", "--no-print-directory"]
    if dalga(ad):
        komut.extend(["-f", "Makefile", "-f", MK])
    ortak, hedef = paylasilan(ad, once, yesil)
    bas = monotonic()
    with gunluk.open("wb") as f:
        rc = subprocess.run([*komut, *hedef], cwd=KOK, env=ortam,
                            stdout=f, stderr=subprocess.STDOUT).returncode
    sure = monotonic() - bas
    satirlar = gunluk.read_text(encoding="utf-8", errors="replace").splitlines()
    atlama = sum(bool(ATLAMA.match(s)) for s in satirlar)
    son = next((s.strip() for s in reversed(satirlar) if s.strip()), "(çıktı yok)")
    if ortak:
        son = "Ortak önkoşullar " + ", ".join(ortak) + " / " + son
    tepe = int(rss.read_text(encoding="utf-8").splitlines()[-1])
    return f"{ad}\t{rc}\t{sure:.3f}\t{tepe}\t{atlama}\t{son.replace(chr(9), ' ')}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yenile", nargs="+", default=[])
    p.add_argument("--adet", type=int)
    p.add_argument("--plan", action="store_true", help="Ortak önkoşulları koşmadan göster")
    a = p.parse_args()
    adlar = hedefler()
    if set(a.yenile) - set(adlar):
        p.error("Geniş takım dışında hedef")
    if a.plan:
        for ad, on in plan(a.yenile or adlar).items():
            if on:
                print(ad, *on, sep="\t")
        return 0
    D.mkdir(parents=True, exist_ok=True)
    tablo = D / "sonuc.tsv"
    sonuc = {}
    if tablo.exists():
        for satir in tablo.read_text(encoding="utf-8").splitlines()[1:]:
            ad = satir.split("\t")[0]
            if ad in adlar and (D / (ad + ".log")).exists():
                sonuc[ad] = satir
    kalan = a.yenile or [k for k in adlar if k not in sonuc]
    yesil = set()
    for ad, on in plan(kalan[:a.adet]).items():
        if (D / "dur").exists():
            break
        sonuc[ad] = olc(ad, on, yesil)
        alan = sonuc[ad].split("\t")
        if alan[1] == alan[4] == "0":
            yesil.add(ad)
        ara = tablo.with_suffix(".yeni")
        ara.write_text("\n".join([BASLIK, *[sonuc[k] for k in adlar if k in sonuc]]) + "\n",
                       encoding="utf-8")
        ara.replace(tablo)
        print(len(sonuc), "/", len(adlar), sonuc[ad], flush=True)
    return int(any(s.split("\t")[1] != "0" or s.split("\t")[4] != "0" for s in sonuc.values())
               or len(sonuc) != len(adlar))


if __name__ == "__main__":
    sys.exit(main())
