"""Adayın kendisini de ASan ile kurup dört şekle uygula."""
import os
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "test/kucuk142")
from sinama import agac, asan, dogruluk, yaz


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    ref = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build/codegen")
    os.environ["ASAN_OPTIONS"] = "detect_leaks=1:halt_on_error=1"
    with TemporaryDirectory(dir="build", prefix="asan142-") as td:
        d = Path(td)
        ir = Path("build/codegen.ll").read_bytes()
        x = asan(d, ir, "derleyici")
        print("ASan işlev", ir.count(b"\ndefine "), flush=True)
        dogruluk(d, x)
        for ad, n in (("ca", 128), ("krg", 128), ("generic", 8000)):
            p = yaz(d / "buyuk.kem", agac(ad, n))
            kip = "--llvm" if ad == "generic" else "--checkdump"
            q = subprocess.run([x, kip, p], capture_output=True, timeout=60)
            if q.returncode or q.stderr or not q.stdout:
                raise ValueError((ad, q.returncode, q.stderr[:500]))
            if q.stdout != subprocess.check_output([ref, kip, p]):
                raise ValueError((ad, "ASan farkı"))
            print(ad, n, "ASan OK", flush=True)
