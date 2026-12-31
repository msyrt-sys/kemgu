"""Ek havuz. Her deneme aynı kaynak yamasından ve aynı tohumdan kurulur."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kusak import metin, yaz
from kur import derle, kopyala
from olc import girdiler, kur, olc, topla
from olcek import islevler, kaynak


def degistir(s, eski, yeni):
    if s.count(eski) != 1:
        raise ValueError(eski)
    return s.replace(eski, yeni)


def tur(s, no):
    if no == "son":
        return s
    if no == 2:
        s = degistir(s, "(v & (0 - 64)) != p.sayi_surum", "v < p.sayi_surum")
        return degistir(s, """    eğer p.gecici_son < dizi_boyut(p.gecici_cocuk) { dizi_yaz(p.gecici_cocuk, p.gecici_son, c); }
    değilse { dizi_ekle(p.gecici_cocuk, c); }
    p.gecici_son = p.gecici_son + 1;""", """    değişken j: tam32 = p.gecici_son;
    eğer j < dizi_boyut(p.gecici_cocuk) { dizi_yaz(p.gecici_cocuk, j, c); }
    değilse { dizi_ekle(p.gecici_cocuk, c); }
    p.gecici_son = j + 1;""")
    hane = 'eğer (v olarak dtam64) < 10 { ver hane_str(v olarak tam32); }'
    if no == 1:
        return degistir(s, hane, 'eğer (v >= 0) ve (v < 10) { ver hane_str(v olarak tam32); }')
    s = degistir(s, hane, 'eğer v == 0 { ver "0"; }')
    s = degistir(s, """        eğer dizi_boyut(p.sayi_yanit) == 0 { dizi_kapasite_ayarla(p.sayi_yanit, dizi_boyut(p.a_tk)); }
        iken dizi_boyut(p.sayi_yanit) <= n""", """        değişken son: tam32 = dizi_boyut(p.a_tk);
        eğer dizi_boyut(p.sayi_yanit) == 0 { dizi_kapasite_ayarla(p.sayi_yanit, son); }
        iken dizi_boyut(p.sayi_yanit) < son""")
    return degistir(s, "    iken i < p.gecici_son {", """    değişken son: tam32 = p.gecici_son;
    iken i < son {""")


def olcum(d, no, ir):
    a = kur(d, ir)
    g = girdiler(d)
    for ad, n in (("sabit", 256), ("ciplak", 512)):
        p = d / (ad + ".kem")
        yaz(p, kaynak(ad, n))
        g[ad] = [p]
    for ad, args in g.items():
        t = olc(d, a, args)
        v = islevler(t)
        toplam = [sum(s) for s in zip(*(topla(m) for m in t.values()))]
        bayt = sum(m.get("tam64_str", [0] * 5)[2] for m in t.values())
        print(no, ad, *toplam, v["sayi_sor"], v["tam64_str"] + v["hane_str"],
              bayt, v["cocuk_it"], v["gecici_dugum"], v["ciplak_mi"], flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="tur250-") as tmp:
        d = Path(tmp)
        p = kopyala(d)
        s = metin(p)
        print("tur girdi komut istek bayt büyüme birleşim soru sayı sayı_bayt it düğüm arama")
        olcum(d, "taban", metin(Path("build/codegen.ll")))
        for no in (1, 2, 3, "son"):
            yaz(p, tur(s, no))
            olcum(d, no, derle(p).decode("utf-8"))
