"""Dalga 110. Yalnız doğru yazılmış programlar. Uzun koşum tüm uygun çiftleri kapsar."""

import argparse
import random
import re
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

from dilsinama110_ortak import DER, EK, RT, SINIR, oku

KOK = Path("test/dilsinama110")


@dataclass(frozen=True)
class Ornek:
    ad: str
    kaynak: str
    beklenen: str


def calistir(komut, program=False):
    if program and SINIR.is_file():
        komut = [SINIR, *komut]
    return subprocess.run(komut, capture_output=True, check=False, timeout=20)


def dene(o, denetle=False):
    with tempfile.TemporaryDirectory(dir="build") as d:
        f = Path(d) / "ana.kem"
        f.write_text(o.kaynak, encoding="utf-8")
        p = calistir([DER, "--check", f])
        if p.returncode:
            tani = (p.stderr + p.stdout).decode("utf-8", "replace")
            kod = re.findall(r"hata\[([A-Z]+\d+)\]", tani)
            return "YANLIŞ RET", ",".join(kod) or tani[:200]
        if denetle:
            return "OK", ""
        p = calistir([DER, "--llvm", f])
        if p.returncode:
            return "DERLEME DÜŞÜYOR", "LLVM " + p.stderr.decode("utf-8", "replace")[
                :250
            ]
        ll = f.with_suffix(".ll")
        ll.write_bytes(p.stdout)
        for kip in ("-O0", "-O2"):
            exe = Path(d) / (kip[1:] + EK)
            p = calistir(["clang", kip, ll, RT, "-lm", "-lpthread", "-o", exe])
            if p.returncode:
                return "DERLEME DÜŞÜYOR", kip + " " + p.stderr.decode(
                    "utf-8", "replace"
                )[:350]
            p = calistir([exe], True)
            if (
                p.returncode
                or p.stderr
                or p.stdout.replace(b"\r\n", b"\n") != o.beklenen.encode()
            ):
                return (
                    "SESSİZ YANLIŞ",
                    f"{kip}: rc={p.returncode}, {p.stdout!r}, {p.stderr[:120]!r}",
                )
        return "OK", ""


KONUM = [
    "bildirim",
    "atama",
    "alan",
    "göz",
    "argüman",
    "metot",
    "ver",
    "koşul",
    "konu",
    "kol",
    "kapanış",
    "generic",
    "modül",
    "uygula",
    "sabit",
]
BICIM = ["literal", "yerel", "çağrı", "alan", "göz", "kapanış", "eğer"]
# DT-BEL-002 gereği bilet tek noktada tüketilir.
BILET = "tekkez<tam32>"
GOREV = "sonuç<görev<tam32>, metin>"
ISLEV = "işlev(tam32) -> tam32"
TIP = [
    "tam32",
    "tam8",
    "tam16",
    "tam64",
    "dtam8",
    "dtam16",
    "dtam32",
    "dtam64",
    "kesirli32",
    "kesirli64",
    "mantıksal",
    "karakter",
    "metin",
    "S",
    "K<tam32>",
    "R",
    "Y",
    "seçimlik<sonuç<tam32, metin>>",
    "Dizi<tam32>",
    "&tam32",
    "&değişken tam32",
    ISLEV,
    BILET,
    "sabitsüre<tam32>",
    "vektör<tam32, 4>",
    GOREV,
    "kanal<tam32>",
]


