"""H0 kapısı. Öneriyi ayrı kopyada uygular, grafikleri çağrı sayılarıyla sınar."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from olcum import AILE, aile, kur, say, yaz

KAYNAK = Path("selfhost/codegen.kem")
YAMA = Path("docs/drivers/codex130/P130_01.patch")


def hazirla(d, yama):
    (d / "selfhost").mkdir()
    for p in [KAYNAK, Path("selfhost/konak.kem")]:
        shutil.copyfile(p, d / p)
    komut = ["git", "apply", "--directory=" + os.path.relpath(d)]
    if subprocess.run([*komut, "--check", yama], capture_output=True).returncode == 0:
        subprocess.run([*komut, yama], check=True)
        print("Yama geçici kopyaya uygulandı.", flush=True)
    else:
        subprocess.run([*komut, "--check", "--reverse", yama], check=True)
        print("Yama kaynakta zaten var.", flush=True)


def derle(d):
    ll = d / "aday.ll"
    with ll.open("wb") as f:
        subprocess.run(["build/codegen", "--llvm", "--tahliye", d / KAYNAK],
                       stdout=f, check=True, timeout=45)
    return kur(d, ll)


def olc(x, d, ad, p, tani=b"OK\n"):
    yol = yaz(d / ad, p)
    r = subprocess.run([x, "--checkdump", yol], capture_output=True, check=True, timeout=10)
    if r.stdout != tani:
        raise ValueError((ad, tani, r.stdout[:200]))
    deger = say(r.stderr)[:-2]
    if deger[:3] != [len(p)] * 3:
        raise ValueError((ad, "dosya başına bir kez", len(p), deger))
    # Adaş türler ikinci, nitelikli imza dizinini gerektirir.
    hazirlik = (len(p) - 1) * (2 if ad == "adaş" else 1)
    if deger[5] != hazirlik:
        raise ValueError((ad, "modül başına bağlamda bir imza hazırlığı", hazirlik, deger))
    return deger


def grafik(ad, n):
    if ad == "çağrı":
        p = aile("zincir", n)
        for i in range(1, n):
            p[f"m{i}"] = p[f"m{i}"].replace(f"ver {i};", f"ver m{i-1}::f{i-1}();")
        return p
    if ad == "yayım":
        p = {f"m{i}": f"genel kullan m{i+1}::*;\n" for i in range(n)}
        p[f"m{n}"] = "genel işlev f() -> tam32 { ver 1; }\n"
        p["ana"] = "kullan m0::*;\nişlev main() -> tam32 { ver f(); }\n"
        return p
    return aile(ad, n)


def llvm_olc(x, d, ad, n):
    p = grafik(ad, n)
    yol = yaz(d / ("llvm-" + ad + str(n)), p)
    # Kaynak dosyaların ardından birleşik metin için bir ek geçiş var.
    arg = ["--llvm", yol]
    a = subprocess.run(["build/codegen", *arg], capture_output=True, check=True, timeout=10)
    b = subprocess.run([x, *arg], capture_output=True, check=True, timeout=10)
    v = say(b.stderr)[:3]
    if not a.stdout or a.stderr or a.stdout != b.stdout or v != [len(p), len(p)+1, len(p)+1]:
        raise ValueError(("llvm-" + ad, n, len(p), v, a.stdout == b.stdout))


def denetle(x, d):
    for ad in (*AILE, "çağrı", "yayım"):
        # Dört kat boyut. Elmasın her katta iki çıkışı vardır.
        cift = []
        for n in (16, 64):
            p = grafik(ad, n)
            v = olc(x, d, ad + str(n), p)
            # Bir kenar en çok ana ve kendi gövde denetiminde yükleme ister.
            kenar = sum(s.count("kullan ") for s in p.values())
            if not len(p)-1 <= v[3] <= 2*len(p) or not v[3] <= v[4] <= 2*kenar:
                raise ValueError((ad, n, "imza veya yükleme sınırı", v))
            cift.append(v)
        a, b = cift
        # Yükleme sayısı kenar sayısıyla sınandı. Zincirde 2N-1 imza
        # dört kat boyda 4*(2N-1)+3 eder.
        if any(y > 4*x0 + 3 for x0, y in zip(a[:4], b[:4])):
            raise ValueError((ad, "doğrusal sınır", a, b))
        print(ad, a, "→", b, flush=True)
    for ad in (*AILE, "çağrı", "yayım"):
        for n in (16, 64):
            llvm_olc(x, d, ad, n)
    adas = {"ana": "kullan a;\nkullan b;\nişlev main() -> tam32 { ver 0; }\n",
            "a": "genel yapı S { n: tam32; }", "b": "genel yapı S { z: tam64; }"}
    olc(x, d, "adaş", adas)
    # T020 satır ve bayt sütunu 'ver' sözcüğünün yeridir.
    p = grafik("çağrı", 4)
    p["m0"] = p["m0"].replace("ver 0", "ver doğru")
    satir = p["m0"].splitlines()[0]
    olc(x, d, "bozuk", p, f"T020\t1\t{satir.encode().index(b'ver') + 1}\n".encode())


def ana(yama):
    bas = monotonic()
    Path("build/oneri").mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir="build/oneri", prefix="modul130-") as td:
        d = Path(os.path.relpath(td))
        hazirla(d, yama)
        denetle(derle(d), d)
    print(f"MODULHIZ130 OK · 8 grafik × 2 boy × 2 kip, adaş ve tanı · {monotonic()-bas:.2f} s")


if __name__ == "__main__":
    ana(Path(sys.argv[1]) if len(sys.argv) > 1 else YAMA)
