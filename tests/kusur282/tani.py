"""İleti notu değişebilir, ilk kod ve UTF-8 konumu üç kipte de sabit kalır."""
from pathlib import Path
import subprocess as sp
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "uygunluk239"))
from sina import katalog

# 269'un puanı eksik kalan girdilerini 239'un gerçek kaynaklarından al.
KAT = katalog()
ALAN = KAT["alan-ret"].kaynak
ORNEK = [
    ("T012", ALAN, "K.b alanını desene ekleyin.", "K { a }", "K { a, b }"),
    ("T012", "yapı K { a: tam32; b: tam32; } işlev f() { değişken k = K { b: 1 }; }",
     "K.a alanına değer verin.", "b: 1", "a: 2, b: 1"),
]


def dene(cg, ornek):
    kod, kaynak, notu, eski, yeni = ornek
    if kaynak.count(eski) != 1:
        raise ValueError(("Belirsiz düzenleme", eski))
    for s, hata in [(kaynak, 1), (kaynak.replace(eski, yeni), 0)]:
        def kos(kip):
            r = sp.run([cg, kip, "-"], input=s, capture_output=True, encoding="utf-8", timeout=6)
            if r.returncode != (0 if kip == "--checkdump" else hata):
                raise ValueError((kip, s, r))
            return r.stdout, r.stderr

        dokum, yan = kos("--checkdump")
        _, insan = kos("--check")
        ir, ret = kos("--llvm")
        if not hata:
            if yan or insan or ret or dokum != "OK\n" or not ir.startswith("target triple"):
                raise ValueError(("Onarım", s, insan))
            continue
        ilk, sat, sut = dokum.strip().split("\t")
        if (yan or ir or ilk != kod or ret != f"{kod} {sat} {sut}\n" or
                not insan.startswith(f"hata[{kod}]: ") or f"--> <stdin>:{sat}:{sut}\n" not in insan):
            raise ValueError(("Konum", dokum, insan, ret))
        if insan.splitlines().count("  Not: " + notu) != 1:
            raise ValueError(("Eksik not", notu, insan))

OZ = "özellik P { işlev al(&kendin, x: tam32) -> tam32; } yapı S { n: tam32; } uygula P için S { "
DOGRU = "işlev al(&kendin, x: tam32) -> tam32 { ver 1; }"
ORNEK += [
    ("T049", KAT["DT-TIP-010#5"].kaynak, "P.al yönteminde ek tip sınırı var.",
     "al<U: Q>(&kendin, x: U) -> tam32 { ver x.q(); }", "al<U>(&kendin, x: U) -> tam32 { ver 1; }"),
    ("T049", KAT["k1651312622-ret"].kaynak, "P.x yöntemini ekleyin.",
     "S {}", "S { işlev x(kendin) -> tam32 { ver 1; } }"),
]
for eski, yeni, neden in [
    ("&kendin", "kendin", "alıcı biçimi"),
    (", x: tam32", "", "parametre sayısı"),
    ("x: tam32", "x: tam64", "parametre tipi, sıra 2"),
    ("-> tam32", "-> tam64", "dönüş tipi"),
]:
    yanlis = DOGRU.replace(eski, yeni)
    ORNEK.append(("T049", OZ + yanlis + " }", f"P.al için {neden} farklı.", yanlis, DOGRU))
FAZLA = "işlev fazla(kendin) {}"
ORNEK += [
    ("T049", OZ + DOGRU + FAZLA + " }", "P özelliğinde fazla yok.", FAZLA, ""),
    ("T049", OZ.replace("al(", "al<T>(") + DOGRU.replace("al(", "al<T,U>(") + " }",
     "P.al için tip parametresi sayısı farklı.", "al<T,U>", "al<T>"),
]

ORNEK += [
    ("M001", KAT["DT-TIP-007#2"].kaynak, "hata dalı eksik.",
     "ver n; }", "ver n; } hata(_) => { ver 0; }"),
    ("M001", KAT["ic-desen-ret"].kaynak, "değer → V::Y dalı eksik.", "Y(2,5)", "Y(_,_)"),
    ("M001", "işlev f(x: seçimlik<mantıksal>) { eşleş x { hiç => {} değer(doğru) => {} } }",
     "değer → yanlış dalı eksik.", "değer(doğru)", "değer(_)"),
]


def adas(cg, d, ornek):
    # İki ayrı dosya zorunlu. Aynı baytları yüklemek aynı modülü seçebilir.
    for ad, kol in [("yan", "B"), ("ayri", "C")]:
        (d / (ad + ".kem")).write_text(
            "genel çeşit R { A, " + kol + " } özellik P { işlev al(kendin) -> tam32; }",
            encoding="utf-8", newline="")
    kod, govde, bek, eski, yeni = ornek
    ana = d / "ana.kem"
    for metin, rc in [(govde, 1), (govde.replace(eski, yeni), 0)]:
        ana.write_text("kullan yan olarak m; kullan ayri olarak n; " + metin, encoding="utf-8", newline="")
        r = sp.run([cg, "--check", ana], capture_output=True, encoding="utf-8", timeout=6)
        if r.returncode != rc or (not rc and r.stderr) or (rc and not r.stderr.startswith(f"hata[{kod}]: ")):
            raise ValueError(("Adaş modül", r))
        if rc and r.stderr.splitlines().count("  Not: " + bek) != 1:
            raise ValueError(("İç ad", bek, r.stderr))


UYGULA = "yapı S { v: tam32; } uygula m::P için S { "
AL = "işlev al(kendin) -> tam32 { ver 0; }"
EK = "işlev ek(kendin) {}"
ADAS = [
    ("M001", "işlev f(x: m::R) { eşleş x { m::R::A => {} } }", "R::B dalı eksik.",
     "A => {}", "A => {} m::R::B => {}"),
    ("T049", UYGULA + "}", "P.al yöntemini ekleyin.", "S { }", "S { " + AL + " }"),
    ("T049", UYGULA + AL.replace("tam32", "tam64") + " }", "P.al için dönüş tipi farklı.", "tam64", "tam32"),
    ("T049", UYGULA + AL + EK + " }", "P özelliğinde ek yok.", EK, ""),
]
