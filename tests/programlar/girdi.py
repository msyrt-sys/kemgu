"""Aynı metni dört giriş yolundan geçir, bozuk çerçeveleri ayrıca dene."""
from pathlib import Path
import os
import subprocess as sp
import tempfile
from dinle import cerceve
from kahin import ornekler


def dene(ikili, ad):
    with tempfile.TemporaryDirectory(dir="build") as td:
        def kos(*arg, veri=b""):
            r = sp.run([ikili, *arg], cwd=td, input=veri, stdout=sp.PIPE, timeout=10)
            cikti = r.stdout
            if os.name == "nt" and arg != ("--akis",):
                cikti = cikti.replace(b"\r\n", b"\n")
            return r.returncode, cikti

        if ad == "http":
            s = "GET /eksik HTTP/1.0\r\n\r\n"
        else:
            s, _ = next(ornekler(ad, 1))
        ham = s.encode()
        (Path(td) / "girdi.txt").write_bytes(ham)
        kod, satir = kos("--dosya", "girdi.txt")
        if kod or not satir.endswith(b"\n"):
            raise ValueError((ad, "dosya okuma"))
        if kos(s) != (kod, satir) or kos("--dosya", "-", veri=ham) != (kod, satir):
            raise ValueError((ad, "girdi yolları"))
        kod, yanit = kos("--akis", veri=cerceve(ham))
        if kod or yanit != b"0 " + cerceve(satir[:-1]):
            raise ValueError((ad, "çerçeveli yanıt"))
        for bozuk in [b"3\na", b"x\n", b"1\n\0", b"1\n\xff", b"2\n\xc3\x30"]:
            if kos("--akis", veri=bozuk) != (2, b""):
                raise ValueError((ad, bozuk))
