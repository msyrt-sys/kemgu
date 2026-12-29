"""Dalga 194. Başvuru işlevlerini bağlamadan iki hedefin ürününü denetle."""
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / "vektor191"))
import kapi
import makine
import tip
import yerlesik


def ciftler():
    v = "vektör<dtam8, 16>"
    m = "vektör<mantıksal, 16>"
    t = "vektör<tam32, 4>"
    sec = f"işlev dene(a: {t}, i: tam32) {{ değişken x = vektor_karistir(a, 0, 1, TIP); }}"
    for bozuk in ("2, i", "2, -1", "2, 4", "2, 3.0", "2", "2, 3, 0"):
        yield "V020", sec, "2, 3", bozuk
    for ad in ("alt", "ust"):
        yield "V002", f"işlev dene(a: vektör<tam32, TIP>) {{ değişken x = vektor_{ad}(a); }}", "4", "2"
        yield "V020", f"işlev dene(a: TIP) {{ değişken x = vektor_{ad}(a); }}", t, "tam32"
    yield "V002", "işlev dene(a: vektör<tam32, TIP>) { değişken x = vektor_birlestir(a, a); }", "32", "64"
    for ad in ("tablo", "birlestir"):
        for hata in ("vektör<tam8, 16>", "vektör<dtam8, 8>"):
            yield "V003", f"işlev dene(a: {v}, b: TIP) {{ değişken x = vektor_{ad}(a, b); }}", v, hata
        yield "V020", f"işlev dene(a: {v}) {{ değişken x = vektor_{ad}(TIP); }}", "a, a", "a"
    for hata in ("vektör<tam8, 16>", "vektör<dtam8, 8>"):
        yield "V020", "işlev dene(a: TIP) { değişken x = vektor_tablo(a, a); }", v, hata
    for ad in ("maske", "bit_say"):
        yield "V009", f"işlev dene(a: TIP) {{ değişken x = vektor_{ad}(a); }}", m, v
    for girdi, kod, iyi, bozuk in (
            (t, "E002", "tam64, 4", "tam64, 8"),
            (t, "E002", "dtam32, 4", "mantıksal, 4"),
            (m, "E002", "mantıksal, 16", "dtam32, 16"),
            ("vektör<kesirli64, 4>", "E004", "tam32, 4", "kesirli32, 4")):
        yield kod, f"işlev dene(a: {girdi}) {{ değişken x = a olarak vektör<TIP>; }}", iyi, bozuk
    for girdi in ("tam64", "dtam64"):
        for hedef in ("tam8", "dtam8", "tam16", "dtam16"):
            yield "E004", f"işlev dene(a: vektör<{girdi}, 4>) {{ değişken x = a olarak vektör<TIP, 4>; }}", "tam32", hedef
    for girdi, ifade in ((v, "vektor_alt(a)"), (v, "vektor_ust(a)"), (v, "vektor_birlestir(a, a)"),
                         (v, "vektor_tablo(a, a)"), (m, "vektor_maske(a)"), (m, "vektor_bit_say(a)"),
                         (t, "vektor_karistir(a, 3, 2, 1, 0)"), (t, "a olarak vektör<tam64, 4>")):
        yield "CT003", f"işlev dene(a: TIP) {{ değişken x = {ifade}; }}", girdi, f"sabitsüre<{girdi}>"
    yield "CT003", f"işlev dene(a: {v}, b: TIP) {{ değişken x = vektor_tablo(a, b); }}", v, f"sabitsüre<{v}>"


def tip_sina(td):
    tip.denetle(td, kapi.DERLEYICI, ciftler(), "")
    adlar = ("alt", "ust", "birlestir", "karistir", "tablo", "maske", "bit_say")
    tanim = "".join(f"işlev vektor_{a}(x: tam32) -> tam32 {{ ver x + 1; }}\n" for a in adlar)
    ifadeler = "".join(f"    s = vektor_{a}(s);\n" for a in adlar)
    yerel = "".join(f"    değişken vektor_{a} = |x: tam32| x + 1;\n" for a in adlar)
    for ust, ic in ((tanim, ""), ("", yerel)):
        kod = ust + "işlev main() -> tam32 {\n    değişken s = 35;\n" + ic + ifadeler + "    ver s;\n}\n"
        ir = kapi.derle(td, "golge", kod)
        exe = td / "golge.exe"
        kapi.clang("-O2", ir, "build/kdl_runtime.o", "-o", exe)
        if sp.run([exe], timeout=5).returncode != 35 + len(adlar):
            raise ValueError("Kullanıcı tanımı gölgelenmiş")
    print("Yedi işlev ve yedi yerel kapanış yerleşiklerden öncelikli.")


def say(metin, hedef):
    adlar = ("genis", "dar", "kesir", "alt", "ust", "bir", "ters", "tablo",
             "maske", "bit", "hepsi", "herhangi", "esit")
    sonuc = {ad: makine.say(metin, ad + "194") for ad in adlar}
    # Karşılaştırmadan gelen maske ile dört yazmaçtan gelen i32 maskeyi ayır.
    tavan = ({"genis": 3, "tablo": 2, "esit": 8, "maske": 14} if hedef == "aarch64"
             else {"genis": 7, "tablo": 3, "esit": 3, "maske": 10})
    for ad, ust in tavan.items():
        if not 1 <= sonuc[ad] <= ust:
            raise ValueError(f"{hedef} {ad} komut sayısı {sonuc[ad]}, sınır {ust}")
    return sonuc


def makine_sina(td):
    kod = Path("test/cg_korpus/cg_vek194_temel.kem").read_text(encoding="utf-8")
    kapi.yaz(td / "makine.kem", kod)
    for hedef, tablo in (("aarch64", "tbl"), ("x86_64", "pshufb")):
        ir = kapi.mimari_ir(td, "makine", hedef)
        govdeler = re.findall(r"^define [^\n]+@\w+194\(.*?^}", ir.read_text(encoding="utf-8"), re.M | re.S)
        if len(govdeler) != 13 or re.search(r"\b(undef|poison|fptosi|fptoui)\s", "\n".join(govdeler)):
            raise ValueError("Eksik gövde veya tanımsız şerit dönüşümü")
        asm = ir.with_suffix(".s")
        kapi.clang("-O2", "-target", hedef + "-linux-gnu", "-S", ir, "-o", asm)
        metin = asm.read_text(encoding="utf-8")
        sonuc = say(metin, hedef)
        if not re.search(rf"^\s+{tablo}\s", metin, re.M):
            raise ValueError(f"{hedef} tablo komutu yok")
        print(hedef, "(-O2, dönüş hariç)", sonuc)
        # Dala ve düz komut artışına duyarlılığı ayrı ayrı ölç.
        for ek, tani in (("b tablo194" if hedef == "aarch64" else "jmp tablo194", "dal veya çağrı"),
                         ("nop\n\tnop\n\tnop", "komut sayısı")):
            bozuk = metin.replace("tablo194:", "tablo194:\n\t" + ek + "\n", 1)
            try:
                say(bozuk, hedef)
            except ValueError as hata:
                if tani not in str(hata):
                    raise
            else:
                raise ValueError(f"Sessiz bozma {ek}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build", prefix="vektor194-") as dizin:
        td = Path(dizin)
        yerlesik.dene(td, kapi.DERLEYICI)
        tip_sina(td)
        makine_sina(td)
