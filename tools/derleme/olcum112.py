"""Linux CPU/RSS ölçümü. Kısa kapıda süre ölçülmez."""

import argparse
import filecmp
import os
import subprocess
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from deney112 import EKLER, RT, hazirla, nesne, oku
from dilsinama110_ortak import SINIR, derle
from dilsinama110_program import ADLAR, c_derle, veri


def buyut(ad):
    b = veri(ad, True)
    if ad == "zamanlayici":
        return b"".join(f"{i} {11+i%6} {i%5} {i+20}\n".encode() for i in range(10000))
    if ad == "depo":
        # Açık işlemle biten son parçayı yalnız bir kez kullan.
        a, z = b.index(b"list -2 3"), b.index(b"list -128")
        return b[:a] + b[a:z] * 1180 + b[z:]
    if ad == "ifade":
        b = b.replace(b" # yorum", b"").replace(b" ", b"")
    return b * {"ifade": 2050, "bicim": 820, "sikistir": 310, "renk": 720}[ad]


def kosum(d, cpu, ad, kip, x, g, ek=()):
    ol = d / "sure.txt"
    ol.unlink(missing_ok=True)
    yol = d / (kip + ".son")
    yol.unlink(missing_ok=True)
    arg = [x, g, *ek]
    if ad in ("depo", "sikistir"):
        arg.append(yol)
    komut = [SINIR, "taskset", "-c", str(cpu), d / "sure_c", ol, *arg]
    out = d / (kip + ".out")
    with out.open("wb") as f:
        subprocess.run(komut, stdout=f, check=True, timeout=300)
    for p in [out, yol] if ad in ("depo", "sikistir") else [out]:
        ref = d / ("ilk" + p.suffix)
        if not ref.exists():
            p.rename(ref)
        else:
            filecmp.clear_cache()
            if not filecmp.cmp(p, ref, shallow=False):
                raise ValueError((ad, kip, p.suffix))
            p.unlink()
    return tuple(map(int, oku(ol).split()))


def olc(d, cpu, ad, ikili, g, ek=()):
    print(ad, g.stat().st_size, cpu, flush=True)
    ham = {k: [] for k in ikili}
    for i in range(5):
        for k in (reversed(ikili) if i % 2 else ikili):
            t, b = kosum(d, cpu, ad, k, ikili[k], g, ek)
            print(ad, i, k, t, b, flush=True)
            ham[k].append((t, b))
    for k, v in ham.items():
        t, b = zip(*v)
        print("SON", ad, k, min(t), median(t), max(t), median(b), flush=True)


def ana(cpu, adlar):
    if cpu not in os.sched_getaffinity(0):
        raise ValueError(cpu)
    with TemporaryDirectory(dir="build", prefix="ol112-") as td:
        kok = Path(td)
        rt = nesne(kok, "rt", oku(RT) + "\n" + oku(EKLER / "deney112.inc"))
        for ad in adlar:
            d = kok / ad
            d.mkdir()
            c_derle(d, "sure")
            g = d / "girdi"
            ek = ()
            if ad == "bos":
                g.touch()
                (d / "bos.c").write_text("int main(void){return 0;}", encoding="utf-8")
                subprocess.run(["clang", "-O2", d / "bos.c", "-o", d / "bos"], check=True)
                ikili = {"C": d / "bos", "K": derle(d, "işlev main() -> tam32 { ver 0; }", "k")}
            elif ad in ADLAR:
                g.write_bytes(buyut(ad))
                if g.stat().st_size > 256 * 1024**2:
                    raise ValueError(ad)
                ikili = hazirla(d, ad, rt)
            else:
                from kucuk112 import kucuk
                ikili, ek = kucuk(d, ad, rt, g, True)
            olc(d, cpu, ad, ikili, g, ek)
            for p in (g, *d.glob("ilk.*")):
                p.unlink()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cpu", type=int, default=min(os.sched_getaffinity(0)))
    ap.add_argument("adlar", nargs="*")
    a = ap.parse_args()
    ana(a.cpu, a.adlar or ["bos", *ADLAR, "akis", "dizi", "birlesim", "sozluk", "sirala"])
