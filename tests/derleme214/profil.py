"""Linux/glibc profil(3) ile ikilinin sıcak simgelerini say."""
import bisect
import collections
from pathlib import Path
import subprocess
import sys
import tempfile


def profil(ikili, kaynak, tur):
    say = collections.Counter()
    adres, ad = [], []
    for sat in subprocess.check_output(["nm", "-nS", ikili], text=True).splitlines():
        s = sat.split()
        if len(s) == 4 and s[2] in ("T", "t"):
            adres.append(int(s[0], 16))
            ad.append(s[3])
    with tempfile.TemporaryDirectory(dir="build", prefix="profil214-") as d:
        so = Path(d, "o.so").resolve()
        subprocess.run(["cc", "-Wall", "-Werror", "-shared", "-O2", "-fPIC",
                        "tests/derleme214/ornek.c", "-o", so], check=True)
        for _ in range(tur):
            r = subprocess.run([ikili, "--llvm", "--tahliye", kaynak], env={"LD_PRELOAD": str(so)},
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
            for sat in r.stderr.splitlines():
                pc, n = sat.split()
                i = bisect.bisect_right(adres, int(pc, 16)) - 1
                say[ad[i] if i >= 0 else "?"] += int(n)
    if not say:
        raise ValueError("Örnek yok")
    print("Toplam", sum(say.values()))
    for ad, n in say.most_common(40):
        print(ad, n, f"{100*n/sum(say.values()):.2f}%")


if __name__ == "__main__":
    profil(sys.argv[1], sys.argv[2], int(sys.argv[3]))
