"""G191 ölçümü. build/g116/dur dosyası sonraki hedefe geçişi durdurur."""
import argparse
import os
import re
import subprocess
import sys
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
    while int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) < 8388608:
        sleep(10)


def olc(ad):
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
    bas = monotonic()
    with gunluk.open("wb") as f:
        rc = subprocess.run([*komut, ad], cwd=KOK, env=ortam,
                            stdout=f, stderr=subprocess.STDOUT).returncode
    sure = monotonic() - bas
    satirlar = gunluk.read_text(encoding="utf-8", errors="replace").splitlines()
    atlama = sum(bool(ATLAMA.match(s)) for s in satirlar)
    son = next((s.strip() for s in reversed(satirlar) if s.strip()), "(çıktı yok)")
    tepe = int(rss.read_text(encoding="utf-8").splitlines()[-1])
    return f"{ad}\t{rc}\t{sure:.3f}\t{tepe}\t{atlama}\t{son.replace(chr(9), ' ')}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yenile", nargs="+", default=[])
    p.add_argument("--adet", type=int)
    a = p.parse_args()
    adlar = hedefler()
    if set(a.yenile) - set(adlar):
        p.error("Geniş takım dışında hedef")
    D.mkdir(parents=True, exist_ok=True)
    tablo = D / "sonuc.tsv"
    sonuc = {}
    if tablo.exists():
        for satir in tablo.read_text(encoding="utf-8").splitlines()[1:]:
            ad = satir.split("\t")[0]
            if ad in adlar and (D / (ad + ".log")).exists():
                sonuc[ad] = satir
    kalan = a.yenile or [k for k in adlar if k not in sonuc]
    for ad in kalan[:a.adet]:
        if (D / "dur").exists():
            break
        sonuc[ad] = olc(ad)
        ara = tablo.with_suffix(".yeni")
        ara.write_text("\n".join([BASLIK, *[sonuc[k] for k in adlar if k in sonuc]]) + "\n",
                       encoding="utf-8")
        ara.replace(tablo)
        print(len(sonuc), "/", len(adlar), sonuc[ad], flush=True)
    return int(any(s.split("\t")[1] != "0" or s.split("\t")[4] != "0" for s in sonuc.values())
               or len(sonuc) != len(adlar))


if __name__ == "__main__":
    sys.exit(main())
