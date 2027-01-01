"""Önce iki ayrı ikiliyle tanı ve bayt sınırları, ardından her hedefte tam IR."""
from collections import Counter
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"derhiz245"))
from eslik import ESKI, ayni, eslik


def cift(taban, kip, yol):
    def al(x):
        p = sp.run([x, kip, yol], capture_output=True, timeout=90)
        if p.returncode not in (0, 1) or not (p.stdout or p.stderr):
            raise ValueError((x, kip, yol, p.returncode))
        return p.returncode, p.stdout, p.stderr
    a = al(taban)
    ayni(a, al(ESKI), (kip, yol))
    return a[0]


def denetle(taban):
    if taban.read_bytes() == ESKI.read_bytes():
        raise ValueError("Aynı ikili")
    with TemporaryDirectory(dir="build", prefix="bayt277-") as td:
        p = Path(td)/"bayt.kem"
        for i in range(256):
            b = bytes([i])
            p.write_bytes(b"//\r\n" + b + b"a a" + b + b"\r/* /* */ */\n" + b)
            cift(taban, "--token", p)
    yollar = sp.check_output(["git", "ls-files", "-z", "--", "*.kem"]).decode().split("\0")[:-1]
    say = Counter(cift(taban, "--check", yol) for yol in yollar)
    if set(say) != {0, 1}:
        raise ValueError(say)
    print("256 bayt, --check", len(yollar), say, flush=True)


if __name__ == "__main__":
    taban = Path(sys.argv[1])
    denetle(taban)
    eslik(taban)
