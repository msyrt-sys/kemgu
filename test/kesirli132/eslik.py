"""Aynı süreçte gerçek konak C kodu ile çıplak KEMGU gövdelerini karşılaştır."""
import argparse
from decimal import Decimal, localcontext
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "tools/kapi")
from hedef131 import KEM, bellek, calistir, oku

KAYNAK = Path("runtime/kem_kesirli.kem")


def derle(dizin, metin, asan=False):
    bellek()
    # Sınama kopyasında içe aktarımı aç. Bozma yalnız bu kopyaya uygulanır.
    ortak = oku("runtime/kem_dizi_genis.kem").split("// Hedef 132.")[1].split("// Hedef 131.")[0]
    abi = oku("test/kesirli132/abi.kem")
    for yol in ("arm64/kem_vfs_hw", "x86_64/kem_gc_yurut"):
        if abi not in oku("runtime/mimari/"+yol+".kem"):
            raise ValueError("Çekirdek ve kullanıcı ABI girişleri ayrıştı")
    metin += "\n"+ortak.split("};", 1)[1]+abi
    kaynak = dizin / "kesir.kem"
    kaynak.write_text(oku("runtime/kem_heap.kem") + oku("runtime/mimari/arm64/kem_uart.kem")
                      + metin, encoding="utf-8", newline="")
    ir = calistir(KEM, "--llvm", "--mimari", "arm64", kaynak)
    adlar = re.findall(r"^(?:genel )?çıplak işlev (\w+)\(", metin, re.M)
    govde = [g for g, ad in re.findall(r"^(define [^@\n]+@(\w+)\(.*?^})", ir, re.M | re.S)
             if ad in adlar]
    if len(govde) != len(adlar) or len(govde) < 6:
        raise ValueError("Eksik KEMGU gövdesi")
    kod = "\n".join(govde)
    if re.search(r"\b(fadd|fmul|fsub|fdiv|frem|fcmp|i128|sitofp|fptosi)\b", kod):
        raise ValueError("Dönüşüm tamsayı sınırını aştı")
    for ad in adlar:
        if ad.startswith("kdl_"):
            kod = kod.replace("@"+ad+"(", "@deney_"+ad+"(")
    ek = []
    if asan:
        ek = ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]
        kod = kod.replace(") {", ") sanitize_address {")
        assert kod.count(" sanitize_address {") == len(govde)
    giris = re.findall(r"^(?:%Ks\w+ = type|declare .*@llvm.stack|@\.str\.\w+_panik =).*", ir, re.M)
    ll = dizin / "kesir.ll"
    ll.write_text("\n".join(giris) + """
declare ptr @kdl_global_bolge_al()
declare ptr @kdl_bolge_ayir(ptr, i64)
declare void @kdl_panik(ptr)
declare void @kem_uart_bayt(i32)
""" + kod + "\n", encoding="utf-8", newline="")
    exe = dizin / "eslik"
    subprocess.run(["clang", "-O2", "-Wno-override-module", "-Wall", "-Wextra", "-Werror",
                    "-Iruntime", "-pthread", *ek, "test/kesirli132/eslik.c", ll, "-lm",
                    "-o", exe], check=True)
    if not asan:
        boy = {"C": 0, "KEM": 0}
        for satir in calistir("llvm-nm", "-S", exe).splitlines():
            alan = satir.split()
            if len(alan) != 4 or alan[2].lower() != "t":
                continue
            ad = alan[3]
            if ad.startswith(("ks_", "deney_kdl_")):
                boy["KEM"] += int(alan[1], 16)
            elif ad.startswith("kdl_") and ("kesirli" in ad or "ondalik" in ad):
                boy["C"] += int(alan[1], 16)
        if not all(boy.values()):
            raise ValueError("İşlev boyu ölçülemedi")
        print("Konak işlev baytları, libc hariç", boy, flush=True)
    return exe


def yarimlar():
    with localcontext() as ctx:
        ctx.prec = 1200
        for us in range(-1074, 972):
            adim = Decimal(2) ** (us-1)
            # Her normal aralığın ilk ve son yarımı. Son aralık taşmaya komşu.
            katsayilar = [(1 << 53)+1, (1 << 54)-1]
            if us == -1074:
                # Sıfır ve en küçük normal sayının hemen altı.
                katsayilar.extend([1, (1 << 53)-1])
            for m in katsayilar:
                for isaret in (1, -1):
                    orta = isaret*m*adim
                    for x in (orta.next_minus(), orta, orta.next_plus()):
                        yield str(x)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--uzun", action="store_true")
    p.add_argument("--asan", action="store_true")
    args = p.parse_args()
    os.environ["UBSAN_OPTIONS"] = "halt_on_error=1"
    with TemporaryDirectory(dir="build", prefix="eslik132-") as td:
        exe = derle(Path(td), oku(KAYNAK), args.asan)
        subprocess.run([exe, "2000000" if args.uzun else "10000"], input="\n".join(yarimlar()).encode(),
                       check=True, timeout=540)
