"""Çağrılmayan ithal kapanışı ele, adresi kaçan kapanışı çalıştır."""
from pathlib import Path
import re
import subprocess as sp
import sys
from tempfile import TemporaryDirectory


def dene(cg):
    with TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        (d / "yan.kem").write_text(
            "genel işlev topla(x: tam32) -> işlev(tam32) -> tam32 { ver |y: tam32| x+y; }\n",
            encoding="utf-8", newline="")
        # Aynı kapanış kendi biriminde eski bağlamasını korumalı.
        yerel = sp.check_output([cg, "--llvm", d / "yan.kem"], timeout=8)
        if len(re.findall(rb"^define i32 @lambda_\d+\(", yerel, re.M)) != 1:
            raise ValueError("Ana birimin simgesi değişti")
        ana = d / "ana.kem"
        for sonuc in ("0", "f(2)"):
            s = "kullan yan; işlev main() -> tam32 { "
            if sonuc != "0":
                s += "değişken f = yan::topla(40); "
            ana.write_text(s + "ver " + sonuc + "; }\n", encoding="utf-8", newline="")
            ir = sp.check_output([cg, "--llvm", ana], timeout=8)
            tanim = re.findall(rb"^define .* @lambda_\d+\(", ir, re.M)
            if len(tanim) != 1 or not tanim[0].startswith(b"define internal "):
                raise ValueError(("C195-001 dış simge", tanim))
            for kip in ("-O0", "-O3"):
                exe = d / ("ornek" + kip + ".exe")
                exe.unlink(missing_ok=True)
                sp.run(["clang", kip, "-x", "ir", "-", "-x", "none", "build/kdl_runtime.o",
                        "-o", exe], input=ir, check=True, timeout=10)
                r = sp.run([exe], capture_output=True, timeout=5)
                bek = 0 if sonuc == "0" else 40 + 2
                if (r.returncode, r.stdout, r.stderr) != (bek, b"", b""):
                    raise ValueError((kip, r))


if __name__ == "__main__":
    dene(sys.argv[1])
