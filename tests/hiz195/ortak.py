"""185'in saatini, 187'nin girişlerini ve aynı yerel derleyiciyi kullan."""
from pathlib import Path
import os
import subprocess as sp

KOK = Path(__file__).resolve().parent
TABAN = "4f71b93e6213c630a26435891c30c462ed8d587e"
MODUL = ["json.kem", "metin.kem", "regex.kem", "paralel.kem.in"]
AYIKLA = ("-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections")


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


def paralel():
    p = kaynak("paralel.kem.in", False)
    bas = p.index("genel işlev suz_buyuk(")
    bitis = p.index("// [bas, bitis)", bas)
    return p[:bas] + oku(KOK / "suz.kem.in") + p[bitis:]


def kod(eski=False):
    parca = [kaynak(ad, eski) for ad in MODUL[:-1]]
    parca.append(kaynak(MODUL[-1], True) if eski else paralel())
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
    import nesne267
    nesne267.bagla(["-O3", "-Wno-override-module", "-Iruntime", ll, *ek,
                     "build/kdl_runtime.o", "-lm"], exe, 40)
    return exe


def bozma_parcasi(sina, bozmalar, args):
    """Tek başına çalışan kâhin tümünü, make iki ayrı dizinde yarılarını sınar."""
    import tempfile
    if args == ["--temel"]:
        return False
    if args not in (["--bozma", "0"], ["--bozma", "1"]):
        raise ValueError(args)
    with tempfile.TemporaryDirectory(dir="build", prefix="boz267-") as td:
        sina(Path(td), list(bozmalar.items())[int(args[1])::2])
    return True
