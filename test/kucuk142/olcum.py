"""G390 ve G154. Sayaçlar yalnız geçici IR'da, eşikler süreden bağımsız."""
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, "tests/girdi98")
from sekiller import SEKILLER

TABLO = ("kh_ara", "kh_ekle_k", "km_ekle")
GIRIS = ("tam_dogal_ic", "om_bayrak", "tam_argler", "kontrol_dugum", "tam_dogal")
BAS = """yapı C2<T> { a: T; b: tam32; }
"""
CA = """işlev kg<T>(f: işlev(T) -> T, x: T) -> T { ver f(x); }
işlev ca<T>(x: C2<T>) -> T { ver x.a; }
"""
KRG = "işlev krg<T>(x: &C2<T>) -> &C2<T> { ver x; }\n"


def agac(ad, n, kok="1"):
    if ad == "generic":
        return SEKILLER[ad](n)
    if ad == "ca":
        # Parametre tipi zorunlu. Kısa |x| x yazımı P013 alır.
        x = "ca(C2 { a: kg(|x: tam32| x, " * n + kok + "), b: 1 })" * n
        bas = CA
    elif ad == "krg":
        x = "krg(&C2 { a: " * n + kok + ", b: 1 })" * n
        bas = KRG
    else:
        raise ValueError(ad)
    return BAS + bas + "işlev main() -> tam32 { değişken s = " + x + "; ver 0; }\n"


def yaz(yol, s):
    yol.write_text(s, encoding="utf-8", newline="")
    return yol


def kur(d, ir):
    s = ir.read_text(encoding="utf-8")
    for i, ad in enumerate((*GIRIS, *TABLO, "m4_bek_bul")):
        def say(m):
            g = m[0]
            if ad in GIRIS:
                if i in (0, 4) and "i32 %a1)" not in g.splitlines()[0]:
                    raise ValueError(ad + " düğüm parametresi değişmiş")
                v = "%a1" if i in (0, 4) else "-1"
                return g.replace("entry:\n", f"entry:\n  call void @say142(i32 {i}, i32 {v})\n", 1)
            # Yalnız çağrıyı saymak doğrusal yoklamanın içindeki büyümeyi kaçırır.
            k = 5 if ad in TABLO else 6
            g, n = re.subn(r"^  br ", f"  call void @say142(i32 {k}, i32 -1)\n  br ", g, flags=re.M)
            if not n and ad in TABLO:
                raise ValueError(ad)
            return g
        s, n = re.subn(r"^define [^\n]+@" + ad + r"\([^\n]*\) \{\nentry:\n.*?^}", say, s, flags=re.S | re.M)
        if n != 1:
            raise ValueError((ad, n))
    ll = yaz(d / "olc.ll", s + "\ndeclare void @say142(i32,i32)\n")
    x = d / "olc"
    subprocess.run(["clang", "-O0", ll, Path(__file__).with_name("say.c"),
                    "build/kdl_runtime.o", "-lm", "-lpthread", "-o", x], check=True)
    return x


def olc(d, x, ad, n, referans):
    p = yaz(d / "girdi.kem", agac(ad, n))
    kip = "--llvm" if ad == "generic" else "--checkdump"
    # Ara süreç sayesinde Python'un IR işlerken gördüğü tepe ölçüme girmez.
    q = subprocess.run(["/usr/bin/time", "-f", "%M", "-o", d / "rss", x, kip, p],
                       capture_output=True, timeout=30)
    cik, hata = q.stdout, q.stderr
    rss = int((d / "rss").read_text().splitlines()[-1])
    m = re.fullmatch(rb"K142((?: [0-9]+){9})\n", hata)
    if q.returncode or not m or not cik:
        raise ValueError((ad, n, q.returncode, hata[:300]))
    if kip == "--llvm":
        if re.findall(rb"^define (?:internal )?%A(\d+) @f\$_A\1\(", cik, re.M) != [str(i).encode() for i in range(n)]:
            raise ValueError((ad, n, "özelleştirmeler eksik"))
    elif cik != b"OK\n":
        raise ValueError((ad, n, cik[:200]))
    if referans:
        ref = subprocess.run([referans, kip, p], check=True, capture_output=True)
        if ref.stdout != cik or ref.stderr:
            raise ValueError((ad, n, "sayaçlı derleyici çıktısı farklı"))
    v = list(map(int, m[1].split()))
    print(ad, n, rss, "KiB", *v, flush=True)
    return rss, v


