"""Adaydaki doğrudan ve dizi_yaz_0 üzerinden yapılan yazımları say."""
from collections import Counter
import re

# Değerler sırasıyla yazım, sayi_yenile ve si_tam sıfırlama adetleri.
# dugum0 sürümü yeniledikten sonra gecici_dugum çocukları tamamlar.
# parse_kullan yalnız yeni indisler ekler. Eski çiftler değişmez.
BEKLENEN = {
    "dugum0": (5, 1, 0), "dugum1": (6, 1, 0), "dugum2": (7, 1, 0),
    "dugum3": (8, 1, 0), "dugum_n": (6, 1, 0), "gecici_dugum": (3, 0, 0),
    "varsayilan_ekle": (4, 1, 0), "parse_kullan": (4, 0, 0),
    "yeniden_si_coz": (1, 0, 1), "desen_cesit_coz": (1, 1, 0),
    "kref_tip_bagla": (3, 1, 0), "imza_topla": (1, 1, 0),
    "capraz_tip_kopyala": (5, 1, 0), "glob_yerlestir": (2, 0, 1),
    "dugum_bagla": (6, 6, 0), "tip_yollari_duzle": (5, 2, 0),
    "tip_adlari_bagla": (1, 0, 1), "arsiv_ac": (15, 2, 1),
    "birlesik_ayristir": (1, 1, 0),
}
ALAN = r"\w+\.(?:a_ad|a_tk|a_deg|a_cb|a_cs|cocuk|si_ad|si_nok)\b"
YAZ = re.compile(rf"\bdizi_(?:ekle|yaz(?:_0)?)\(\s*{ALAN}\s*,|{ALAN}(?:\[[^;]+?\])?\s*=(?!=)")
KANCALAR = ("sayi_yenile(p);", "p.si_tam = [];")


def denetle(ad, govde):
    say = (len(YAZ.findall(govde)), *(govde.count(k) for k in KANCALAR))
    if say != BEKLENEN.get(ad, (0, 0, 0)):
        raise ValueError((ad, say, BEKLENEN.get(ad)))
    if ad == "gecici_dugum" and not (0 <= govde.find("dugum0(p,") < YAZ.search(govde).start()):
        raise ValueError("Geçici düğüm yeni değil")


def yazanlar(s):
    gorulen = set()
    bozma = Counter()
    ad = ""
    govde = []
    for satir in [*s.splitlines(), "işlev son("]:
        if satir.startswith("işlev "):
            b = "\n".join(govde)
            denetle(ad, b)
            if ad in BEKLENEN:
                gorulen.add(ad)
                # Tek seferde tek bir kancayı çıkar.
                for k in KANCALAR:
                    for m in re.finditer(re.escape(k), b):
                        try:
                            denetle(ad, b[:m.start()] + b[m.end():])
                        except ValueError:
                            bozma[k] += 1
                        else:
                            raise RuntimeError((ad, k))
            ad = satir.split(" ", 1)[1].split("(")[0]
            govde = []
        govde.append(satir.partition("//")[0])
    if gorulen != BEKLENEN.keys():
        raise ValueError(BEKLENEN.keys() - gorulen)
    print("Yazan işlev", len(gorulen), "kanca bozmaları", dict(bozma), flush=True)
