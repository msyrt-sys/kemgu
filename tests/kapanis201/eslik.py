"""C kâhini, üç panik ve geçici IR bozmaları. ASan ayrı süreçte."""
import os
from pathlib import Path
import re
import signal
import subprocess as sp
import sys
import tempfile

from olc import oku, sinirla, tanim, yaz

DIZIN = Path(__file__).resolve().parent
KAYNAK = DIZIN/"deney.kem"
PANIK = {
    -1: (b"", "sifira bolme"),
    -2: (b"820", "sifira bolme"),
    -3: (b"", "dizi sınır ihlali (i=1, boyut=1)"),
}


def ir_al(derleyici, *ek):
    return sp.check_output([derleyici, "--llvm", *ek, KAYNAK], timeout=30).decode()


def bagla(d, ir, asan=False, opt="-O3"):
    ll = d/"eslik.ll"
    exe = d/"eslik.exe"
    ek = ["build/kdl_runtime.o"]
    if asan:
        # Salt bağlayıcı bayrağı, hazır LLVM gövdesini işaretlemez.
        ir, n = re.subn(r"^(define .*?\)) \{$", r"\1 sanitize_address {", ir, flags=re.M)
        assert n >= 24
        ek = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
              "-fno-omit-frame-pointer", "runtime/kdl_runtime.c"]
    yaz(ll, ir)
    sp.run(["clang", opt, "-Iruntime", "-Wno-override-module", ll,
            DIZIN/"eslik.c", *ek, "-lm", "-o", exe], check=True, timeout=60)
    return exe


def kos(exe, n):
    return sp.run([exe, str(n)], capture_output=True, timeout=30,
                  env=dict(os.environ, ASAN_OPTIONS="hard_rss_limit_mb=1536:detect_leaks=1"))


def dogrula(exe):
    p = kos(exe, 100000)
    assert (p.returncode, p.stdout, p.stderr) == (0, "100000 eşlik geçti\n".encode(), b""), p
    for i, (iz, hata) in PANIK.items():
        p = kos(exe, i)
        assert (p.returncode, p.stdout, p.stderr) == (
            -signal.SIGABRT, iz, f"PANIK: {hata}\n".encode()), p
    print("100000 girdi, iki yönde sarma, yer değişimi, ekleme, erken dönüş, üç panik geçti")


def bozmalar(d, ir):
    # İki tarafı birlikte değiştirmemek için yalnız KEMGU IR'ını boz.
    for ad, a, b, fark in [
        ("lambda_0", ", 31", ", 30", "katla"),
        ("lambda_1", ", 31", ", 32", "katla"),
        ("lambda_2", ", 5", ", 4", "suz"),
        ("lambda_3", ", 1", ", 2", "harita"),
        ("lambda_4", "add i32", "sub i32", "sira"),
        ("lambda_5", ", 5", ", 4", "dur"),
        ("sec201$tek.lambda_2", "icmp slt i64", "icmp sle i64", "kapı"),
    ]:
        g = tanim(ir, ad)
        assert g.count(a) == 1 and ir.count(g) == 1, ad
        bozuk = ir.replace(g, g.replace(a, b))
        if fark == "kapı":
            # Yetersiz yere yazan bozmayı çalıştırma. Nesneye dönüşmeli
            # ve yapısal denetimin yalnız bu koşulunda düşmeli.
            sp.run(["clang", "-x", "ir", "-c", "-", "-o", d/"bozuk.o"],
                   input=bozuk.encode(), check=True, timeout=15)
            assert not yer_kosulu(bozuk)
        else:
            p = kos(bagla(d, bozuk, opt="-O1"), 1000)
            assert p.returncode == 3 and p.stderr.startswith(f"FARK {fark} ".encode()), (ad, p)
        print("Bozma yakalandı", ad, fark)


def yer_kosulu(ir):
    g = tanim(ir, "sec201$tek.lambda_2")
    return all(s in g for s in ("icmp slt i64", "icmp ne ptr", "@kdl.ekle.i32",
                                "@kdl.eklk.i32", "@kdl.al.i32", "@kdl.alk.i32"))


def sinama(d, derleyici, asan=False, boz=False):
    ir = ir_al(derleyici)
    if boz:
        assert yer_kosulu(ir)
        assert len(re.findall(r"^define .*\$tek\.", ir, re.M)) == 5
    dogrula(bagla(d, ir, asan))
    if boz:
        bozmalar(d, ir)


if __name__ == "__main__":
    import resource
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    asan = "--asan" in sys.argv
    if not asan:
        sinirla()
    with tempfile.TemporaryDirectory(dir="build") as td:
        sinama(Path(td), sys.argv[1], asan, "--boz" in sys.argv)
