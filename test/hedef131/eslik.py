"""Yeni gövdeleri gerçek çekirdek IR'ından al, konak C sürümüyle aynı süreçte sına."""
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "tools/kapi")
import hedef131 as h


def ayir(b, dizin):
    ir = b.ir(dizin)
    adlar = set()
    for yol in b.yollar:
        kod = h.oku(yol)
        if "// Hedef 131." in kod:
            adlar.update(re.findall(r"çıplak işlev (\w+)\(", kod.split("// Hedef 131.", 1)[1]))
    ek = {"kem_strlen", "kem_nul_ara", "kem_dizi_alan32", "kem_bayt_yaz", "kdl_yetki_olustur"}
    govde = {ad: sat for sat, ad in re.findall(r"^(define [^@\n]+@(\w+)\(.*?^})", ir, re.M | re.S)
             if ad in adlar | ek}
    if not adlar or govde.keys() != adlar | ek:
        raise ValueError(f"Yeni gövde bulunamadı {(adlar | ek) - govde.keys()}")
    kod = "\n".join(govde.values())
    gereken = set(re.findall(r"@([\w.]+)", kod))
    for satir, gen in re.findall(r"^(@([\w.]+) = .*)", ir, re.M):
        if gen in gereken:
            kod = satir + "\n" + kod
    kod = re.sub(r"@(kdl_\w+)\(", lambda m: "@deney_" + m[1] + "(" if m[1] in govde else m[0], kod)
    kod = kod.replace(" noredzone {", " {")
    # kem_nul_ara hizalı sözcük okur: aranan baytla aynı 8 baytlık gözede kalır
    # ama dizinin sonunu geçebilir. ASan bunu taşma sayar, yalnız o işaretsiz.
    kod = re.sub(r"^(define (?!.*@kem_nul_ara\().*\))((?: noinline)?) \{$", r"\1\2 sanitize_address {", kod, flags=re.M)
    if kod.count(" sanitize_address {") != len(govde) - 1:
        raise ValueError("ASan işareti eksik")
    for genislik in (16, 64):
        for tur, islem in (("oku", "load"), ("yaz", "store")):
            if f"{islem} volatile i{genislik}" not in govde[f"kdl_mmio_{tur}{genislik}"]:
                raise ValueError("MMIO genişliği veya volatile eksik")
    bildirim = """declare ptr @kdl_global_bolge_al()
declare ptr @kdl_bolge_ayir(ptr, i64)
declare ptr @memcpy(ptr, ptr, i64)
declare void @kem_panik(ptr)
declare void @kdl_panik(ptr)
declare void @kem_uart_bayt(i32)
"""
    if b.hedef == h.ARM:
        bildirim += """declare i64 @kmmu_uart_taban()
declare i1 @arm_seri_hazir(i64)
declare i32 @arm_seri_oku(i64)
"""
    return bildirim + kod + "\n", adlar


def dene(dizin):
    tarif = h.tarifleri_oku(".")
    for hedef in (h.ARM, h.BIOS):
        kod, adlar = ayir(h.cekirdek(tarif, hedef), dizin)
        ll, exe = dizin / "deney.ll", dizin / "deney"
        ll.write_text(kod, encoding="utf-8", newline="")
        h.bellek()
        subprocess.run(["clang", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                        "-Wno-override-module", "-Wall", "-Wextra", "-Werror", "-pthread", "-Iruntime",
                        "-Wl,--wrap=malloc", "-D" + hedef, "test/hedef131/eslik.c",
                        "runtime/kdl_runtime_mmio.c", ll, "-lm", "-o", exe], check=True)
        subprocess.run([exe], check=True, timeout=60)
        for kip in ("c", "kem"):
            r = subprocess.run([exe, kip], capture_output=True, timeout=10)
            if r.returncode != -signal.SIGABRT or b"bellek bitti" not in r.stderr:
                raise ValueError(f"{kip} bellek hatası {r.returncode} {r.stderr[:400]}")
        print(hedef, len(adlar), "gövde, bellek bitmesi 2/2")


if __name__ == "__main__":
    import resource
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.environ["ASAN_OPTIONS"] = "detect_leaks=1:halt_on_error=1"
    os.environ["UBSAN_OPTIONS"] = "halt_on_error=1"
    with TemporaryDirectory(dir="build", prefix="eslik131-") as td:
        dene(Path(td))
