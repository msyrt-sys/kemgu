"""Depo kökünde, 2 GiB systemd kapsamında, tek hızlı çekirdekte çalıştırılır."""
import argparse
from pathlib import Path
import re
import resource
import statistics
import subprocess as sp

BELGE = Path("docs/drivers/codex121")
TABAN = Path("build/oneri/taban")


def calistir(komut, **sec):
    return sp.run(komut, check=True, timeout=120, **sec)


def derle(d, derleyici, kaynak, ad, asan=False):
    ir = calistir([derleyici, "--llvm", kaynak], stdout=sp.PIPE).stdout
    hedef = d / ad
    hedef.unlink(missing_ok=True)
    if asan:
        # clang hazır IR'a kendiliğinden sanitize_address niteliğini eklemiyor.
        ir = re.sub(rb"^(define .*?)\{\s*$", rb"\1sanitize_address {", ir, flags=re.M)
        ek = ["-O1", "-fsanitize=address", TABAN / "as.o"]
    else:
        ek = ["-O3", "-Rpass=loop-vectorize", "-Rpass-missed=loop-vectorize",
              "-Rpass-analysis=loop-vectorize", TABAN / "rt.o"]
    ll = hedef.with_suffix(".ll")
    ll.write_bytes(ir)
    with hedef.with_suffix(".rapor").open("wb") as f:
        calistir(["clang", ll, *ek, "-o", hedef], stderr=f)
    if asan and b"__asan_report_load" not in calistir(["nm", hedef], stdout=sp.PIPE).stdout:
        raise RuntimeError("ASan yükleme denetimi bulunamadı")
    return hedef


def sinir(d, derleyici, ad):
    hedef = derle(d, derleyici, BELGE / "sinir.kem", ad, True)
    for i in range(5):
        x = sp.run([hedef] + ["x"] * i, capture_output=True, timeout=20)
        bek = (-6, b"", "PANIK: dizi sınır ihlali (i=3, boyut=3)\n".encode()) if i else (
            0, b"2147483647\n-2\n36\n1024\n", b"")
        if (x.returncode, x.stdout, x.stderr) != bek:
            raise RuntimeError((ad, i, x.returncode, x.stdout, x.stderr))
    print(ad, "sınır 5/5")


def sure():
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime


def olc(cift, bek=None, tekrar=1):
    sonuc = [[], []]
    for j in range(7):
        for i in ([1, 0] if j % 2 else [0, 1]):
            bas = sure()
            for _ in range(tekrar):
                c = calistir(cift[i], capture_output=True)
                if bek is None:
                    bek = (c.stdout, c.stderr)
                if (c.stdout, c.stderr) != bek:
                    raise RuntimeError("Çıktı farkı")
            sonuc[i].append((sure() - bas) * 1000 / tekrar)
    oran = statistics.median(sonuc[0])
    print("ms", [(round(min(l), 3), round(statistics.median(l), 3)) for l in sonuc],
          "kazanç %", round(100 * (1 - statistics.median(sonuc[1]) / oran), 2) if oran else "çözünürlük altında")


def ses(d, derleyici):
    for ad, c in zip(("eski", "yeni"), ("build/codegen", derleyici)):
        sinir(d, c, ad + "_sinir")
    for ad, satir in [("tam", ""), ("sabit", "sabit_blok(a);"), ("ayri", "temizle(a, 65536);"),
                      ("topla", "karistir(a, b, c, 65536);"), ("carp", "kazanc(b, 3, 65536);"),
                      ("kare", "enerji(a, b, 65536);")]:
        s = (BELGE / "ses.kem").read_text(encoding="utf-8")
        if satir:
            s = s[:s.index("        sabit_blok(a);")] + "        " + satir + "\n" + s[s.index("        ozet ="):]
        if ad == "carp":
            s = s.replace("a[tur * 61]", "b[tur * 61]")
        kaynak = d / (ad + ".kem")
        kaynak.write_text(s, encoding="utf-8")
        cift = [[derle(d, c, kaynak, ad + str(i))] for i, c in enumerate(("build/codegen", derleyici))]
        print(ad, end=" ", flush=True)
        toplam = sum(((i % 4096 - 2048 + i % 1536 - 768) * 2)**2 for i in range(0, 1024*61, 61))
        olc(cift, (f"{toplam}\n".encode(), b"") if ad == "tam" else None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dizin", type=Path)
    a = p.parse_args()
    ses(a.dizin, a.dizin / "k")
