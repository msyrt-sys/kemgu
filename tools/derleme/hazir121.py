"""Kökten, testlerin kendi dosya sırasıyla ölçüm girdilerini yeniden kur."""
from pathlib import Path
import re
import subprocess as sp
import sys

sys.path.insert(0, "tests/qemu")
from surec_elf import ORTAK, KEMGU_TUTAMAC_RT  # noqa: E402

D = Path("build/oneri/taban")


def oku(p):
    with Path(p).open(encoding="utf-8", newline="") as f:
        return f.read()


def birlestir(ad, dosyalar, ayir=b""):
    yol = D / (ad + ".kem")
    yol.write_bytes(ayir.join(Path(x).read_bytes() for x in dosyalar))
    return yol


def hazirla():
    D.mkdir(parents=True, exist_ok=True)
    for n in (5000, 10000, 20000):
        sp.run([sys.executable, "test/olcum/birim_uret.py", str(n), D / f"{n}.kem"], check=True)
    s = oku("test/bm_x86_uefi_harness.sh")
    rt = re.search(r'^RT="([^"]+)"', s, re.M)[1].split()
    rt.append("runtime/kem_tahliye.kem")
    rt.extend(re.search(r'kem_os_x86_kabuk.kem\) RT="\$RT (.+?)"', s)[1].split())
    p = birlestir("comb", rt + ["test/ornekler/kem_os_x86_kabuk.kem"])
    sp.run([sys.executable, "test/x86_heap_bagla.py", p], check=True)
    ic, adet = re.subn(r'kullan test::ornekler::kem_os_betik::\{[^}]+\};',
                       lambda _: oku("test/ornekler/kem_os_betik.kem"), oku(p))
    assert adet == 1
    (D / "ic.kem").write_text(ic, encoding="utf-8", newline="")
    satir = next(s for s in oku("Makefile").splitlines()
                 if " > $(BUILD)/kem_os_comb.kem" in s and "@cat " in s)
    arm = birlestir("os", satir.split("@cat ")[1].split(" > ")[0].split())
    sp.run([sys.executable, "test/x86_heap_bagla.py", "--arm", arm], check=True)
    birlestir("masa", (*ORTAK, KEMGU_TUTAMAC_RT, "runtime/kullanici/ortak/kem_dosya_parca.kem",
                       "runtime/kullanici/x86_64/parcalar/masaustu.kem", "test/kullanici/masaustu.kem"), b"\n")


if __name__ == "__main__":
    hazirla()
