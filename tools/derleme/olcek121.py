"""--check ve --llvm için geometrik boyutlar ve kullanıcı süresi."""
import math
from pathlib import Path
import resource
import statistics
import subprocess as sp
import sys

BOYLAR = {"dizi": 4, "cikarim": 5, "cagri": 4, "yapi": 16, "ve": 64, "veya": 64,
          "cesit": 125, "alan": 250, "islev": 1250}


def ornek(ad, n):
    on = govde = ""
    if ad == "dizi":
        govde = "değişken a: " + "Dizi<"*n + "tam32" + ">"*n + " = " + "["*n + "1" + "]"*n + ";"
    if ad == "cikarim":
        govde = "değişken a = " + "["*n + "1" + "]"*n + ";"
    if ad == "cagri":
        on = "işlev f(x: tam32) -> tam32 { ver x; }"
        govde = "değişken a = " + "f("*n + "1" + ")"*n + ";"
    if ad == "yapi":
        tip, x = "tam32", "1"
        for i in range(n):
            on += f"yapı Y{i} {{ a: {tip}; }}\n"
            tip, x = f"Y{i}", f"Y{i} {{ a: {x} }}"
        govde = f"değişken a: {tip} = {x};"
    if ad in ("ve", "veya"):
        govde = "değişken a = " + f" {ad} ".join(["doğru"] * n) + ";"
    if ad == "cesit":
        on = "çeşit C { " + ", ".join(f"V{i}" for i in range(n)) + " }"
    if ad == "alan":
        on = "yapı Y { " + "".join(f"a{i}: tam32; " for i in range(n)) + "}"
    if ad == "islev":
        on = "".join(f"işlev f{i}() -> tam32 {{ ver {i}; }}\n" for i in range(n))
    return on + "\nişlev main() -> tam32 { " + govde + " ver 0; }\n"


def olc(kip, dosya):
    def cpu():
        return resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    # Tek süreç 0 kullanıcı süresi verebilir. Aynı boyuttan bir demet ölç.
    tekrar = 1 if dosya.name.startswith(("islev", "ic")) else 12
    t = cpu()
    for _ in range(tekrar):
        x = sp.run(["build/codegen", kip, dosya], capture_output=True, timeout=25)
        if dosya.stem == "cesit500":
            if x.returncode != 1 or b"T052" not in x.stderr + x.stdout:
                raise ValueError("T052 bekleniyordu")
        elif x.returncode or not x.stdout:
            raise ValueError((x.returncode, x.stderr[:240], x.stdout[:120]))
    return (cpu() - t) * 1000 / tekrar


def cagri(d):
    for kip in ("--check", "--llvm"):
        zamanlar = {n: [] for n in range(13, 21)}
        for i in range(7):
            for n in list(zamanlar)[::(-1 if i % 2 else 1)]:
                yol = d / f"ic{n}.kem"
                yol.write_text(ornek("cagri", n), encoding="utf-8")
                zamanlar[n].append(olc(kip, yol))
        print(kip, [(n, min(a), statistics.median(a)) for n, a in zamanlar.items()])


def main(d):
    d.mkdir(parents=True, exist_ok=True)
    eksik = []
    for ad, n in BOYLAR.items():
        yollar = []
        for k in (n, n*2, n*4):
            f = d / f"{ad}{k}.kem"
            f.write_text(ornek(ad, k), encoding="utf-8")
            yollar.append(f)
        for kip in ("--check", "--llvm"):
            sureler = [[], [], []]
            try:
                for j in range(7):
                    for i in ([2, 1, 0] if j % 2 else [0, 1, 2]):
                        sureler[i].append(olc(kip, yollar[i]))
                m = list(map(statistics.median, sureler))
                print(ad, n, kip, [(round(min(a), 3), round(b, 3)) for a, b in zip(sureler, m)],
                      round(math.log(m[-1] / m[0], 4), 2), flush=True)
            except (ValueError, sp.TimeoutExpired, ZeroDivisionError) as hata:
                print(ad, kip, "ölçülemedi", hata, flush=True)
                eksik.append((ad, kip))
    if eksik:
        raise RuntimeError(f"Eksik ölçüler: {eksik}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
    cagri(Path(sys.argv[1]))
