"""185'in saatini, 187'nin girişlerini ve aynı yerel derleyiciyi kullan."""
from pathlib import Path
import os
import subprocess as sp

KOK = Path(__file__).resolve().parent
TABAN = "4f71b93e6213c630a26435891c30c462ed8d587e"
MODUL = ["json.kem", "metin.kem", "regex.kem", "paralel.kem.in"]


def sinirla():
    if os.name == "posix":
        import resource
        alt, ust = resource.getrlimit(resource.RLIMIT_AS)
        limit = 2 << 30
        resource.setrlimit(resource.RLIMIT_AS, (limit if alt < 0 else min(limit, alt), ust))


def oku(p):
    return Path(p).read_text(encoding="utf-8")


def kaynak(ad, eski):
    p = "stdlib/" + ad
    return sp.check_output(["git", "show", TABAN + ":" + p]).decode() if eski else oku(p)


def kod(eski=False):
    parca = [kaynak(ad, eski) for ad in MODUL]
    if not eski:
        p = parca[-1]
        parca[-1] = p[:p.index("genel işlev suz_buyuk(")] + oku(KOK / "suz.kem.in") + p[p.index("// [bas, bitis)"):]
    for ad in ("json", "arama", "regex"):
        parca.append(oku(KOK.parent / "hiz187" / (ad + ".kem.in")))
    return "\n".join(parca)


def derle(d, ad, metin):
    kem = d / (ad + ".kem")
    kem.write_text(metin, encoding="utf-8", newline="")
    sp.run(["build/kemgu", "--check", kem], check=True, timeout=30, stdout=sp.DEVNULL)
    ll = d / (ad + ".ll")
    ll.write_bytes(sp.check_output(["build/kemgu", "--llvm", kem], timeout=30))
    return ll


def bagla(ll, *ek):
    exe = ll.with_suffix(".exe")
    sp.run(["clang", "-O3", "-Wno-override-module", "-Iruntime", ll, *ek,
            "build/kdl_runtime.o", "-lm", "-o", exe], check=True, timeout=40)
    return exe
