"""Tanım ile ölçümü ayrı tut. Yalnız kaydedilmiş üçlü gözlem tanınır."""
from pathlib import Path
import tempfile

from tanik import DER, kos

MADDE = "DT-MOD-002.24"
KAYNAK = """kullan m; kullan n;
işlev main() -> tam32 {
    eşleş m::V::A { n::V::A => {} _ => {} }
    ver 0;
}
"""
MODUL = "genel çeşit V { A }".encode()


def olc(dizin, ek):
    ana = dizin / "ana.kem"
    ana.write_bytes(KAYNAK.encode())
    (dizin / "m.kem").write_bytes(MODUL)
    (dizin / "n.kem").write_bytes(MODUL + ek)
    c, d, ir = (kos(DER, kip, ana) for kip in ("--check", "--checkdump", "--llvm"))
    if (c.returncode == 0 and c.stdout.startswith(b"OK:") and not c.stderr
            and (d.returncode, d.stdout, d.stderr) == (0, b"OK\n", b"")
            and not ir.returncode and b"define " in ir.stdout and not ir.stderr):
        return "kabul"
    if (c.returncode == 1 and c.stderr.count(b"hata[") == 1 and b"hata[T001]" in c.stderr
            and (d.returncode, d.stdout, d.stderr) == (0, b"T001\t3\t23\n", b"")
            and (ir.returncode, ir.stdout, ir.stderr) == (1, b"", b"T001 3 23\n")):
        return "T001"
    raise ValueError(f"C239-001 beklenmeyen sonuç {c.returncode} {d.stdout!r} {ir.returncode}")


def ayir(ayni, farkli):
    if (ayni, farkli) != ("kabul", "T001"):
        raise ValueError(f"C239-001 değişti, kaydı inceleyin {ayni}, {farkli}")
    return ("T001", ayni)


def dene():
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        sonuc = ayir(olc(dizin, b""), olc(dizin, b"\n"))
    print(f"C239-001 · {MADDE} aynı içerik kabul, bir LF farkıyla T001")
    return sonuc


if __name__ == "__main__":
    dene()
