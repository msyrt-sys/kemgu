"""Depo kökünde çalıştır. Örneği doğrudan okurun sayfasından al."""
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

BELGE = Path("belgeler/tur")
DERSLER = [f"{i:02}" for i in range(1, 26)]
EK = ".exe" if os.name == "nt" else ""
KEMGU = "build/kemgu" + EK


def iste(kosul, neden):
    if not kosul:
        raise ValueError(neden)


def oku(yol):
    return yol.read_text(encoding="utf-8")


def kos(*komut, rc=0):
    r = subprocess.run(komut, capture_output=True, stdin=subprocess.DEVNULL, timeout=6)
    iste(r.returncode == rc, (komut, r.returncode, r.stdout[:300], r.stderr))
    return r


def calistir(dizin, kod, beklenen):
    dizin.mkdir()
    kaynak = dizin / "ana.kem"
    kaynak.write_text(kod, encoding="utf-8", newline="")
    ir = dizin / "ana.ll"
    sonuc = kos(KEMGU, "--llvm", kaynak)
    iste(sonuc.stdout and not sonuc.stderr, (kaynak, sonuc.stderr))
    ir.write_bytes(sonuc.stdout)
    ikili = dizin / ("ana" + EK)
    kos("clang", ir, "build/kdl_runtime.o", "-lm", "-pthread", "-o", ikili)
    r = kos(ikili.resolve())
    cikti = r.stdout.replace(b"\r\n", b"\n") if EK else r.stdout
    iste(not r.stderr and cikti == (beklenen.replace(" / ", "\n") + "\n").encode(),
         ("çıktı", dizin.name, beklenen, cikti, r.stderr))
    return kaynak


def ornek(metin):
    kod, = re.findall(r"^```kem\n(.+?)^```$", metin, re.M | re.S)
    cikti, = re.findall(r"^Çıktı `([^`\n]+)`$", metin, re.M)
    return kod, cikti


def dersler(kok):
    dizin = oku(BELGE / "README.md")
    iste(re.findall(r"\]\((\d+).md\)", dizin) == DERSLER, "dizin")
    for n in DERSLER:
        m = oku(BELGE / f"{n}.md")
        iste(m.startswith(f"# {n} · ") and m.count("**Dene**") == 1, n)
        kod, cikti = ornek(m)
        calistir(kok / n, kod, cikti)
    print("25 örnek OK")


if __name__ == "__main__":
    bas = monotonic()
    with TemporaryDirectory(dir="build", prefix="tur291-") as td:
        dersler(Path(td))
    print(f"TUR291 OK {monotonic() - bas:.2f} sn")
