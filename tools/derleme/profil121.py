"""sayac.c ile bağlanan PIE derleyicisinin 1 ms örneklerini simgelere dağıtır."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import subprocess as sp
import sys
import os


def main(ikili, kaynak):
    simgeler = []
    for satir in sp.check_output(["nm", "-nS", ikili], text=True).splitlines():
        p = satir.split()
        if len(p) == 4 and p[2] in ("T", "t"):
            simgeler.append((int(p[0], 16), int(p[1], 16), p[3]))
    baslar = [a for a, _, _ in simgeler]
    if not baslar:
        raise RuntimeError("Deney ikilisinin simge tablosu boş")
    for kip in ("--check", "--llvm"):
        say = Counter()
        for tur in range(7):
            for ad in ["5000", "10000", "20000", "comb"][::(-1 if tur % 2 else 1)]:
                k = [ikili, kip, "--mimari", "x86_64-none", kaynak / (ad + ".kem")]
                x = sp.run(k, env=dict(os.environ, LD_PRELOAD=str(ikili.with_suffix(".so").resolve())),
                           stdout=sp.DEVNULL, stderr=sp.PIPE, text=True, check=True)
                for satir in x.stderr.splitlines():
                    pc, n = satir.split()
                    isim = "harici"
                    if pc != "dis":
                        i = int(pc, 16)
                        a, boy, f = simgeler[bisect_right(baslar, i) - 1]
                        if a <= i < a + boy:
                            isim = f
                    say[isim] += int(n)
        if len(say.keys() - {"harici"}) < 10:
            raise RuntimeError(f"{kip} için en az on işlev örneği bekleniyordu")
        print(kip, sum(say.values()), say.most_common(16), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
