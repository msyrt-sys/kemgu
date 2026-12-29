"""Ürünün LLVM çıktısında çalışan işlemleri say. Süre başarı ölçütü değildir."""
import argparse
from pathlib import Path
import platform
import re
import subprocess as sp
import tempfile

KOK = Path(__file__).resolve().parent
OLAY = {
    "oku": r"call .*@kdl\.alh?\.",
    "yaz": r"call .*@kdl\.yazh?\.",
    "yukle": r"load <\d+ x i\d+>, ptr .*, align",
    "sakla": r"store <\d+ x i\d+> .*, ptr .*, align",
    "carp": r" = mul <",
    "sec": r" = select <",
    "esit": r" = icmp eq <",
    "gorev": r"call ptr @kdl_gorev_basla_kapanis",
    "katil": r"call i64 @kdl_gorev_birlestir",
}


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def derle(td, ad, kod, derleyici, say=True):
    kem, ll, exe = (td / (ad + "." + uz) for uz in ("kem", "ll", "exe"))
    kem.write_text(kod, encoding="utf-8", newline="")
    ir = sp.check_output([derleyici, "--llvm", kem], timeout=30).decode()
    ek = []
    if say:
        # Eşzamanlı işçilerin sayaçları kaybolmasın. Gövde dışına sayaç koyma.
        for isim, desen in OLAY.items():
            ek.append(f"@say185_{isim} = global i64 0, align 8")
            ir = re.sub(r"^.*" + desen + r".*$", lambda m:
                        f"  %say185_{isim}_{m.start()} = atomicrmw add ptr @say185_{isim}, i64 1 monotonic\n" + m[0], ir, flags=re.M)
        ir += "\n" + "\n".join(ek) + "\n"
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, "build/kdl_runtime.o",
            *([KOK / "sayac.c"] if say else []), "-o", exe], check=True, timeout=30)
    return exe


def dene(exe, bekle):
    p = sp.run([exe], capture_output=True, check=True, timeout=5)
    gelen = list(map(int, p.stdout.split()))
    if gelen != bekle:
        i = next((i for i, (x, y) in enumerate(zip(gelen, bekle)) if x != y), min(len(gelen), len(bekle)))
        raise ValueError((exe.name, "sonuç", i, gelen[i:i+5], bekle[i:i+5]))
    s = dict(zip(OLAY, map(int, p.stderr.split()), strict=True))
    print(exe.name, len(gelen), s, flush=True)
    return s


def serit(td, derleyici):
    kod = oku(KOK / "serit.kem.in")
    w = [u*3+v if u < v else v for u, v in zip([1, 7, -4, 3], [4, 2, 1, 3])]
    bekle = [sum(w)+min(w)-max(w), *w]
    s = dene(derle(td, "serit", kod, derleyici), bekle)
    if not (s["gorev"] == s["katil"] == s["carp"] == s["sakla"] == 1 and s["yukle"] == 2):
        raise ValueError("Görev veya vektör çalışmadı")
    exe = derle(td, "komut", kod, derleyici, False)
    if list(map(int, sp.check_output([exe], timeout=5).split())) != bekle:
        raise ValueError("Sayaçsız çıktı")
    if platform.machine().lower() in ("aarch64", "arm64"):
        asm = sp.check_output(["llvm-objdump", "-d", "--disassemble-symbols=serit185", exe]).decode()
        for desen in (r"ldr\s+q", r"str\s+q", r"mul\s+v", "addv", "sminv", "smaxv"):
            if not re.search(desen, asm):
                raise ValueError(("NEON", desen))
        print("ARM64 NEON OK")


DENEY = [serit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derleyici", default="build/kemgu")
    ap.add_argument("ad", nargs="*")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="hiz185-") as d:
        deneyler = {f.__name__: f for f in DENEY}
        for ad in a.ad or deneyler:
            deneyler[ad](Path(d), a.derleyici)
    print("HIZ185 OK")


if __name__ == "__main__":
    main()
