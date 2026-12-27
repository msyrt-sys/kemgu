"""Dalga 90 konak testleri. Bütün geçici yollar çağırana ait dizindedir."""

from pathlib import Path
import os
import re
import subprocess as sp


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def kutuphane(ad):
    if ad == "kripto":
        return "\n".join(
            oku(p)
            for p in [Path("stdlib/kripto.kem"), *sorted(Path("stdlib/kripto").glob("*.kem"))]
        )
    yol = Path(f"stdlib/{ad}.kem")
    return oku(yol if yol.exists() else f"stdlib/temel/{ad}.kem")


def derle(dizin, kaynak, tahliye=False, asan=False):
    kem, ir, ikili = (dizin / ("deney." + uz) for uz in ("kem", "ll", "exe"))
    ikili.unlink(missing_ok=True)
    kem.write_text(kaynak, encoding="utf-8")
    with ir.open("wb") as cikti:
        sp.run(
            ["build/kemgu", "--llvm", "--tahliye" if tahliye else "--tahliye-yok", kem],
            stdout=cikti,
            check=True,
            timeout=60,
        )
    rt = Path("build/kdl_runtime.o")
    if asan:
        asan_ekle(ir)
        rt = dizin / "asan.o"
        if not rt.exists():
            sp.run(
                [
                    "clang",
                    "-std=c11",
                    "-fsanitize=address",
                    "-c",
                    "runtime/kdl_runtime.c",
                    "-o",
                    rt,
                ],
                check=True,
                timeout=60,
            )
    sp.run(
        [
            "clang",
            "-Wno-override-module",
            ir,
            rt,
            "-o",
            ikili,
            *(["-fsanitize=address"] if asan else []),
        ],
        check=True,
        timeout=60,
    )
    return ikili.resolve()


def kos(ikili, *arg):
    return sp.run(
        [ikili, *map(str, arg)],
        check=True,
        cwd=ikili.parent,
        timeout=90,
        env={**os.environ, "ASAN_OPTIONS": "detect_leaks=0:halt_on_error=1"},
        stdout=sp.PIPE,
    ).stdout


def asan_ekle(ir):
    # Elle üretilmiş LLVM IR'da salt bağlayıcı bayrağı yükleri denetlemez.
    kod, adet = re.subn(r"^(define .*\)(?: \w+)*) \{", r"\1 sanitize_address {", oku(ir), flags=re.M)
    if not adet:
        raise ValueError("ASan işlev bulamadı")
    ir.write_text(kod, encoding="utf-8")
