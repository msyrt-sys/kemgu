"""Mevcut tip testlerinin çağırmadığı imzalar için davranış denetimleri."""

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


if __name__ == "__main__":
    for yol in sorted(Path("tests/stdlib/ek").glob("*.kem")):
        dene(yol)
