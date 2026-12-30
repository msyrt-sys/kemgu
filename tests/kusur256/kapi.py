"""Yanlış kaynak, önerilen düzeltme ve üç kipteki bütün konumlar."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


def kos(cg, kip, kaynak, rc):
    p = subprocess.run([cg, kip, "-"], input=kaynak + "\n", encoding="utf-8",
                       capture_output=True, timeout=5)
    if p.returncode != rc:
        raise ValueError(f"{kip} rc={p.returncode}, beklenen {rc} {kaynak!r} {p.stderr[:300]}")
    return p.stdout, p.stderr


def konum(s, kod, yer):
    # Python ile UTF-8 bayt sütunu. Boş işaret, eklenen son LF'den sonrasıdır.
    on = s[:s.rindex(yer)] if yer else s + "\n"
    return kod, on.count("\n") + 1, len(on.split("\n")[-1].encode()) + 1


def red(cg, s, bek, izler):
    _, hata = kos(cg, "--check", s, 1)
    dokum, yan = kos(cg, "--checkdump", s, 0)
    ir, llvm = kos(cg, "--llvm", s, 1)
    yerler = re.findall(r"^hata\[(\w+)\]: [^\n]*\n +--> <stdin>:(\d+):(\d+)$", hata, re.M)
    if (ir or yan or hata.count("hata[") != len(bek)
            or [(k, int(a), int(b)) for k, a, b in yerler] != bek
            or dokum.splitlines() != [f"{k}\t{a}\t{b}" for k, a, b in bek]
            or llvm.splitlines() != [f"{k} {a} {b}" for k, a, b in bek]):
        raise ValueError(f"Tanı farkı {s!r} {bek} {hata!r} {dokum!r} {llvm!r}")
    ilk = hata.split("\n\n", 1)[0].splitlines()
    if any(satir.startswith("  Yardım:") and not ilk[i-1].endswith("^") for i, satir in enumerate(ilk)):
        raise ValueError(f"Yardım konumu yanlış {ilk}")
    ileti = "\n".join([ilk[0], *(s for s in ilk if s.startswith("  Yardım:"))])
    if not all(i in ileti for i in izler):
        raise ValueError(f"Eksik ipucu {izler} {ileti!r}")
    return ileti


def kabul(cg, s):
    ok, hata = kos(cg, "--check", s, 0)
    ir, yan = kos(cg, "--llvm", s, 0)
    if (hata or yan or not ok.startswith("OK:") or not ir.startswith("target triple")
            or "define " not in ir or kos(cg, "--checkdump", s, 0) != ("OK\n", "")):
        raise ValueError(f"Düzeltme başarısız {s!r}")


ALAN = "yapı K { adet: tam32; } işlev f(k: K) -> tam32 { ver k.sayi; }"
SEC = "işlev f() -> seçimlik<tam32> { ver tamam(2); }"
AC = "işlev f() { değişken n = tekkez_olustur(2); "
ATAMA = "işlev f(){ eğer doğru {} else { x = 3; } }"
DOGRU = "işlev f(){ değişken x = 0; eğer doğru {} değilse { x = 3; } }"
CIFTLER = {
    "sec": (SEC, SEC.replace("tamam", "değer"), "T020", "ver", ("'tamam'", "sonuç", "'değer'")),
    "alan": (ALAN, ALAN.replace("sayi", "adet"), "T009", ".", ("K.sayi",)),
    "imha": (AC + "imha(n); imha(n); }", AC + "imha(n); }", "L002", "n);", ("'imha'", "kaldırın")),
    "oku": (AC + "kullan(n); kullan(n); }", AC + "değişken x = kullan(n); x; }",
            "L002", "n);", ("'kullan'", "saklayın")),
    "ters": ("işlev f() -> sonuç<tam32,metin> { ver değer(1); }",
             "işlev f() -> sonuç<tam32,metin> { ver tamam(1); }",
             "T020", "ver", ("'değer'", "seçimlik", "'tamam'")),
    "yontem": ("yapı K { adet: tam32; } işlev f(k: K) { k.sayi(); }",
               "yapı K { adet: tam32; } işlev f(k: K) { k.adet; }", "T009", ".", ("K.sayi",)),
    "bildirim": ("işlev f(){ eğer doğru {} else { değişken x = 1; } }",
                 "işlev f(){ eğer doğru {} değilse { değişken x = 1; } }",
                 "P130", "değişken", ("'değilse'",)),
    "hata": (SEC.replace("tamam", "hata"), SEC.replace("tamam(2)", "hiç"),
             "T020", "ver", ("'hata'", "sonuç", "'hiç'")),
    "desen": ("yapı K { adet: tam32; } işlev f(k: K) { eşleş k { K { sayi } => {} } }",
              "yapı K { adet: tam32; } işlev f(k: K) { eşleş k { K { adet } => {} } }",
              "T009", "K { sayi", ("K.sayi",)),
    "dongu": ("işlev f(){ eğer doğru {} else { iken yanlış {} } }",
              "işlev f(){ eğer doğru {} değilse { iken yanlış {} } }",
              "P130", "iken", ("'değilse'",)),
    "dal": (ATAMA, DOGRU, "P131", "= 3", ("'else'", "'değilse'")),
}


def cift(cg, ad):
    s, iyi, kod, yer, izler = CIFTLER[ad]
    red(cg, s, [konum(s, kod, yer)], izler)
    kabul(cg, iyi)


def komsular(cg):
    # Aynı adı taşıyan gerçek yapı örneğini yabancı dal sanma.
    kabul(cg, "yapı else { x: tam32; } işlev f() { eğer doğru {} else { x: 1 }; }")
    s = "işlev f(){ eğer doğru {} else { yazdir_tam(2); } değişken n = ; }"
    red(cg, s, [konum(s, "P131", "(2)"), konum(s, "P010", ";")], ("'değilse'",))
    # Kurucu doğruysa yük uyuşmazlığı için kurucuyu değiştirtme.
    s = SEC.replace("tamam(2)", 'değer("x")')
    if "Yardım" in red(cg, s, [konum(s, "T020", "ver")], ("dönüş tipine",)):
        raise ValueError("Doğru kurucuya yanlış öneri")
    s = ("işlev f() { değişken d: Dizi<tam32> = [1]; eşleş görev_başlat(|| dizi_al(d, 0)) "
         "{ tamam(g) => { dizi_ekle(d, 2); görev_birleştir(g); } hata(x) => {} } }")
    red(cg, s, [konum(s, "L002", "d, 2")], ("görev veya kanala taşındı",))
    kabul(cg, s.replace("dizi_ekle(d, 2); ", ""))
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        ana = d / "ana.kem"
        ana.write_text("kullan m::{S}; işlev f(a: S) { a.gizli; }", encoding="utf-8", newline="")
        for on, rc in [("", 1), ("genel ", 0)]:
            (d / "m.kem").write_text("genel yapı S { " + on + "gizli: tam32; }",
                                     encoding="utf-8", newline="")
            p = subprocess.run([cg, "--check", ana], capture_output=True, encoding="utf-8", timeout=5)
            if (p.returncode != rc or (not rc and p.stderr) or
                    (rc and not p.stderr.startswith("hata[T045]: S.gizli dışarıya kapalı."))):
                raise ValueError(f"Alan görünürlüğü {on} {p.stderr}")


def denetle(cg):
    for ad in CIFTLER:
        cift(cg, ad)
    s = ATAMA + " ver;"
    red(cg, s, [konum(s, "P131", "= 3"), konum(s, "P001", "ver")], ("'değilse'",))
    komsular(cg)
    print(f"KUSUR256 · {len(CIFTLER)} çift, bağımsız P001 korundu")


if __name__ == "__main__":
    denetle(sys.argv[1])
