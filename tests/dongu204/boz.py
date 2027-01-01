"""İki üretim kuralını ayrı geçici derleyicilerde devre dışı bırak."""
from pathlib import Path
import subprocess as sp
import tempfile

from eslik import DENEY, yapi
from lig import oku, sinirla, yaz


def dene(d):
    kaynak = oku("selfhost/codegen.kem")
    kod, ll, exe = d/"boz.kem", d/"boz.ll", d/"boz"
    for ad, a, b in [
        ("boş başlık", 'k: metin = gk_ac(p, gd, "", Leski)', 'k: metin = gk_ac(p, gd, "", "")'),
        ("sayaç", 'mnem = "add nsw";', 'mnem = "add";'),
    ]:
        assert kaynak.count(a) == 1
        yaz(kod, kaynak.replace(a,b))
        ll.write_bytes(sp.check_output(["build/kurucu", "--llvm", "--tahliye", kod], timeout=180))
        sp.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
        for ikili, beklenen in (("build/kemgu", "uygun"), (exe, ad)):
            ir = sp.check_output([ikili, "--llvm", DENEY], timeout=20)
            sp.run(["opt", "-passes=verify", "-disable-output", "-"], input=ir, check=True, timeout=15)
            assert yapi(ir.decode()) == beklenen, (ikili, ad)
        print("Üretim kuralı bozulunca yakalandı", ad, flush=True)
        exe.unlink()


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build") as td:
        dene(Path(td))
