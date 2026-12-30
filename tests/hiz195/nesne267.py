"""Konak deneylerinde yalnız LLVM IR -> nesne adımını paylaş."""
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time


@cache
def arac():
    # Dağıtımın küçük clang sürücüsü kod üretimini iki ortak kitaplığa bırakabilir.
    if not shutil.which("ldd") or not shutil.which("clang"):
        return None
    clang = Path(shutil.which("clang")).resolve()
    p = subprocess.run(["ldd", clang], capture_output=True, encoding="utf-8",
                       env=dict(os.environ, LC_ALL="C"), timeout=5)
    if p.returncode or "not found" in p.stdout:
        return None
    yollar = [clang, Path(__file__)]
    yollar.extend(Path(yol) for yol in re.findall(r"=> (/[^\n]+?) \(0x", p.stdout))
    return [(str(yol), sha256(yol.read_bytes()).hexdigest()) for yol in yollar]


def anahtar(kimlik, bayrak, ad, veri):
    # FILE simgesi geçici dizini değil, IR dosyasının adını taşır.
    baslik = json.dumps([kimlik, bayrak, ad]).encode("ascii")
    return sha256(baslik + sha256(veri).digest()).digest()


def nesne(depo, ll, bayrak, son):
    veri = ll.read_bytes()
    kucuk = veri.lower()
    if any(iz in kucuk for iz in (b".incbin", b".include", b"!difile")):
        return ll
    kod = anahtar(arac(), bayrak, ll.name, veri)
    kayit = depo / kod.hex()
    hedef = ll.with_suffix(".267.o")
    if kayit.exists():
        ham = kayit.read_bytes()
        if len(ham) <= 32 or sha256(kod + ham[32:]).digest() != ham[:32]:
            raise ValueError(f"Bozuk konak nesnesi {ll.name}")
        hedef.write_bytes(ham[32:])
    else:
        p = subprocess.run(["clang", *bayrak, "-c", ll, "-o", hedef],
                           capture_output=True, timeout=son - time.monotonic())
        # Başarılı bile olsa tanı veren üretimi paylaşma.
        if p.stdout or p.stderr:
            sys.stdout.buffer.write(p.stdout)
            sys.stderr.buffer.write(p.stderr)
            p.check_returncode()
            return hedef
        p.check_returncode()
        ham = hedef.read_bytes()
        # Okuyucuya ancak damgalı tam nesne görünür. Aynı anda iki üretici olabilir.
        with tempfile.TemporaryDirectory(dir=depo) as td:
            yeni = Path(td) / "nesne"
            yeni.write_bytes(sha256(kod + ham).digest() + ham)
            os.replace(yeni, kayit)
    return hedef


def bagla(girdiler, cikti, sure):
    son = time.monotonic() + sure

    # Yeni bir bayrak, eklenti veya yerel hedef istenirse eski yolu koru.
    def bilinen(g):
        return (isinstance(g, Path) or (not g.startswith("-") and g.endswith(".o")) or
                g in ("-O0", "-O1", "-O2", "-O3", "-Wno-override-module", "-pthread",
                      "-lm", "-fPIC", "-shared") or g.startswith(("-I", "-D", "-l:")))

    if (sys.platform == "linux" and os.getenv("KEMGU_KONAK_NESNE") == "1"
            and not os.getenv("CCC_OVERRIDE_OPTIONS") and all(map(bilinen, girdiler)) and arac()):
        bayrak = [g for g in girdiler if isinstance(g, str)
                  and g.startswith(("-O", "-W", "-fPIC", "-pthread"))]
        depo = Path("build/konak267")
        depo.mkdir(exist_ok=True)
        girdiler = [nesne(depo, g, bayrak, son) if isinstance(g, Path) and g.suffix == ".ll"
                    else g for g in girdiler]
    # C kaynakları, çalışma zamanı ve bağlayıcı her seferinde günceldir.
    subprocess.run(["clang", *girdiler, "-o", cikti], check=True, timeout=son - time.monotonic())
