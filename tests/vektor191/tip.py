"""Tek değişiklikli ret örnekleri ve karşılarındaki geçerli programlar."""
import re
import subprocess as sp

import islemler


def ciftler():
    v = "vektör<dtam8, 16>"
    m = "vektör<mantıksal, 16>"
    for yanlis in ("vektör<dtam8, 8>", "vektör<tam8, 16>"):
        yield "T001", f"işlev dene(a: {v}, b: TIP) {{ değişken x = vektor_tablo(a, b); }}", v, yanlis
    yield "T001", "işlev dene(a: TIP) { değişken x = vektor_maske(a); }", m, v
    for ad in ("vektor_ve_azalt", "vektor_veya_azalt"):
        yield "V009", f"işlev dene(a: TIP) {{ değişken x = {ad}(a); }}", m, v
    yield "V002", "işlev dene(a: vektör<tam32, TIP>) {}", "4", "3"
    for yanlis in ("metin", "sabitsüre<tam32>"):
        yield "V001", "işlev dene(a: vektör<TIP, 4>) {}", "tam32", yanlis
    yield "CT002", f"işlev dene(a: {v}, i: TIP) {{ değişken x = vektor_eleman(a, i); }}", "tam32", "sabitsüre<tam32>"
    yield "CT003", f"işlev dene(a: {v}, i: TIP) {{ değişken x = vektor_tablo(a, i); }}", v, "sabitsüre<tam32>"
    yield "E004", "işlev dene(a: tam64) { değişken x = a olarak TIP; }", "tam32", "tam8"


def denetle(td, derleyici, liste, onek):
    yol = td / "tip.kem"
    for no, (kod, taslak, iyi, bozuk) in enumerate(liste, 1):
        if taslak.count("TIP") != 1 or iyi == bozuk:
            raise ValueError(taslak)
        for tip in (iyi, bozuk):
            kaynak = onek + taslak.replace("TIP", tip) + "\n"
            yol.write_text(kaynak, encoding="utf-8", newline="")
            for kip in ("--check", "--llvm"):
                p = sp.run([derleyici, kip, yol], capture_output=True, timeout=10)
                if tip == iyi:
                    p.check_returncode()
                    if kip == "--llvm" and b"@dene(" not in p.stdout:
                        raise ValueError("Olumlu işlev üretilmedi")
                else:
                    desen = r"hata\[(\w+)\]" if kip == "--check" else r"^(\w+) \d+ \d+$"
                    tani = re.findall(desen, p.stderr.decode("utf-8"), re.M)
                    if p.returncode != 1 or tani != [kod] or (kip == "--llvm" and p.stdout):
                        raise ValueError((no, kip, kod, p.returncode, tani, p.stderr[:180]))
    print(f"Tip denetimi {no} olumlu/bozuk çift, iki kip.")


def sina(td, derleyici):
    denetle(td, derleyici, ciftler(), islemler.temel())
    # Bu retler kaynak üretecine aittir. Derleyicinin indis tanısı olarak sayılmaz.
    for dizin in ([0, 1, 2], [0, 1, 2, 4], [-1, 1, 2, 3], [0, 1, "i", 3]):
        try:
            islemler.karistir("dene", "tam32", 4, dizin)
        except ValueError:
            continue
        raise ValueError(f"Geçersiz sabit seçim kabul edildi {dizin}")
    print("Üreteçte 4 dizin reddi.")
