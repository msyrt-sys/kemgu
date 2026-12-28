"""Modül önerisinde tüm tanı akışı ve LLVM çıktısı. Derleyici girdisi dışında dosya çalıştırılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys


def ornekler():
    f = "genel işlev f() -> tam32 { ver 1; }\n"
    g = "genel işlev g() -> tam32 { ver 2; }\n"
    ana = "işlev main() -> tam32 { ver 0; }\n"
    tek = "kullan a;\n" + ana
    yield "çevrim", {"ana": tek, "a": "kullan b;\n" + f, "b": "kullan a;\n" + g}
    yield "eksik", {"ana": tek, "a": "kullan b;\n" + f}
    yield "bozuk", {"ana": tek, "a": "kullan b;\n" + f, "b": "genel işlev f( {"}
    for hata in (False, True):
        yield "elmas" + str(hata), {
            "ana": "kullan a;\nkullan b;\n" + ana,
            "a": "kullan c;\n" + f, "b": "kullan c;\n" + g,
            "c": f.replace("1", "doğru") if hata else f}
    yield "yıldız", {"ana": "kullan a::*;\n" + ana.replace("0", "f()"), "a": f}
    yield "adaş", {"ana": "kullan a::ortak olarak ilk;\nkullan b::ortak olarak ikinci;\n" + ana.replace("0", "ilk::f() + ikinci::g()"),
                   "a/ortak": f, "b/ortak": g}
    yield "sıra", {"ana": "kullan a;\nkullan b;\n" + ana,
                   "a": "kullan c;\n" + f.replace("1", "doğru"),
                   "b": g.replace("2", "doğru"), "c": f.replace("1", "doğru")}

    for n in (1, 2, 8, 17):
        yol = {f"m{i}": f"genel kullan m{i+1}::*;\n" for i in range(n)}
        yol[f"m{n}"] = f
        yol["ana"] = "kullan m0::*;\n" + ana.replace("0", "f()")
        yield "yayım" + str(n), yol
    for ad, b in [("sıra", f), ("bozuk", "genel işlev f( {"), ("çevrim", "genel kullan a::*;\n" + f)]:
        yield "yıldız-" + ad, {"ana": "kullan b;\nkullan a;\n" + ana, "a": "genel kullan b::*;\n", "b": b}
    yield "yıldız-elmas", {"ana": "kullan a;\nkullan b;\n" + ana,
                           "a": "genel kullan c::*;\n", "b": "genel kullan c::*;\n", "c": f}


def dene(yol, aday):
    for kip in ("--check", "--checkdump", "--llvm"):
        a, b = [subprocess.run([x, kip, yol], capture_output=True, timeout=45)
                for x in ("build/codegen", aday)]
        if a.returncode not in (0, 1) or (a.returncode, a.stdout, a.stderr) != (
                b.returncode, b.stdout, b.stderr):
            raise ValueError((yol, kip, [(r.returncode, r.stdout[:130], r.stderr[:200]) for r in (a, b)]))
        if kip == "--checkdump":
            tani = a.stdout.decode().strip()
    return tani


def ana(aday):
    for ad, dosyalar in ornekler():
        with TemporaryDirectory(dir="build/oneri") as td:
            for k, v in dosyalar.items():
                yol = Path(td, k + ".kem")
                yol.parent.mkdir(exist_ok=True)
                yol.write_text(v, encoding="utf-8", newline="")
            print(ad, dene(Path(td, "ana.kem"), aday), flush=True)
    yollar = subprocess.check_output(["git", "ls-files", "-z", "test/moduller/*.kem"]).decode().split("\0")
    for yol in yollar[:-1]:
        dene(yol, aday)
    print(len(yollar) - 1, "izlenen modül × 3 kip birebir")


if __name__ == "__main__":
    ana(sys.argv[1])
