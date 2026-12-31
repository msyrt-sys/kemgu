"""Linux dil ve iki konuklu sistem arşivlerini tek izin listesinden üret."""
import argparse
import gzip
import hashlib
import io
import os
from pathlib import Path
import platform
import re
import tarfile
import tempfile

from derle import KOK, derle
from tarama import tara
from vsix import vsix

LISTE = KOK / "tools/surum/icerik.tsv"


def icerik(liste, dizin, surum):
    paketler = {"dil": {}, "os": {}}
    for satir in liste.read_text(encoding="utf-8").splitlines():
        tur, kip, ad, kaynak = satir.split("\t")
        paket = paketler[tur]
        if ad in paket or Path(ad).is_absolute() or set(ad.split("/")) & {"", ".", ".."}:
            raise ValueError(f"Geçersiz veya yinelenmiş yol: {ad}")
        if kaynak == "@surum":
            veri = (surum + "\n").encode()
        elif kaynak == "@vsix":
            veri = vsix()
        elif kaynak == "@ozet":
            veri = b""
        else:
            yol = (dizin if kaynak.startswith("build/") else KOK) / kaynak.removeprefix("@ilk:")
            if yol.is_symlink() or not yol.is_file() or not yol.stat().st_size:
                raise ValueError(f"Eksik veya geçersiz paket girdisi: {kaynak}")
            veri = yol.read_bytes()
            if kaynak.startswith("@ilk:"):
                veri = re.findall(rb"^```kemgu\n(.*?)^```$", veri, re.M | re.S)[0]
        paket[ad] = (int(kip, 8), veri)
    for paket in paketler.values():
        if paket["SHA256SUMS"][1] or paket["SURUM"][1] != (surum + "\n").encode():
            raise ValueError("Sürüm veya özet tanımı yanlış")
        toplam = "".join(f"{hashlib.sha256(veri).hexdigest()}  {ad}\n"
                         for ad, (_, veri) in sorted(paket.items()) if ad != "SHA256SUMS")
        paket["SHA256SUMS"] = (0o644, toplam.encode())
    return paketler


def arsiv(yol, kok, paket):
    with yol.open("wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for ad, (kip, veri) in sorted(paket.items()):
                bilgi = tarfile.TarInfo(f"{kok}/{ad}")
                tara(bilgi.name, veri)
                bilgi.mode = kip
                bilgi.size = len(veri)
                tar.addfile(bilgi, io.BytesIO(veri))


def paketle(surum, cikti):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9]+)?", surum):
        raise ValueError("Geçersiz sürüm")
    adlar = {"dil": f"kemgu-{surum}-{platform.machine()}-linux", "os": f"kemgu-os-{surum}"}
    (KOK / "build").mkdir(exist_ok=True)
    cikti.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="surum-") as td, \
            tempfile.TemporaryDirectory(dir=cikti) as ara:
        derle(Path(td))
        for tur, paket in icerik(LISTE, Path(td), surum).items():
            kok = adlar[tur]
            arsiv(Path(ara) / (kok + ".tar.gz"), kok, paket)
        for kok in adlar.values():
            ad = kok + ".tar.gz"
            os.replace(Path(ara) / ad, cikti / ad)
            print(cikti / ad)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--surum", required=True)
    p.add_argument("--cikti", type=Path, required=True)
    a = p.parse_args()
    paketle(a.surum, a.cikti)
