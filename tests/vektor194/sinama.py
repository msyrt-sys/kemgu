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
import yerlesik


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
    kod = (KOK / "makine.kem").read_text(encoding="utf-8")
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
        makine_sina(td)
