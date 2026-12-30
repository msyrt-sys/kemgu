"""Tek CPU'da ön yüz ve IR üretimi. Kökten sinirli.sh ile çalıştırılır."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, "tests/qemu")
import surec_elf as elf


def girdiler(d, kaynak):
    yield "codegen", ["--llvm", "--tahliye", kaynak], 0
    for p in sorted(Path("test/kullanici").glob("*.kem"), key=lambda x: -x.stat().st_size)[:5]:
        # ELF tarifinin birleşik kaynağını kullan, bağlantı öncesinde dur.
        def al(derleyici, yol, birlesik, ham, ir, nesne, cikti, *args):
            cikti.write_bytes(birlesik.read_bytes())

        hedef = d / p.name
        with patch.object(elf, "derlemeyi_yurut", al), patch.object(elf, "onbellek_acik", return_value=False):
            elf.derle("build/kemgu", p, hedef)
        ek = ["--tahliye"] if p.stem in elf.TAHLIYELI else []
        yield p.stem, ["--llvm", *ek, "--mimari", "x86_64-none", hedef], 0
    for n in (1000, 2000, 4000, 8000):
        p = d / f"t{n}.kem"
        p.write_text("işlev main() -> tam32 {\n" + "  yok;\n" * n + " ver 0;\n}\n",
                     encoding="utf-8", newline="")
        yield p.stem, ["--check", p], n


def olc(komut, n, d):
    with (d / "cikti").open("w+b") as f, (d / "hata").open("w+b") as h:
        # Python üst sürecinin yüksek su izini taşımamak için küçük bir ara süreç.
        p = subprocess.Popen(["/usr/bin/time", "-o", d / "rss", "-f", "%M", *komut], stdout=f, stderr=h)
        _, durum, r = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(durum)
        f.seek(0)
        h.seek(0)
        c, e = f.read(), h.read()
        if (p.returncode != int(n > 0) or (n and e.count(b"hata[T002]") != n)
                or (not n and b"define " not in c)):
            raise ValueError((komut, p.returncode, c[:100], e[:300]))
        veri = c, e.replace(os.fsencode(d), b"DIR")
        return (r.ru_utime + r.ru_stime) * 1000, int((d / "rss").read_bytes().splitlines()[-1]), tuple(hashlib.sha256(y).hexdigest() for y in veri)


def ana():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("ikili", nargs="+")
    a.add_argument("--kaynak", default="selfhost/codegen.kem")
    a.add_argument("--cpu", type=int, default=max(os.sched_getaffinity(0)))
    a.add_argument("--tur", type=int, default=5)
    o = a.parse_args()
    os.sched_setaffinity(0, {o.cpu})
    print("CPU", o.cpu, "tur", o.tur, "ms(min) KiB(max) SHA256")
    with tempfile.TemporaryDirectory(prefix="olc214-", dir="build") as tmp:
        d = Path(tmp)
        for ad, ek, n in girdiler(d, o.kaynak):
            sure = {x: [] for x in o.ikili}
            izler = {}
            for i in range(o.tur):
                for x in o.ikili[::(-1)**i]:
                    ms, rss, ozet = olc([x, *ek], n, d)
                    # G632 kendi kaynağındaki sabit tabloyu da dönüştürür.
                    # İkililer arasında kullanıcı IR'ı ve tanıların iki akışı birebir kalmalı.
                    anahtar = x if ad == "codegen" else ad
                    if izler.setdefault(anahtar, ozet) != ozet:
                        raise ValueError((ad, x, "çıktı farkı"))
                    sure[x].append((ms, rss))
            for x, s in sure.items():
                print(ad, x, f"{min(t for t, _ in s):.3f}", max(r for _, r in s),
                      izler[x if ad == "codegen" else ad][int(n > 0)], flush=True)


if __name__ == "__main__":
    ana()
