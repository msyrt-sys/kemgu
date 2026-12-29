"""Deneylerin her birini ayrı geçici dizinde, gerçek KEMGU IR'sinden kur."""
from pathlib import Path
import subprocess as sp

KOK = Path(__file__).resolve().parent
TABAN = "29288a01d"


def oku(p):
    return p.read_text(encoding="utf-8")


def derle(d, ad, eski=False, say=False, boz=None, kosucu="kos.c"):
    # Tabanda alt dizgi araması yalnız metin modülündeydi.
    modul = {"kesir": "json", "arama": "metin" if eski else "regex"}.get(ad, ad)
    p = Path("stdlib") / (modul + ".kem")
    kaynak = (sp.check_output(["git", "show", TABAN + ":" + p.as_posix()]).decode()
              if eski else oku(p))
    if boz:
        once, sonra = boz
        if kaynak.count(once) != 1:
            raise ValueError(once)
        kaynak = kaynak.replace(once, sonra)
    ek = KOK / (ad + (".eski" if eski else "") + ".kem.in")
    if not ek.exists():
        ek = KOK / (ad + ".kem.in")
    isim = ad + ("_eski" if eski else "_yeni")
    kem = d / (isim + ".kem")
    kem.write_text(kaynak + "\n" + oku(ek), encoding="utf-8", newline="")
    sp.run(["build/kemgu", "--check", kem], check=True, timeout=20, stdout=sp.DEVNULL)
    ir = sp.check_output(["build/kemgu", "--llvm", kem], timeout=20).decode()
    if say:
        ir = say(ir)
    ll = d / (isim + ".ll")
    ll.write_text(ir, encoding="utf-8", newline="")
    exe = d / (isim + ".exe")
    sp.run(["clang", "-O3", "-Wno-override-module", "-Iruntime", "-D" + ad.upper(),
            ll, KOK / kosucu, "build/kdl_runtime.o", "-lm", "-o", exe],
           check=True, timeout=25)
    return exe
