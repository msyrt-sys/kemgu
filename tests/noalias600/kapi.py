"""`noalias` sözü yalnız kanıtlı parametrede. Örnekte adı `ok_` ile başlayan işlev sözlü, `yok_` ile başlayan sözsüzdür."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

CC = os.environ.get("CC_ASAN", "clang")
BEKLENEN = "35 26 8 6 36 11 12 13 15 16 17 18 19 20 21 0 22".split()


def kos(*k):
    return subprocess.run([str(x) for x in k], check=True, stdout=subprocess.PIPE, timeout=60).stdout.decode()


def sozler(ir):
    s = {}
    for ad, par in re.findall(r'^define[^\n]*@"?((?:ok|yok)_[\w$]+)"?\(ptr %rho, ([^\n]*)\)', ir, re.M):
        s[ad] = ["noalias" in x for x in par.split(", ptr ")]
    return s


def denetle(s):
    if sum(a.startswith("ok_") for a in s) != 8 or sum(a.startswith("yok_") for a in s) != 12:
        raise ValueError(("örnek sayısı", sorted(s)))
    for ad, p in s.items():
        if p[0] != ad.startswith("ok_") or any(p[1:]):
            raise ValueError(("söz", ad, p))


def main():
    exe = ".exe" if os.name == "nt" else ""
    kem = Path("build/kemgu"+exe)
    with tempfile.TemporaryDirectory(prefix="noalias600-") as t:
        d = Path(t)
        kaynak = d/"ornek.kem"
        kaynak.write_bytes(Path("tests/noalias600/ornek.kem.in").read_bytes())
        ir = kos(kem, "--llvm", kaynak)
        denetle(sozler(ir))
        denetle(sozler(kos(kem, "--llvm", "--tahliye-yok", kaynak)))
        for yabanci in ("arm64", "x86_64"):   # çıplak hedefte söz yok
            if " noalias %a" in kos(kem, "--llvm", "--mimari", yabanci if yabanci == "arm64" else "x86_64-none", kaynak):
                raise ValueError(("çıplak hedefte söz var", yabanci))
        for o in ("-O0", "-O3"):
            (d/"o.ll").write_text(ir, encoding="utf-8", newline="\n")
            kos(CC, o, "-w", "-x", "ir", d/"o.ll", "-x", "none", "build/kdl_runtime.o", "-lm", "-o", d/("o"+exe))
            c = kos(d/("o"+exe)).split()
            if c != BEKLENEN:
                raise ValueError((o, c))
        # Denetçi iki yöndeki bozmayı da görmeli.
        for eski, yeni in (("@yok_ham(ptr %rho, ptr %a0", "@yok_ham(ptr %rho, ptr noalias %a0"),
                           ("@ok_alan(ptr %rho, ptr noalias", "@ok_alan(ptr %rho, ptr")):
            if ir.count(eski) != 1:
                raise ValueError(eski)
            try:
                denetle(sozler(ir.replace(eski, yeni)))
            except ValueError:
                continue
            raise ValueError(("bozma görülmedi", eski))
        print("noalias600: 8 sözlü, 12 sözsüz, iki düzeyde aynı çıktı")


main()
