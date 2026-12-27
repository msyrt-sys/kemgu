"""Kitap kapısında dosya programlarını kaynaklarından tip denetimine geçir."""

from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ortak import DER, kos, oku
from dilsinama110_program import ADLAR
from program113 import PROGRAMLAR


def denetle(d):
    # Geçici birleştirme, stdlib'in kendi davranış kapısındaki modül düzenidir.
    kok = Path("test/stdlib/dalga110")
    ortak = oku(kok / "ortak.kem")
    adet = 0
    for p in sorted(kok.glob("*.kem")):
        if p.name == "ortak.kem":
            continue
        s = oku(p)
        if p.stem not in ("uyum", "ek", "satir"):
            s = oku(Path("stdlib") / p.name) + "\n" + s
        if "işlev sına(" in s:
            s += "\n" + ortak
        f = d / p.name
        f.write_text(s, encoding="utf-8")
        kos([DER, "--check", f])
        adet += 1

    dosyalar = sorted(Path("test/programlar110").glob("*.kem"))
    if {p.stem for p in dosyalar} != set(ADLAR) | set(PROGRAMLAR):
        raise ValueError("Program listesi ve KEMGU kaynakları farklı")
    dosyalar.extend(Path("test/dilsinama110").glob("*.kem"))
    dosyalar.extend(Path("test/dilsinama110/acik").glob("*.kem"))
    for p in dosyalar:
        kos([DER, "--check", p])
    print(f"Dalga 110: {adet} kitaplık örneği, {len(dosyalar)} program ve modül OK")


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        denetle(Path(td))
