"""Beklenen baytlar için python3 -B tests/kithiz286/olc.py. Boy metinde bayt, dizide öğe."""
import json
import random
import struct

ISLER = """karakter_sayisi yansit sadece_harf_mi sadece_rakam_mi kirp_sol kirp_sag
say bul_tum json_ayristir yaz uzanti oku_metin sirala sirali_dogrula eslem_bul_ya_da
eslem_sil_anahtar pozisyonlar say_esit ters_cevir toplam_tam""".split()
BOYLAR = (31, 1024, 16384)


def paket(x):
    if isinstance(x, str):
        return x.encode()
    if isinstance(x, int):
        return struct.pack("=i", x)
    return struct.pack(f"={len(x)}i", *x)


def beklenen(ad, x, p):
    if ad == "karakter_sayisi":
        return len(x)
    if ad == "yansit":
        return x[::-1]
    if ad == "sadece_harf_mi":
        return bool(x) and set(x) <= set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZçğıöşüÇĞİÖŞÜ")
    if ad == "sadece_rakam_mi":
        return x.isascii() and x.isdigit()
    if ad == "kirp_sol":
        return x.lstrip(" \t\r\n")
    if ad == "kirp_sag":
        return x.rstrip(" \t\r\n")
    if ad == "say":
        return x.count(p) if p else 0
    if ad == "bul_tum":
        return [i for i, c in enumerate(x.encode()) if c == ord(p)]
    if ad == "json_ayristir":
        try:
            sonuc = json.loads(x)
            # Python tek vekili saklar. KEMGU geçerli UTF-8 ve NUL içermeyen metin ister.
            sonuc.encode("utf-8")
            return "ret" if "\0" in sonuc else sonuc
        except ValueError:
            return "ret"
    if ad == "yaz":
        return json.dumps(x, ensure_ascii=False)
    if ad == "uzanti":
        a, _, b = x.rsplit("/", 1)[-1].rpartition(".")
        return b if a else ""
    if ad == "oku_metin":
        return "ret" if "\0" in x else x
    if ad == "sirala":
        return sorted(x)
    if ad == "sirali_dogrula":
        return x == sorted(x)
    if ad == "eslem_bul_ya_da":
        return x.index(p)*3+7 if p in x else -1
    if ad == "eslem_sil_anahtar":
        return [i for i in x if i != p]
    if ad == "pozisyonlar":
        return [i for i, v in enumerate(x) if v == p]
    if ad == "say_esit":
        return x.count(p)
    if ad == "ters_cevir":
        return x[::-1]
    if ad == "toplam_tam":
        return sum(x)
    raise ValueError(ad)


def ornek(ad, n):
    def doldur(s):
        return (s*(n//len(s)+1))[:n]

    if ad in ("karakter_sayisi", "yansit", "oku_metin"):
        return doldur("Göl, Çığ 🎨 ışık 木\n"), ""
    if ad == "sadece_harf_mi":
        return doldur("TürkçeİstanbulÇĞÖÜış"), ""
    if ad == "sadece_rakam_mi":
        return doldur("5782093641"), ""
    if ad in ("kirp_sol", "kirp_sag"):
        bos = doldur(" \t\r\n")
        return (bos+"veri" if ad == "kirp_sol" else "veri"+bos), ""
    if ad == "say":
        return doldur("ada::göl:::ev:"), "::"
    if ad == "bul_tum":
        return doldur("a,b,,d,e,"), ","
    if ad in ("json_ayristir", "yaz"):
        s = doldur('Ad "Ece"\nşehir\\yol\t')
        return (json.dumps(s, ensure_ascii=False) if ad == "json_ayristir" else s), ""
    if ad == "uzanti":
        return doldur("a.b/uzun/")+"belge.txt", ""
    if ad in ("eslem_bul_ya_da", "eslem_sil_anahtar", "sirali_dogrula"):
        return list(range(n)), n-2
    r = random.Random(286+n)
    return [r.randrange(-8, 9) for _ in range(n)], 1
