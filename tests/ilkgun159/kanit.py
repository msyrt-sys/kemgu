"""Uzun karşılaştırma. Depo kökünde taban ve yeni ikilinin yollarını ver."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile


def kos(ikili, *girdiler):
    p = subprocess.run([ikili, *girdiler], stdin=subprocess.DEVNULL, capture_output=True, timeout=240)
    if p.returncode or not p.stdout:
        raise ValueError((ikili, girdiler, p.returncode, p.stderr[:240]))
    return p.stdout, p.stderr


def karsilastir(eski, yeni, *girdiler):
    a = kos(eski, *girdiler)
    b = kos(yeni, *girdiler)
    if a != b:
        raise ValueError((girdiler, "çıktılar farklı"))
    return a[0]


def cekirdekler(eski, yeni, dizin):
    tarifler = Path("Makefile").read_text(encoding="utf-8").splitlines()
    for ad, bagla, secenek in [
        ("kem_os_comb.kem", ["--arm"], ["--tahliye", "--mimari", "arm64"]),
        ("kem_os_x86_comb.kem", [], ["--mimari", "x86_64-none"]),
    ]:
        # Kök tarifindeki sırayı ve SMP bağlama adımını kullan. Konuk başlatılmaz.
        satir, = [s for s in tarifler if "cat runtime/kem_heap.kem" in s and s.endswith(" > $(BUILD)/" + ad)]
        yollar = satir.split("cat ", 1)[1].split(" >", 1)[0].split()
        yol = dizin / ad
        yol.write_bytes(b"".join(Path(g).read_bytes() for g in yollar))
        subprocess.run([sys.executable, "-B", "test/x86_heap_bagla.py", *bagla, yol], check=True)
        ir = karsilastir(eski, yeni, "--llvm", *secenek, yol)
        if not ir.startswith(b"target triple") or b"define " not in ir:
            raise ValueError((ad, "IR eksik"))
        print(ad, len(ir), "bayt", sha256(ir).hexdigest(), flush=True)


def kanit(eski, yeni):
    if Path(eski).read_bytes() == Path(yeni).read_bytes():
        raise ValueError("İki ikili aynı")
    with tempfile.TemporaryDirectory(dir="build") as td:
        cekirdekler(eski, yeni, Path(td))
    dosyalar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).decode().rstrip("\0").split("\0")
    kabul = ret = tani = 0
    for dosya in dosyalar:
        dokum = karsilastir(eski, yeni, "--checkdump", dosya)
        if dokum == b"OK\n":
            kabul += 1
        else:
            ret += 1
            tani += len(dokum.splitlines())
    if not kabul or not ret:
        raise ValueError("Kabul veya ret ölçülmedi")
    print(len(dosyalar), "dosya birebir,", kabul, "kabul,", ret, "ret,", tani, "tanı")


if __name__ == "__main__":
    kanit(*sys.argv[1:])