def sayacli(d, kaynak):
    # Yalnız işaretli tek katlı örnekte aynı yaprağın tipini değiştir.
    # Çağ dışında bütün anahtarlar aynı kalsın. İlk sonuç ikinciye sızmamalı.
    yer = "    p.tuk_kapali = p.tuk_kapali + 1;"
    ek = """    eğer metin_baslar(p.kaynak, "// G390") ve (p.tuk_kapali == 0) ve (hc == 2) {
        değişken yapi142: tam32 = son_cocuk(p, son_cocuk(p, idx));
        değişken alan142: tam32 = dizi_al(p.cocuk, dizi_al(p.a_cb, yapi142));
        değişken yaprak142: tam32 = son_cocuk(p, alan142);
        yazdir_hata(tam_baglama(p, yapi142));
        dizi_yaz(p.a_tk, yaprak142, TK_METIN);
        p.tcag = p.tcag + 1;
        kapali_arg(p, idx);
        yazdir_hata(tam_baglama(p, yapi142));
        dizi_yaz(p.a_tk, yaprak142, TK_TAM);
        p.tcag = p.tcag + 1;
    }
"""
    if kaynak.count(yer) != 1:
        raise ValueError("ön geçiş bulunamadı")
    p = yaz(d / "sayac.kem", kaynak.replace(yer, ek + yer))
    ll = d / "sayac.ll"
    with ll.open("wb") as f:
        subprocess.run(["build/kurucu", "--llvm", "--tahliye", p], stdout=f, check=True, timeout=45)
    return kur(d, ll)


def bayat(d, x):
    p = yaz(d / "cag.kem", "// G390\n" + agac("krg", 1))
    q = subprocess.run([x, "--checkdump", p], check=True, capture_output=True)
    if q.stdout != b"OK\n" or q.stderr.splitlines()[:-1] != [b"C2<tam32>", b"C2<metin>"]:
        raise ValueError(("bayat tip", q.stdout, q.stderr))
    print("G390 aynı düğüm, farklı çağ OK", flush=True)


def hiz(d, x, ad, ref):
    if ad == "generic":
        k, b = [olc(d, x, ad, n, ref)[1][7] for n in (2000, 8000)]
        if not 0 < k < b <= 5 * k:
            raise ValueError(("generic dallanma", k, b))
        return
    for n in (32, 64, 128):
        rss, (t, en, om, arg, gez, sor, tepe, _, ara) = olc(d, x, ad, n, ref)
        if not 0 < rss * 1024 < 200_000_000:
            raise ValueError((ad, n, "RSS", rss))
        if ad == "ca":
            # D-1391 ile D-1398 birlikte sabit katlı iş ekler (32'de %8,6, 128'de %4,3); büyüme oranı aynı.
            # Düğüm başına en çok soru 2n+85: D-1945 sabit 28 ekledi, eğim aynı. Önceki 4n sınırı 128'de daha gevşekti.
            uygun = 0 < t <= 550*n and 0 < en <= 2*n + 90 and 80*n <= gez <= 100*n
        else:
            uygun = (0 < t <= 45*n and 0 < en <= 30 and 0 < om <= 80*n
                     and 0 < arg <= 100*n and 20*n <= gez <= 30*n)
        if not uygun or ara > 50*n or not (t <= sor <= 650*n and en <= tepe <= 5*n):
            raise ValueError((ad, n, "iş", t, en, om, arg, gez, sor, tepe, ara))
