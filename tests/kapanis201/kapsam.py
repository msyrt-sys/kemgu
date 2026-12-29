"""İki bağımsız derleyiciyle izlenen .kem girdilerinin tamamını karşılaştır."""
from collections import Counter
import re
import subprocess as sp
import sys

from olc import sinirla

TANIM = re.compile(rb'^define [^@\n]+@("[^"]+"|[^ (]+)\(.*?^}\n', re.M | re.S)


def calistir(ikili, yol, kip):
    p = sp.run([ikili, *kip, yol], capture_output=True, timeout=120)
    if p.returncode not in (0, 1):
        raise ValueError((ikili, yol, kip, p.returncode, p.stderr[:200]))
    return p.returncode, p.stderr, p.stdout


def ayir(ir):
    govde = {m[1]: m[0] for m in TANIM.finditer(ir)}
    return govde, TANIM.sub(b"", ir).strip()


def denetle(eski, yeni):
    a, dis = ayir(eski)
    b, son = ayir(yeni)
    assert dis.split() == son.split() and a.keys() <= b.keys()
    ek = b.keys() - a.keys()
    kopya = {ad for ad in ek if b"$tek.lambda_" in ad}
    assert kopya
    for ad in ek - kopya:
        assert ad.startswith(b"kdl.") and b"define internal" in b[ad], ad
    for ad in kopya:
        asil = ad.strip(b'"').split(b"$tek.")[0]
        assert b"{ ptr, ptr }" in a.get(asil, a.get(b'"'+asil+b'"', b"")).splitlines()[0]
        assert b"define internal" in b[ad] and b"@lambda_" in b[ad]
    for ad in a:
        if a[ad] != b[ad]:
            assert b"$tek.lambda_" in b[ad]
            assert re.sub(rb"\$tek\.lambda_\d+", b"", b[ad]) == a[ad], ad
    return len(kopya)


def tara(eski, yeni):
    liste = sp.check_output(["git", "ls-files", "-z", "*.kem"]).decode().split("\0")[:-1]
    for kip in (["--llvm"], ["--llvm", "--mimari", "arm64"],
                ["--llvm", "--mimari", "x86_64-none"], ["--checkdump"]):
        say = Counter()
        for yol in liste:
            a = calistir(eski, yol, kip)
            b = calistir(yeni, yol, kip)
            assert a[:2] == b[:2], (kip, yol, a[:2], b[:2])
            say[a[0]] += 1
            if a[2] != b[2]:
                print("Fark", kip, yol, flush=True)
                assert kip == ["--llvm"] and a[0] == 0
                say["değişen"] += 1
                say["kopya"] += denetle(a[2], b[2])
        print(kip, len(liste), dict(say), flush=True)


if __name__ == "__main__":
    sinirla()
    tara(*sys.argv[1:])
