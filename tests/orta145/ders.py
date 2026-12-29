from ortak import basla
import re


def say(t, sinir, hata):
    if not re.fullmatch("[0-9]+", t) or not 1 <= int(t) <= sinir:
        raise ValueError(hata)
    return int(t)


def isle(s):
    bas, *g = [t.removesuffix("\r") for t in s.removesuffix("\n").split("\n")]
    if not 1 <= len(g) <= 32:
        raise ValueError("ders")
    n, *odalar = bas.split(" ")
    n = say(n, 16, "zaman")
    if not 1 <= len(odalar) <= 8:
        raise ValueError("oda")
    oda = [say(t, 1000, "kapasite") for t in odalar]
    ders = {}
    for i, sat in enumerate(g, 1):
        try:
            d = sat.split(" ")
            if len(d) != 5:
                raise ValueError("alan")
            ad, h, gr, x, m = d
            if any(not 1 <= len(t.encode()) <= 32 or re.search(r"[\x00-\x20\x7f]", t) for t in d[:3]):
                raise ValueError("ad")
            if ad in ders:
                raise ValueError("tekrar")
            kisi = say(x, 1000, "kişi")
            if len(m) != n or set(m)-set("01"):
                raise ValueError("maske")
            ders[ad] = h, gr, kisi, m
        except ValueError as e:
            raise ValueError(f"{i} {e}")
    if len(ders) > n*len(oda):
        return "olanaksız"
    yer = {}
    kalan = 20000

    def secenek(ad):
        h, gr, x, m = ders[ad]
        for t, uygun in enumerate(m):
            if uygun == "0" or any(t == z and (ders[b][0] == h or ders[b][1] == gr)
                                   for b, (z, _) in yer.items()):
                continue
            for r, k in enumerate(oda):
                if x <= k and (t, r) not in yer.values():
                    yield t, r

    def ara():
        nonlocal kalan
        if len(yer) == len(ders):
            return True
        alan = {a: list(secenek(a)) for a in ders if a not in yer}
        ad = min(alan, key=lambda a: len(alan[a]))
        for k in alan[ad]:
            kalan -= 1
            if kalan < 0:
                raise ValueError("bütçe")
            yer[ad] = k
            if ara():
                return True
            del yer[ad]
        return False

    if not ara():
        return "olanaksız"
    sonuc = []
    bos = 0
    for a, (t, r) in sorted(yer.items(), key=lambda v: v[1]):
        h, grup, x, _ = ders[a]
        sonuc.append(f"{t+1} {r+1} {a} {h} {grup}")
        bos += oda[r]-x
    return "\n".join(sonuc+[f"boş koltuk {bos}"])


yuk = "8 15 20 30 40\n" + "\n".join(f"D{i} H{i%5} G{i%7} {10+i%20} 11111111" for i in range(24))
vakalar = [
    ("2 20 30\nFizik Ali A 25 10\nTürkçe Ali B 20 11",
     "1 2 Fizik Ali A\n2 1 Türkçe Ali B\nboş koltuk 5"),
    ("1 20 20\nA O G 10 1\nB O H 10 1", "olanaksız"),
    ("1 20 20\nA O G 10 1\nB P G 10 1", "olanaksız"),
    ("1 20\nA O G 21 1", "olanaksız"), ("2 20\nA O G 1 00", "olanaksız"),
    ("3 10\nA O X 1 110\nB P Y 2 101\nC Q Z 3 101",
     "1 1 B P Y\n2 1 A O X\n3 1 C Q Z\nboş koltuk 24"),
    ("", "HATA ders"), ("2 30\nA B C 20 1", "HATA 1 maske"),
    ("1 10\nA B C 1 1\nA X Y 1 1", "HATA 2 tekrar"),
    ("2 0\nA B C 20 10", "HATA kapasite"), ("1 1\nD", "HATA 1 alan"),
    ("1 2 4\nA B C 2 1\nB E F 4 1", None), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py ders
if __name__ == "__main__":
    basla(isle)