def deger(t, n):
    """Kaynak, ölçüm gövdesi, Python sonucu, ek tanım."""
    if n == 2:
        # Atama kaldırılırsa aynı başlangıç değerini ölçmeyelim.
        if t == "mantıksal":
            return "yanlış", "", 0, ""
        if t == "karakter":
            return "'A'", "", ord("A"), ""
        if t == "metin":
            return '"başlangıç"', "", 0, ""
        if t == "R":
            return "R::Boz", "", 0, ""
    if t.startswith(("tam", "dtam")):
        v = n + (2**34 if t.endswith("64") else 0)
        return str(v), "ver x olarak tam64;", v, ""
    if t.startswith("kesirli"):
        return f"{n}.5", "ver (x * 2.0) olarak tam64;", n * 2 + 1, ""
    if t.startswith("&"):
        return t.replace("tam32", " a"), "ver (*x) olarak tam64;", n, ""
    if t.startswith("seçimlik"):
        return (
            f"değer(tamam({n}))",
            "eşleş x { değer(u) => { eşleş u { tamam(w) => { ver w olarak tam64; } hata(_) => { ver -1; } } } hiç => { ver -2; } }",
            n,
            "",
        )
    if t == GOREV:
        return (
            f"görev_başlat(|| {n})",
            "eşleş x { tamam(g) => { ver görev_birleştir(g) olarak tam64; } hata(_) => { ver -1; } }",
            n,
            "",
        )
    return {
        "mantıksal": ("doğru", "eğer x { ver 1; } ver 0;", 1, ""),
        "karakter": ("'K'", "ver x olarak tam64;", ord("K"), ""),
        "metin": (
            '"yağ"',
            "ver metin_uzunluk(x) olarak tam64;",
            len("yağ".encode()),
            "",
        ),
        "S": (f"S {{ p: {n} }}", "ver x.p olarak tam64;", n, "yapı S { p: tam32; }"),
        "K<tam32>": (
            f"K {{ p: {n} }}",
            "ver x.p olarak tam64;",
            n,
            "yapı K<T> { p: T; }",
        ),
        "R": ("R::Ak", "eğer x == R::Ak { ver 1; } ver 0;", 1, "çeşit R { Ak, Boz }"),
        "Y": (
            f"Y::Ak({n})",
            "eşleş x { Y::Ak(v) => { ver v olarak tam64; } Y::Boz => { ver -1; } }",
            n,
            "çeşit Y { Ak(tam32), Boz }",
        ),
        "Dizi<tam32>": (f"[0, {n}]", "ver x[1] olarak tam64;", n, ""),
        ISLEV: (f"|i: tam32| i + {n}", "ver x(3) olarak tam64;", n + 3, ""),
        BILET: (f"tekkez_olustur({n})", "ver kullan(x) olarak tam64;", n, ""),
        "sabitsüre<tam32>": (
            f"sabitsüre_olustur({n})",
            "ver ifşa(x) olarak tam64;",
            n,
            "",
        ),
        "vektör<tam32, 4>": (
            f"vektor_doldur({n})",
            "ver vektor_eleman(x, 2) olarak tam64;",
            n,
            "",
        ),
        "kanal<tam32>": (
            "kanal_oluştur(1)",
            f"kanal_gönder(x, {n}); ver kanal_al(x) olarak tam64;",
            n,
            "",
        ),
    }[t]


