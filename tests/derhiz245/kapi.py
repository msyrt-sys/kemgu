"""Süreyi değil yapılan işi sınırla. Aynı ölçümde IR ve çıkışı da denetle."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eslik import ayni
from olc import ALAN, girdiler, kur, metin, olc, topla, yaz
from olcek import islevler, kaynak

# 3043b446a, python3 -B tests/derhiz245/olc.py, her sütunda evrelerin toplamı.
# İki küçük kaynakta geçici yol uzunluğu ve hedef farkı için de pay var.
TABAN = {
    "derleyici": (11319767991, 3974597, 160945155, 522903, 1040442),
    "masa": (6053689635, 2398194, 127393866, 283633, 780001),
    "20": (3240686, 3370, 165842, 276, 275),
    "1000": (166878994, 44395, 3442162, 302, 26583),
}
# "derleyici" kendi kaynağını derler; iş kaynakla büyür. Taban, 3043b446a'daki boya oranlanır.
ORAN = Path("selfhost/codegen.kem").stat().st_size / 2819928
TABAN["derleyici"] = tuple(round(x * ORAN) for x in TABAN["derleyici"])


def denetle(ad, v):
    if len(v) != len(ALAN):
        raise ValueError("Eksik ölçüm")
    for alan, deger, taban in zip(ALAN, v, TABAN[ad]):
        if not 0 < deger <= taban * 115 // 100:
            raise ValueError((ad, alan, deger, taban))


def kirmizi(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise RuntimeError(f"Bozma geçmedi: {fn.__name__} {args}")


def olcum(d, ir):
    adlar = kur(d, ir)
    sonuc = {}
    for ad, args in girdiler(d).items():
        veri = olc(d, adlar, args)
        if any(not veri[k] for k in veri):
            raise ValueError((ad, "boş evre"))
        v = [sum(s) for s in zip(*(topla(t) for t in veri.values()))]
        denetle(ad, v)
        for i in range(len(ALAN)):
            bozuk = v.copy()
            bozuk[i] = TABAN[ad][i] * 115 // 100 + 1
            kirmizi(denetle, ad, bozuk)
        print(ad, v, flush=True)
        sonuc[ad] = v
    if sonuc.keys() != TABAN.keys():
        raise ValueError("Eksik girdi")
    for ad, boy in (("sabit", 256), ("ciplak", 512)):
        p = d/"kat.kem"
        yaz(p, kaynak(ad, boy))
        sonuc[ad] = islevler(olc(d, adlar, [p]))
    return sonuc


def kazanc(ad, eski, yeni):
    if eski <= 0 or not 0 < yeni <= eski * 97 // 100:
        raise ValueError((ad, eski, yeni))


def deney(d, ir, once):
    from deney import aday
    sonra = olcum(d, aday(ir))
    for ad, a, b in [
        ("birleşim", once["derleyici"][4], sonra["derleyici"][4]),
        ("büyüme", once["derleyici"][3], sonra["derleyici"][3]),
        ("masa", once["masa"][0], sonra["masa"][0]),
        ("ağaç", sum(once["sabit"].values()), sum(sonra["sabit"].values())),
        ("arama", once["ciplak"]["ciplak_mi"], sonra["ciplak"]["ciplak_mi"]),
    ]:
        kazanc(ad, a, b)
        # Adayı kaldırıp gerçekten ölçülen eski değere dönmek kırmızı olmalı.
        kirmizi(kazanc, ad, a, a)
        print(ad, a, b, flush=True)


def ana():
    ir = metin(Path("build/codegen.ll"))
    with TemporaryDirectory(dir="build", prefix="derhiz245-") as tmp:
        d = Path(tmp)
        once = olcum(d, ir)
        if "--deney" in sys.argv:
            deney(d, ir, once)
    # Yalnız ikinci tarafı değiştir. İlk satırı koru.
    a = (1, b"", b"P001 1 1\nP002 2 3\n")
    ayni(a, a, "eş")
    for b in ((0, a[1], a[2]), (1, b"x", a[2]), (1, a[1], a[2][:-2]+b"4\n")):
        kirmizi(ayni, a, b, "tek taraf")
    print("DERHIZ245 OK 4 girdi, 2 katlama örneği, 20 tavan, 3 eşlik bozması")
    if "--deney" in sys.argv:
        print("DERHIZ245 DENEY OK 5 geri dönüş bozması")


if __name__ == "__main__":
    ana()
