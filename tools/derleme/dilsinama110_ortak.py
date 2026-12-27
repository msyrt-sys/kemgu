"""Dalga 110'un konak kapıları. Her çağrı için ayrı geçici dizin kullanılır."""

import os
import shutil
import subprocess
from pathlib import Path

EK = ".exe" if os.name == "nt" else ""
DER = shutil.which("build/kemgu") or "build/kemgu" + EK
RT = "build/kdl_runtime.o"
SINIR = Path.home() / "sinirli.sh"


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def kos(komut, program=False, sure=60, beklenen=0):
    if program and SINIR.is_file():
        komut = [SINIR, *komut]
    p = subprocess.run(komut, capture_output=True, check=False, timeout=sure)
    if p.returncode != beklenen:
        raise RuntimeError(
            f"{komut[:3]} çıkış {p.returncode}\n"
            + (p.stderr + p.stdout).decode("utf-8", "replace")[:2000]
        )
    return p.stdout.replace(b"\r\n", b"\n")


def derle(klasor, kaynak, ad="ana"):
    kem = klasor / (ad + ".kem")
    kem.write_text(kaynak, encoding="utf-8")
    kos([DER, "--check", kem])
    ll = kem.with_suffix(".ll")
    ll.write_bytes(kos([DER, "--llvm", kem]))
    exe = klasor / (ad + EK)
    kos(["clang", "-O2", ll, RT, "-lm", "-lpthread", "-o", exe])
    return exe


def karsilastir(ad, sonuc, beklenen):
    if sonuc != beklenen:
        i = next(
            (i for i, (a, b) in enumerate(zip(sonuc, beklenen)) if a != b),
            min(len(sonuc), len(beklenen)),
        )
        raise ValueError(
            f"{ad} bayt {i}, ölçülen {sonuc[i : i + 70]!r}, beklenen {beklenen[i : i + 70]!r}"
        )
