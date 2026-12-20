"""Dalga 70. Her örnek kendi geçici dizininde iki derleyici ile çalışır."""
import hashlib
from pathlib import Path
import random
import subprocess
import sys
import tempfile

KOK = Path(__file__).resolve().parents[3]
D = Path(__file__).resolve().parent


def kos(*args, **kw):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, timeout=360, **kw).stdout


def java(ad, veri):
    return kos("java", D / "Kahin.java", ad, input=veri)


def keccak():
    r = random.Random(202)
    girdiler = [b"", b"abc", bytes([163])*200]
    girdiler += [r.randbytes(r.randrange(1025)) for _ in range(200)]
    jdk = java("keccak", b"".join(len(g).to_bytes(2, "big")+g for g in girdiler[3:]))
    assert jdk == b"".join(hashlib.sha3_256(g).digest() for g in girdiler[3:])
    for g in girdiler:
        yield (len(g).to_bytes(2, "little") + g + hashlib.sha3_256(g).digest()
               + hashlib.sha3_512(g).digest() + hashlib.shake_128(g).digest(256)
               + hashlib.shake_256(g).digest(256))


def dene(ad, uret):
    with tempfile.TemporaryDirectory(prefix="d70-", dir=KOK/"build") as td:
        p = Path(td)
        veri = list(uret())
        (p/"vektor").write_text(b"".join(veri).hex(), encoding="ascii")
        kaynak = D / (ad+".kem")
        cikti = []
        for der in ["kemgu", "codegen"]:
            yol = KOK/"build"/der
            kontrol = kos(yol, "--check", kaynak)
            if der == "codegen" and kontrol.strip() != b"OK":
                raise ValueError(kontrol)
            ir = kos(yol, "--llvm", kaynak)
            kos("clang", "-O2", "-Wno-override-module", "-x", "ir", "-", "-x", "none",
                KOK/"build/kdl_runtime.o", KOK/"build/kdl_runtime_mmio.o",
                "-o", p/der, input=ir)
            cikti.append(kos(p/der, cwd=p))
        assert cikti[0] == cikti[1]
        print(f"{ad} {len(veri)} örnek C/self geçti", flush=True)


if __name__ == "__main__":
    deney = {"keccak": keccak}
    for ad in sys.argv[1:] or deney:
        dene(ad, deney[ad])
