"""Güncel LLVM çıktısı için bağlanmış programı doğrulayıp yeniden kullan."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from bicim import KOK

RUNTIME = KOK / "build/kdl_runtime.o"
BAYRAKLAR = ["-O0", "-fuse-ld=lld"]


def anahtar(ir):
    # LLVM her çağrıda yeniden üretilir. Derleyici girdilerinin kısa yollarına,
    # önceki bağımlılık listesine veya kaynağın zaman damgasına güvenme.
    ozet = sha256(repr(BAYRAKLAR).encode())
    for ad in ("clang", "ld.lld"):
        yol = shutil.which(ad)
        if not yol:
            raise ValueError(f"{ad} bulunamadı")
        durum = os.stat(yol)
        ozet.update(repr((yol, durum.st_ino, durum.st_size, durum.st_mtime_ns)).encode())
    for dosya in (ir, RUNTIME):
        ozet.update(sha256(dosya.read_bytes()).digest())
    return ozet.digest()


def bagla(ir, hedef, kayit=None):
    if kayit:
        kimlik = anahtar(ir)
        try:
            kaydedilen = kayit.read_bytes()
        except FileNotFoundError:
            kaydedilen = b""
        govde = kaydedilen[64:]
        if govde and kaydedilen[:64] == kimlik + sha256(govde).digest():
            hedef.write_bytes(govde)
            hedef.chmod(0o755)
            return
    subprocess.run(["clang", *BAYRAKLAR, ir, RUNTIME, "-o", hedef], check=True)
    if kayit:
        # İki koşum aynı anda bitse bile okuyucu yarım program görmez.
        govde = hedef.read_bytes()
        with tempfile.TemporaryDirectory(dir=kayit.parent) as td:
            yeni = Path(td) / "kayit"
            yeni.write_bytes(kimlik + sha256(govde).digest() + govde)
            os.replace(yeni, kayit)
