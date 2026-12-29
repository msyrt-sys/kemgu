"""Ürünün LLVM çıktısında çalışan işlemleri say. Süre başarı ölçütü değildir."""
import argparse
from pathlib import Path
import platform
import re
import subprocess as sp
import tempfile

KOK = Path(__file__).resolve().parent
OLAY = {
    "oku": r"call .*@kdl\.alh?\.",
    "yaz": r"call .*@kdl\.yazh?\.",
    "yukle": r"load <\d+ x i\d+>, ptr .*, align",
    "sakla": r"store <\d+ x i\d+> .*, ptr .*, align",
    "carp": r" = mul <",
    "sec": r" = select <",
    "esit": r" = icmp eq <",
    "gorev": r"call ptr @kdl_gorev_basla_kapanis",
    "katil": r"call i64 @kdl_gorev_birlestir",
}


def oku(yol):
    return Path(yol).read_text(encoding="utf-8")


def derle(td, ad, kod, derleyici, say=True):
    kem, ll, exe = (td / (ad + "." + uz) for uz in ("kem", "ll", "exe"))
    kem.write_text(kod, encoding="utf-8", newline="")
    ir = sp.check_output([derleyici, "--llvm", kem], timeout=30).decode()
    ek = []
    if say:
        # Eşzamanlı işçilerin sayaçları kaybolmasın. Gövde dışına sayaç koyma.
        for isim, desen in OLAY.items():
            ek.append(f"@say185_{isim} = global i64 0, align 8")
            ir = re.sub(r"^.*" + desen + r".*$", lambda m:
                        f"  %say185_{isim}_{m.start()} = atomicrmw add ptr @say185_{isim}, i64 1 monotonic\n" + m[0], ir, flags=re.M)
        ir += "\n" + "\n".join(ek) + "\n"
    ll.write_text(ir, encoding="utf-8", newline="")
    sp.run(["clang", "-O3", "-Wno-override-module", ll, "build/kdl_runtime.o",
            *([KOK / "sayac.c"] if say else []), "-o", exe], check=True, timeout=30)
    return exe


def dene(exe, bekle, *args):
    p = sp.run([exe, *args], capture_output=True, check=True, timeout=5)
    gelen = list(map(int, p.stdout.split()))
    if gelen != bekle:
        i = next((i for i, (x, y) in enumerate(zip(gelen, bekle)) if x != y), min(len(gelen), len(bekle)))
        raise ValueError((exe.name, "sonuç", i, gelen[i:i+5], bekle[i:i+5]))
    s = dict(zip(OLAY, map(int, p.stderr.split()), strict=True))
    print(exe.name, len(gelen), s, flush=True)
    return s


def serit(td, derleyici):
    kod = oku(KOK / "serit.kem.in")
    w = [u*3+v if u < v else v for u, v in zip([1, 7, -4, 3], [4, 2, 1, 3])]
    bekle = [sum(w)+min(w)-max(w), *w]
    s = dene(derle(td, "serit", kod, derleyici), bekle)
    if not (s["gorev"] == s["katil"] == s["carp"] == s["sakla"] == 1 and s["yukle"] == 2):
        raise ValueError("Görev veya vektör çalışmadı")
    exe = derle(td, "komut", kod, derleyici, False)
    if list(map(int, sp.check_output([exe], timeout=5).split())) != bekle:
        raise ValueError("Sayaçsız çıktı")
    if platform.machine().lower() in ("aarch64", "arm64"):
        asm = sp.check_output(["llvm-objdump", "-d", "--disassemble-symbols=serit185", exe]).decode()
        for desen in (r"ldr\s+q", r"str\s+q", r"mul\s+v", "addv", "sminv", "smaxv"):
            if not re.search(desen, asm):
                raise ValueError(("NEON", desen))
        print("ARM64 NEON OK")


