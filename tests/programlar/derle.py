"""Her derleme ayrı geçici dizinde, her LLVM işlevi ASan kapsamındadır."""
from pathlib import Path
import os
import re
import subprocess as sp

ADLAR = "json markdown desen tablo sikistir betik depo satranc isin fark http zaman takvim oyun sanal".split()
DERLEYICI = Path("build/kemgu" + os.getenv("EXE", ""))


def kos(*komut, **kw):
    return sp.run(komut, timeout=60, check=True, **kw)


def derle(d, ad, kip="duz", kaynak=None, seviye="-O1", runtime=None):
    kem = kaynak or Path(f"test/ornekler/programlar/{ad}/ana.kem")
    ir = d / (ad + ".ll")
    ikili = d / (ad + os.getenv("EXE", ""))
    ikili.unlink(missing_ok=True)
    with ir.open("wb") as f:
        kos(DERLEYICI, "--llvm", "--tahliye-yok" if kip == "duz" else "--tahliye", kem, stdout=f)
    # Sadece bayrağın varlığı yetmez. İstek döngüsü gerçekten tahliye edilmeli.
    etkin = "call i64 @kdl_tahliye_esik_ilk()" in ir.read_text(encoding="utf-8")
    if etkin != (kip != "duz"):
        raise ValueError((ad, kip, "döngü tahliye izi"))
    rt = runtime or Path("build/kdl_runtime.o")
    bayrak = []
    if kip == "asan":
        # tests/stdlib/ortak.py ile aynı nedenle LLVM tanımlarını da işaretle.
        s = ir.read_text(encoding="utf-8")
        t, n = re.subn(r"^(define .*\)(?: \w+)*) \{", r"\1 sanitize_address {", s, flags=re.M)
        if not n or n != len(re.findall("^define ", s, re.M)):
            raise ValueError((ad, "ASan işlev kapsamı", n))
        ir.write_text(t, encoding="utf-8")
        rt = d / "asan.o"
        bayrak = ["-fsanitize=address", "-fno-omit-frame-pointer"]
        if not rt.exists():
            kos("clang", "-std=c11", *bayrak, "-c", "runtime/kdl_runtime.c", "-o", rt)
    kos("clang", "-Wno-override-module", seviye, "-g", *bayrak, ir, rt, "-lm",
        "-lpthread", "-o", ikili)
    return ikili.resolve()