def uret(k, t, b):
    ad = f"{k}/{t}/{b}"
    n = 11 + KONUM.index(k) * 4 + BICIM.index(b)
    v, oku, sonuc, tanim = deger(t, n)
    ust = [tanim, f"işlev ölç(x: {t}) -> tam64 {{ {oku} }}"]
    gov = [f"değişken a = {n};"] if t.startswith("&") else []
    # DT-SOZDIZIM-003 sabitte çağrıya izin vermez. DT-BEL-002 lineer diziyi yasaklar.
    if k == "sabit" and (
        t.startswith(("&", "kanal", "sabitsüre", "vektör")) or b != "literal"
    ):
        return
    if t in (BILET, GOREV) and (
        b in ("alan", "göz", "kapanış")
        or k in ("alan", "göz", "atama", "generic", "modül", "kapanış", "sabit")
    ):
        return
    if t == ISLEV and k == "atama":
        return
    if b == "yerel":
        gov.append(f"değişken l: {t} = {v};")
        v = "l"
    elif b in ("çağrı", "eğer"):
        if t.startswith("&"):
            return
        # DT-SOZDIZIM-002: eğer bir deyimdir. Değeri iki dönüşten biri seçer.
        dal = ""
        if b == "eğer":
            diger = deger(t, 2)[0]
            dal = f"eğer arg_sayi() == 1 {{ ver {v}; }} "
            v = diger
        ust.append(f"işlev üret() -> {t} {{ {dal}ver {v}; }}")
        v = "üret()"
    elif b == "alan":
        ust.append(f"yapı Kaynak {{ m: {t}; }}")
        gov.append(f"değişken q = Kaynak {{ m: {v} }};")
        v = "q.m"
    elif b == "göz":
        gov.append(f"değişken q: Dizi<{t}> = [{v}];")
        v = "q[0]"
    elif b == "kapanış":
        if t.startswith("&"):
            return
        gov.append(
            f"değişken f: işlev() -> {t} = || {{ değişken z: {t} = {v}; ver z; }};"
        )
        v = "f()"
    if k == "sabit":
        ust.append(f"sabit SAB: {t} = {v};")
        v = "SAB"
    elif k == "bildirim":
        gov.append(f"değişken y: {t} = {v};")
        v = "y"
    elif k in ("atama", "göz"):
        ilk = deger(t, 2)[0]
        if t.startswith("&"):
            gov.insert(0, "değişken önce = 2;")
            ilk = ilk.removesuffix("a") + "önce"
        if k == "atama":
            gov.append(f"değişken y: {t} = {ilk}; y = {v};")
            v = "y"
        else:
            gov.append(f"değişken y: Dizi<{t}> = [{ilk}]; y[0] = {v};")
            v = "y[0]"
    elif k == "alan":
        ust.append(f"yapı Hedef {{ m: {t}; }}")
        gov.append(f"değişken y = Hedef {{ m: {v} }};")
        v = "y.m"
    elif k == "ver":
        ust.append(f"işlev döndür(x: {t}) -> {t} {{ ver x; }}")
        v = f"döndür({v})"
    elif k in ("metot", "uygula"):
        ust.append("yapı Ab { m: tam32; }")
        ust.append(f"uygula Ab {{ işlev al(kendin, r: {t}) -> {t} {{ ver r; }} }}")
        gov.append("değişken h = Ab { m: 1 };")
        if k == "uygula":
            if t.startswith("&"):
                return
            ust[-1] = (
                f"uygula Ab {{ işlev al(kendin) -> {t} {{ {' '.join(gov[:-1])} ver {v}; }} }}"
            )
            gov = gov[-1:]
            v = "h.al()"
        else:
            v = f"h.al({v})"
    elif k in ("generic", "modül"):
        if k == "generic":
            ust.append("işlev kim<T>(x: T) -> T { ver x; }")
            adim = "kim"
        else:
            ust.insert(0, "kullan test::dilsinama110::aktar::{dışarıdan};")
            adim = "dışarıdan"
        v = f"{adim}::<{t}>({v})"
    elif k == "kapanış":
        gov.append(f"değişken g = |u: {t}| ölç(u);")
    yaz = f"ölç({v})" if k != "kapanış" else f"g({v})"
    if k == "koşul":
        yaz = f"eğer {yaz} == {sonuc} {{ yazdir_tam64({sonuc}); }} değilse {{ ver 3; }}"
    elif k == "konu":
        yaz = f"eşleş {yaz} {{ {sonuc} => {{ yazdir_tam64({sonuc}); }} _ => {{ ver 3; }} }}"
    elif k == "kol":
        # Yerel bilet yalnız tüketildiği kolda oluşturulur.
        hazırlık = " ".join(gov)
        gov = []
        yaz = f"eşleş 1 {{ 1 => {{ {hazırlık} yazdir_tam64({yaz}); }} _ => {{ ver 3; }} }}"
    else:
        yaz = f"yazdir_tam64({yaz});"
    kaynak = (
        "\n".join(
            filter(None, [*ust, "işlev main() -> tam32 {", *gov, yaz, "ver 0;", "}"])
        )
        + "\n"
    )
    if t == BILET:
        kaynak = "".join(
            (
                "// Biletin tek sahibi ölçümde değeri tüketir.\n"
                if BILET in satir
                else ""
            )
            + satir
            for satir in kaynak.splitlines(keepends=True)
        )
    return Ornek(ad, kaynak, f"{sonuc}\n")


def matris(uzun):
    # Önce tek etmenler, sonra kalan ikililer. Geçersiz üçlüleri örneklemden önce ele.
    tum = {}
    for i, j, h in product(range(len(KONUM)), range(len(TIP)), range(len(BICIM))):
        o = uret(KONUM[i], TIP[j], BICIM[h])
        if o:
            tum[i, j, h] = o
    if uzun:
        for boy in (0, 1, 2):
            for x, o in tum.items():
                if x.count(0) == 3 - boy:
                    yield o
        yield from random.Random(110).sample(
            [o for x, o in tum.items() if 0 not in x], 170
        )
    else:
        # Her tipi, konumu ve değer biçimini en az bir kez temsil et.
        eksik = set(range(len(KONUM)))
        bicimler = set(range(len(BICIM)))
        for j in range(len(TIP)):
            aday = [x for x in tum if x[1] == j]
            i, _, h = max(
                aday,
                key=lambda x: (x[0] in eksik, x[2] in bicimler, x[0] == j % len(KONUM)),
            )
            eksik.discard(i)
            bicimler.discard(h)
            yield tum[i, j, h]
        if eksik or bicimler:
            raise ValueError((eksik, bicimler))