def matris(td, derleyici):
    kod = oku("stdlib/paralel.kem.in") + oku(KOK / "matris.kem.in")
    exe = derle(td, "matris", kod, derleyici)
    p = sp.run([exe, "tasma"], capture_output=True, timeout=5)
    if not p.returncode or b"sonuc donus tipine sigmiyor (mat_carp)" not in p.stderr:
        raise ValueError("Geniş çarpımda taşma")
    bekle = [0]*(8*17) + [-2**31, 1-2**31]
    for m, n, p in [(3, 5, 7), (11, 129, 35), (256, 256, 128)]:
        a = [(i*37+5) % 47-21 for i in range(m*n)]
        b = [(i*13+7) % 31-16 for i in range(n*p)]
        # Sağ sütunlar 31'de bir tekrar eder.
        sutun = [b[j::p] for j in range(min(31, p))]
        for i in range(m):
            satir = a[i*n:i*n+n]
            deger = [sum(x*y for x, y in zip(satir, col)) for col in sutun]
            bekle.extend(deger[j % 31] for j in range(p))
        bekle.extend([a[-1], b[-1]])
    s = dene(exe, bekle)
    if not (s["carp"] == 11*129*2 + 256*256*8 and s["gorev"] == s["katil"] == 1
            and s["oku"] < 900000 and s["sakla"] == 129*2 + 11*2*2 + 2*256*8 + 256*8*2):
        raise ValueError(("Panel, çarpma veya görev", s))


def sirala(td, derleyici):
    def dizi(n):
        a = [((i*1664525+1013904223+2**31) % 2**32)-2**31 if i % 5 else 17 for i in range(n)]
        if n >= 3:
            a[1:3] = [-2**31, 2**31-1]
        return sorted(a)

    kod = oku("stdlib/paralel.kem.in") + oku(KOK / "sirala.kem.in")
    exe = derle(td, "sirala", kod, derleyici)
    s = dene(exe, dizi(4097), "genel")
    if not 0 < s["oku"] < 16*4097 or s["gorev"]:
        raise ValueError(("Birleştirme başları", s))
    bekle = []
    for i in range(81):
        bekle.extend(sorted(i//3**j % 3 for j in range(4)))
    for n in (0, 1, 3, 5, 255, 256, 257, 262145):
        bekle.extend(dizi(n))
    s = dene(exe, bekle)
    if not (s["gorev"] == s["katil"] == 3 and s["sakla"] == 81+262145//16
            and s["sec"] >= 3*81 and 12*262145 <= s["yaz"] < 13*262145):
        raise ValueError(("Ağ, taban veya paralel birleştirme", s))


def grup(td, derleyici):
    kod = "kullan stdlib::tablo::*;\n" + oku("stdlib/gruplu.kem.in") + oku(KOK / "grup.kem.in")
    bekle = []
    for n in [1, 15, 16, 17, 31, 32, 33, 128, 257]:
        t, x = {}, 185
        for i in range(2048):
            x = (x*73 + 29) % 10007
            k = i - n//2 if i < n else x % (2*n+1) - n
            if i == n:
                k = -2**31
            if i == n+1:
                k = 2**31-1
            if i < n+2 or i % 5 < 2:
                rc = 0 if k in t else (1 if len(t) < n else -1)
                if rc >= 0:
                    t[k] = i
            elif i % 5 == 2:
                rc = int(t.pop(k, None) is not None)
            elif i % 5 == 3:
                rc = t.get(k, -1)
            else:
                rc = int(k in t)
            bekle.append(rc)
            if i % 31 == 0:
                bekle.append(len(t))
    bekle.extend(dict.fromkeys([-1, 2, 2, -1, 3, -2**31, 2**31-1, 3]))
    bekle += [1]*32 + [0, 1, -1, 42]
    exe = derle(td, "grup", kod, derleyici)
    yok = dene(exe, [1024], "yok")
    if yok["oku"] > 2500 or yok["esit"] < 2*16*1024:
        raise ValueError(("Yok aramasında eleme", yok))
    s = dene(exe, bekle)
    if not (s["esit"] > 110000 and s["yukle"] > 71000 and s["sec"] > 31000):
        raise ValueError(("Grup sayacı", s))


DENEY = [serit, matris, sirala, grup]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--derleyici", default="build/kemgu")
    ap.add_argument("ad", nargs="*")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(dir="build", prefix="hiz185-") as d:
        deneyler = {f.__name__: f for f in DENEY}
        for ad in a.ad or deneyler:
            deneyler[ad](Path(d), a.derleyici)
    print("HIZ185 OK")


if __name__ == "__main__":
    main()
