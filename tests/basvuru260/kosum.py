"""Kaynak yorumlarındaki programları bağımsız dizinlerde derle ve sınayıp sil."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import signal
import shutil
import socket
import subprocess
import sys
import tempfile

sys.path.insert(0, "tools/belge")
import basvuru260 as belge

EXE = ".exe" if os.name == "nt" else ""
DERLEYICI = "build/kemgu" + EXE


def llvm(kaynak):
    ir = subprocess.check_output([DERLEYICI, "--llvm", kaynak], timeout=10)
    if not ir.strip():
        raise ValueError(f"{kaynak} boş IR")
    return ir


def ir_kontrol(yol, kok):
    # İki giriş aynı yolda derlenir. Satır ve kaynak adını değiştirme.
    kaynak = kok / yol.name
    tum = yol.read_bytes()
    kaynak.write_bytes(tum.partition(belge.AYRAC.strip().encode())[0])
    once = llvm(kaynak)
    kaynak.write_bytes(tum)
    if llvm(kaynak) != once:
        raise ValueError(f"{yol} belge eklenince IR değişti")


def derle(dizin, kod):
    kaynak = dizin / "ana.kem"
    kaynak.write_text(kod, encoding="utf-8", newline="")
    r = subprocess.run([DERLEYICI, "--check", kaynak], capture_output=True, timeout=8)
    if r.returncode:
        raise ValueError(f"{kaynak} tip denetimi {r.stderr.decode()}")
    ir = dizin / "ana.ll"
    ir.write_bytes(llvm(kaynak))
    ikili = dizin / ("ana" + EXE)
    subprocess.run(["clang", ir, "build/kdl_runtime.o", "-lm", "-pthread", "-o", ikili],
                   check=True, timeout=12)
    return ikili.resolve()


def sunucu(s):
    with s.accept()[0] as c:
        c.settimeout(4)
        if c.recv(1) != b"X":
            raise ValueError("TCP isteği farklı")
        c.sendall(b"Y")
        if c.recv(1):
            raise ValueError("TCP isteği uzun")


def calistir(ikili, ag, panik=False):
    # test/panik182.sh ile aynı biçimde yalnız bu sürecin dökümünü sınırla.
    komut = [ikili]
    if panik and sys.platform == "linux" and shutil.which("prlimit"):
        komut = ["prlimit", "--core=1:1", "--", ikili]

    def kos(*arg):
        return subprocess.run([*komut, *arg], cwd=ikili.parent, capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=6)

    if not ag:
        return kos()
    with socket.socket() as s, ThreadPoolExecutor(1) as havuz:
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        s.settimeout(4)
        istek = havuz.submit(sunucu, s)
        r = kos(str(s.getsockname()[1]))
        istek.result()
        return r


def dogrula(o, r):
    veri = o.cikti.encode()
    panik = 3 if os.name == "nt" else -signal.SIGABRT
    beklenen = (panik, b"", veri) if o.panik else (0, veri, b"")

    def satir(b):
        return b.replace(b"\r\n", b"\n") if os.name == "nt" else b

    gelen = r.returncode, satir(r.stdout), satir(r.stderr)
    if gelen != beklenen:
        raise ValueError(f"{o.baslik} beklenen {beklenen!r}, gelen {gelen!r}")


def dene(moduller):
    adet = ir = panik = 0
    with tempfile.TemporaryDirectory(prefix="basvuru260-", dir="build") as td:
        kok = Path(td)
        for m in moduller:
            if m.kripto:
                continue
            ir_kontrol(m.yol, kok)
            ir += 1
            for o in m.ornekler:
                dizin = kok / str(adet)
                dizin.mkdir()
                program = derle(dizin, o.kod)
                dogrula(o, calistir(program, m.ad == "stdlib::ag", o.panik))
                adet += 1
                panik += o.panik
    print(f"{ir} IR eşit, {adet} program, {panik} beklenen panik")
