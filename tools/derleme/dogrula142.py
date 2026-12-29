"""İki farklı derleyicinin aynı çalışma ağacındaki bütün izlenen kaynaklarını karşılaştır."""
from collections import Counter
import os
from pathlib import Path
import resource
import subprocess
import sys

from dogrula138 import esle


def denetle(taban, aday):
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    yollar = subprocess.check_output(["git", "ls-files", "-z", "*.kem"]).split(b"\0")[:-1]
    if not yollar or os.path.samefile(taban, aday):
        raise ValueError("Dolu korpus ve iki ayrı ikili gerekli")
    for kip in ("--check", "--checkdump", "--llvm"):
        say = Counter()
        for i, yol in enumerate(yollar, 1):
            kod, cik, hata = esle(taban, aday, [kip, os.fsdecode(yol)])
            if kip == "--checkdump" and (kod or not cik):
                raise ValueError((yol, kod, hata[:150]))
            say[kod] += 1
            if i % 1000 == 0:
                print(kip, i, flush=True)
        print(kip, len(yollar), "çıkış, stdout ve stderr aynı", dict(say), flush=True)


if __name__ == "__main__":
    denetle(Path(sys.argv[1]), Path(sys.argv[2]))
