"""x86_64 PVH üzerinde aynı 559 şekil. Depo kökünde build/bm_x86_start.o gerekir."""
from pathlib import Path
import subprocess as sp
import tempfile
import time

from kapi import KOK, clang, mimari_ir, yaz
import matris


def kos(td):
    kod, tipler, deney = matris.kaynak()
    yaz(td / "tipler.inc", tipler)
    yaz(td / "deney.inc", deney)
    yaz(td / "matris.kem", kod)
    ir = mimari_ir(td, "matris", "x86_64")
    bayrak = ["-target", "x86_64-unknown-none", "-ffreestanding", "-nostdlib",
              "-mno-red-zone", "-mstackrealign", "-c"]
    kopru, kahin = td / "kopru.o", td / "kahin.o"
    clang(*bayrak, "tests/altin/x86.S", "-o", kopru)
    clang(*bayrak, "-O2", "-Wall", "-Wextra", "-Werror", "-DQEMU191", "-I", td,
          KOK / "kahin.c", "-o", kahin)
    for kip in ("-O0", "-O2"):
        nesne, elf = td / (kip + ".o"), td / (kip + ".elf")
        clang(*bayrak, kip, ir, "-o", nesne)
        sp.run(["ld.lld", "--wrap=main", "-T", "linker/bare-metal-x86_64.ld",
                "build/bm_x86_start.o", kopru, nesne, kahin, "-o", elf], check=True, timeout=20)
        bas = time.monotonic()
        p = sp.run(["qemu-system-x86_64", "-accel", "tcg", "-cpu", "max", "-nodefaults", "-display", "none",
                    "-no-reboot", "-nic", "none", "-kernel", elf, "-device",
                    "isa-debug-exit,iobase=0xf4,iosize=4"], capture_output=True, timeout=540)
        # tests/altin/x86.S main'in sonucunu 0xf4'e yazar.
        if p.returncode != (42 << 1 | 1) or p.stderr:
            raise ValueError((kip, p.returncode, p.stderr))
        print(f"x86_64 {kip} geçti, QEMU çıkış {p.returncode}, {time.monotonic()-bas:.2f} sn", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build", prefix="konuk191-") as dizin:
        kos(Path(dizin))
