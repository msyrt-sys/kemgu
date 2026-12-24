"""Mevcut tip testlerinin çağırmadığı imzalar için davranış denetimleri."""

import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import socket
import tempfile

from ortak import derle, kos, kutuphane, oku


def yanitla(s):
    bag, _ = s.accept()
    with bag:
        bag.settimeout(5)
        if bag.recv(1) != b"X":
            raise ValueError("İstemci X göndermedi")
        bag.sendall(b"Y")


def dene(yol):
    kaynak = kutuphane(yol.stem) + "\n" + oku(yol)
    with tempfile.TemporaryDirectory(dir="build") as td:
        if yol.stem == "ag":
            with socket.socket() as s, ThreadPoolExecutor(1) as havuz:
                s.bind(("127.0.0.1", 0))
                s.settimeout(8)
                s.listen()
                ikili = derle(Path(td), kaynak.replace("PORT90", str(s.getsockname()[1])))
                gorev = havuz.submit(yanitla, s)
                kos(ikili)
                gorev.result()
        else:
            kos(derle(Path(td), kaynak))
    print("Ek sözleşme geçti", yol.stem, flush=True)


def kitap_kaynaklari():
    for yol in sorted(Path("tests/stdlib/ek").glob("*.kem")):
        yield yol, kutuphane(yol.stem) + "\n" + oku(yol).replace("PORT90", "12345")
    for ad, yol in [("metin", "tests/stdlib/omur.kem"), ("kripto", "tests/stdlib/kripto.kem")]:
        yield yol, kutuphane(ad) + "\n" + oku(yol)
    for yol in sorted(Path("test/ornekler").glob("*90.kem")):
        yield yol, oku(yol)


def kitap():
    # Hızlı kitap kapısı dış kâhin paketlerini ve ağ erişimini gerektirmez.
    with tempfile.TemporaryDirectory(dir="build") as td:
        kaynak = Path(td) / "ornek.kem"
        for yol, kod in kitap_kaynaklari():
            kaynak.write_text(kod, encoding="utf-8")
            sonuc = subprocess.run(
                ["build/kemgu", "--llvm", kaynak], stdout=subprocess.DEVNULL, timeout=30
            )
            if sonuc.returncode:
                raise ValueError(f"Kitap için derlenemedi {yol}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kitap", action="store_true")
    if p.parse_args().kitap:
        kitap()
    else:
        for yol in sorted(Path("tests/stdlib/ek").glob("*.kem")):
            dene(yol)