def sabotajlar():
    # Üç değişiklik de geçerli bir program üretir. Beklenen değere dokunma.
    for eksen, eski, yeni in [
        (("atama", "tam32", "literal"), " y = 15;", ""),
        (("bildirim", "tam64", "yerel"), str(2**34 + 12), "12"),
        (("argüman", "metin", "kapanış"), '"yağ"', '"yag"'),
    ]:
        asil = uret(*eksen)
        if asil.kaynak.count(eski) != 1 or dene(asil) != ("OK", ""):
            raise ValueError(f"Bozma önkoşulu sağlanmadı: {eksen}")
        bozuk = replace(asil, kaynak=asil.kaynak.replace(eski, yeni))
        sinif, neden = dene(bozuk)
        if sinif != "SESSİZ YANLIŞ" or "rc=0" not in neden:
            raise ValueError(f"Bozma çıktıda yakalanmadı: {eksen} {sinif} {neden}")
        print("Bozma yakalandı", asil.ad, neden)


def acik():
    dosya = KOK / "acik/C110-001.kem"
    ornek = Ornek(dosya.stem, oku(dosya), "8\n")
    sinif, neden = dene(ornek)
    if sinif == "OK":
        raise ValueError(f"{ornek.ad} KAPANDI, taşı")
    # Herhangi bir derleyici hatası bu kaydı doğrulamaz.
    if (
        sinif != "DERLEME DÜŞÜYOR"
        or "error: expected type" not in neden
        or "getelementptr %Özet," not in neden
    ):
        raise ValueError(f"{ornek.ad} belirti değişti: {sinif} {neden}")
    print(f"{sinif} | {ornek.ad} | 1 açık örnek")


def kok(sonuc):
    sinif, neden = sonuc
    if sinif == "DERLEME DÜŞÜYOR":
        m = re.search(r"error: ([^\n]+)\n[^|]*\|\s*(?:%\d+ = )?(\w+)", neden)
        if m:
            return sinif, m.groups()
    if sinif == "SESSİZ YANLIŞ":
        return sinif, neden.split(",", 1)[0]
    return sinif, neden


def kucult(o, sonuc):
    # Yalnız geçerli şablonlardan seç. Her alt kümede varsayılan eksenleri
    # geri koy ve aynı sınıf ile aynı belirtiyi yeniden ölç.
    ilk = o.ad.split("/")
    adaylar = [o]
    for x in product(
        *[dict.fromkeys((v, d[0])) for v, d in zip(ilk, (KONUM, TIP, BICIM))]
    ):
        if list(x) == ilk:
            continue
        a = uret(*x)
        if a is not None and kok(dene(a)) == kok(sonuc):
            adaylar.append(a)
    return min(adaylar, key=lambda a: (len(a.kaynak), a.ad))


def ana():
    p = argparse.ArgumentParser()
    p.add_argument("--uzun", action="store_true")
    p.add_argument("--denetle", action="store_true")
    a = p.parse_args()
    ornekler = list(matris(a.uzun))
    if a.denetle:
        for o in ornekler:
            sonuc = dene(o, True)
            if sonuc[0] != "OK":
                raise ValueError((o.ad, sonuc))
        print("Denetim OK", len(ornekler))
        return 0
    acik()
    sabotajlar()
    say = Counter()
    gruplar = {}
    with ThreadPoolExecutor(2) as havuz:
        for o, sonuc in zip(ornekler, havuz.map(dene, ornekler)):
            sinif, neden = sonuc
            say[sinif] += 1
            if sinif != "OK":
                kisa = kucult(o, sonuc)
                # Aynı tanı farklı tipte de çıkabilir. Ortak en küçük
                # örneği olmayan iki bulguyu sırf kodları aynı diye birleştirme.
                anahtar = (sinif, kisa.ad, kok(sonuc))
                gruplar.setdefault(anahtar, []).append(o.ad)
                if len(gruplar[anahtar]) == 1:
                    print(kisa.kaynak, neden, flush=True)
    for (sinif, ad, _), etki in gruplar.items():
        print(sinif, ad, len(etki), *etki, sep=" | ")
    print(len(ornekler), dict(say))
    return int(bool(gruplar))


if __name__ == "__main__":
    raise SystemExit(ana())
