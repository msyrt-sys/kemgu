"""Uzun tanı. İzlenen derleyiciyi değiştirmeden kural başına bir bozuk ikili."""
from pathlib import Path
import subprocess as sp
import tempfile

from denetle201 import DERLEYICI, sekiller
from olc import oku, sinirla, yaz

# Yakalamayı hem ortam sayısı hem de yalnız parametre okuma kuralı eler.
# Doğrudan özyinelemeyi hem ikinci çağrı hem de gövde taraması eler.
BOZ = {
    "tek": [("ve (dizi_al(p.a_tk, son_cocuk(p, idx)) == TK_LAMBDA) ve (dizi_al(p.a_tk, hed) != TK_ERISIM)",
             "ve yanlış")],
    "yakalama": [("(dizi_al(p.lam_capcount, s) != 0)", "yanlış"),
                  ("ver lam_param_mi(p, l, dizi_al(p.a_deg, n));", "ver doğru;")],
    "çağrı": [("ko_ifade(p, l, son_cocuk(p, l)) == yanlış", "yanlış")],
    "blok": [("ko_ifade(p, l, son_cocuk(p, l)) == yanlış", "yanlış")],
    "takma ad": [("eğer metin_esit(dizi_al(p.a_deg, n), ad) { ver yanlış; }\n    eğer (k == TK_ICIN)",
                   "eğer (k == TK_ICIN)")],
    "iki": [("eğer kez > 1 { ver \"\"; }", "eğer kez > 2 { ver \"\"; }"),
            ("eğer kez != 1 { ver \"\"; }", "eğer kez > 2 { ver \"\"; }")],
    "büyük": [("gk_dug(p, g, 0 - 1) > 40", "gk_dug(p, g, 0 - 1) > 100")],
    "büyük ifade": [("gk_dug(p, l, 0 - 1) > 24", "gk_dug(p, l, 0 - 1) > 60")],
}
BOZ["özyineleme"] = BOZ["iki"] + [
    ('veya metin_esit(a, "uzunluk") veya metin_esit(a, "değer")) == yanlış',
     'veya metin_esit(a, "katla")) == yanlış'),
    BOZ["takma ad"][0],
]


def dene(d):
    asil = oku("selfhost/codegen.kem")
    kem, ll, exe = d/"bozuk.kem", d/"bozuk.ll", d/"bozuk"
    p = d/"ornek.kem"
    for ad, kod, etkin in sekiller():
        if ad not in BOZ:
            continue
        kaynak = asil
        for a, b in BOZ[ad]:
            assert kaynak.count(a) == 1, (ad, a)
            kaynak = kaynak.replace(a, b)
        yaz(kem, kaynak)
        yaz(p, kod)
        ll.write_bytes(sp.check_output([DERLEYICI, "--llvm", "--tahliye", kem], timeout=180))
        sp.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
        for ikili, bek in [(DERLEYICI, etkin), (exe, not etkin)]:
            ir = sp.check_output([ikili, "--llvm", p], timeout=20)
            assert (b"$tek." in ir) == bek, (ad, ikili)
            # Sonuç ikilisi çalıştırılmaz. Yanlış ABI ile oluşturulan çağrı
            # da yapısal kırmızı vermeli ve nesneye dönüşebilmelidir.
            sp.run(["clang", "-c", "-x", "ir", "-", "-o", d/"ornek.o"],
                   input=ir, check=True, timeout=20)
        print("Kural bozulunca seçim değişti", ad, flush=True)


if __name__ == "__main__":
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="boz201-") as td:
        dene(Path(td))
