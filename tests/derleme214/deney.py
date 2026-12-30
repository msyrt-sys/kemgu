"""G632 ve G652 örnekleri. İki derleyicinin ürettiği programları aynı CPU'da ölç."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def tablo(n, tekrar):
    sayilar = ", ".join(str(i + 1) for i in range(n))
    return f"""işlev oku(i: tam32) -> tam32 {{
    değişken d: Dizi<tam32> = [{sayilar}];
    ver d[i % {n}];
}}
işlev main() -> tam32 {{
    değişken i: tam32 = 0;
    değişken t: tam32 = 0;
    iken i < {tekrar} {{ t = t + oku(i); i = i + 1; }}
    yazdir_tam(t); ver 0;
}}""", sum(i % n + 1 for i in range(tekrar))


def metin(n, tekrar):
    return f"""işlev yap(n: tam32) -> metin {{
    değişken d: Dizi<tam8> = dizi_olustur(n);
    değişken i: tam32 = 0;
    iken i < n {{ dizi_ekle(d, 65 olarak tam8); i = i + 1; }}
    ver metin_baytlardan(d, 0, dizi_boyut(d));
}}
işlev main() -> tam32 {{
    değişken i: tam32 = 0;
    değişken t: tam32 = 0;
    iken i < {tekrar} {{ t = t + metin_uzunluk(yap({n})); i = i + 1; }}
    yazdir_tam(t); ver 0;
}}""", n * tekrar


def ana(ikili):
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    for deney, boylar in [(tablo, [(768, 15000), (64, 150000), (8, 600000)]),
                          (metin, [(4096, 12000), (65536, 800), (256, 180000)])]:
        for n, tekrar in boylar:
            with tempfile.TemporaryDirectory(dir="build", prefix="deney214-") as tmp:
                d = Path(tmp)
                kod, bek = deney(n, tekrar)
                p = d / "is.kem"
                p.write_text(kod, encoding="utf-8", newline="")
                olcum = {}
                for i, der in enumerate(ikili):
                    ir = subprocess.check_output([der, "--llvm", "--tahliye", p])
                    x = d / str(i)
                    subprocess.run(["clang", "-O2", "-x", "ir", "-", "-x", "none", "build/kdl_runtime.o",
                                    "-o", x], input=ir, check=True)
                    olcum[x] = []
                for i in range(7):
                    for x in list(olcum)[::(-1)**i]:
                        with (d / "cikti").open("w+b") as f:
                            r = subprocess.Popen([x], stdout=f)
                            _, durum, guc = os.wait4(r.pid, 0)
                            r.returncode = os.waitstatus_to_exitcode(durum)
                            f.seek(0)
                            if r.returncode or f.read() != f"{bek}\n".encode():
                                raise ValueError((deney.__name__, n, x, r.returncode, bek))
                            olcum[x].append((1000 * (guc.ru_utime + guc.ru_stime), guc.ru_maxrss))
                for der, sonuc in zip(ikili, olcum.values()):
                    print(deney.__name__, n, tekrar, der, min(t for t, _ in sonuc),
                          max(b for _, b in sonuc), flush=True)


if __name__ == "__main__":
    ana(sys.argv[1:])
