"""ARM64 derleyici gövdesinde yürütülen komutları say. Genel kapıdan ayrı çalışır."""
import re
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

# llc x28'i ayırır. Olağan dış çağrılar da ABI gereği x28'i korur.
# ADD bayrakları değiştirmez. Sayacın kendi komutları toplama girmez.
SAR = r"""
#include <stdio.h>
extern int __real_main(int, char **);
int __wrap_main(int argc, char **argv) {
    unsigned long n;
    __asm__ volatile("mov x28, xzr" ::: "x28");
    int rc = __real_main(argc, argv);
    __asm__ volatile("mov %0, x28" : "=r"(n));
    fprintf(stderr, "komut=%lu\n", n);
    return rc;
}
"""


def ekle(s):
    cikti = []
    say = 0
    for satir in s.splitlines():
        kod = satir.partition("//")[0].strip()
        if not kod or kod.startswith(".") or kod.endswith(":"):
            say = 0
        else:
            if re.search(r"\b[wx]28\b", kod):
                raise ValueError(f"x28 ayrılmamış {kod}")
            if not say:
                yer = len(cikti)
                cikti.append("")
            say += 1
            cikti[yer] = f"\tadd\tx28, x28, #{say}"
            op = kod.split()[0]
            if say == 4095 or op.startswith(("b.", "cb", "tb")) or op in ("b", "bl", "blr", "br", "ret", "brk"):
                say = 0
        cikti.append(satir)
    return "\n".join(cikti) + "\n"


def bagla(d, ad, yol):
    asm = d / (ad + ".s")
    asm.write_text(ekle(Path(yol).read_text(encoding="utf-8")), encoding="utf-8", newline="")
    exe = d / ad
    sp.run(["clang", asm, d / "sar.c", "build/kdl_runtime.o", "-Wl,--wrap=main", "-o", exe], check=True)
    return exe


def say(exe, yol):
    p = sp.run([exe, "--llvm", yol], capture_output=True, check=True, timeout=90)
    m = re.fullmatch(rb"komut=(\d+)\n", p.stderr)
    if not m or int(m[1]) <= 0 or not p.stdout.startswith(b"target triple"):
        raise ValueError((yol, p.stderr[:200]))
    return int(m[1]), p.stdout


def olc(eski, yeni, *yollar):
    if not yollar:
        raise ValueError("Kaynak bekleniyor")
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        (d / "sar.c").write_text(SAR, encoding="utf-8", newline="")
        a = bagla(d, "eski", eski)
        b = bagla(d, "yeni", yeni)
        for yol in yollar:
            once, ir = say(a, yol)
            sonra, yeni_ir = say(b, yol)
            print(f"{yol} {once} → {sonra} ({100 * (sonra / once - 1):+.5f}%)", flush=True)
            if ir != yeni_ir or sonra * 100 > once * 101:
                raise ValueError(f"{yol} IR veya komut bütçesi değişti")


if __name__ == "__main__":
    olc(*sys.argv[1:])
