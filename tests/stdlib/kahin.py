"""H3. Aynı sabit genişlikli veri dosyası, modül ve kip başına tek derleme."""

import bisect
from datetime import date
from fractions import Fraction
import heapq
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys
import tempfile
from collections import deque

from ortak import derle, kos, kutuphane, oku

TOHUM = 902026
URETEC = random.Random(TOHUM)
CIFTLER = [(0, 0), (1, 1), (9999, 9999), (9999, 0)] + [
    (URETEC.randrange(10000), URETEC.randrange(10000)) for _ in range(2000)
]
GIRDI = "".join(f"{a:04}{b:04}" for a, b in CIFTLER)
SUR = """
işlev bildir(x: tam32) { yazdir_metin(tam_metin(x olarak tam64)); }
işlev sec(x: seçimlik<tam32>) {
    eşleş x {
        hiç => { yazdir_metin("yok"); }
        değer(v) => { bildir(v); }
    }
}
işlev dene(a: tam32, b: tam32) {
    değişken d: Dizi<tam32> = [a, b, a % 37, b % 41, a % 23];
    değişken s: metin = tam_metin(a olarak tam64);
    ISLEM
}
işlev main() -> tam32 {
    değişken veri: metin = dosya_oku("ciftler");
    değişken i: tam32 = 0;
    iken i < metin_uzunluk(veri) {
        dene(metin_tam(metin_kes(veri, i, 4)) olarak tam32,
             metin_tam(metin_kes(veri, i + 4, 4)) olarak tam32);
        i = i + 8;
    }
    ver 0;
}
"""


def ikinci(d):
    heapq.heapify(d)
    heapq.heappop(d)
    return heapq.heappop(d)


def kesir(a, b, _):
    if not b:
        return "0/0"
    f = Fraction(a - 5000, b)
    return f"{f.numerator}/{f.denominator}"


def tablo(a, b, _):
    t = {a: b, a + 7: a}
    del t[a]
    return [t.get(a, "yok"), t[a + 7]]


# Her satırdaki son işlev yalnız Python girdisini görür.
DENEY = {
    "paralel": (
        """değişken xs = esle(d, |x: tam32| x*2, 4);
        bildir(indirge(xs, 0, |x: tam32, y: tam32| x+y, 4));
        bildir(sirala(xs, 4)[0]);
        değişken satırlar: Dizi<metin> = [s, "ç", ""];
        için n: satir_esle(satırlar, |p: metin| metin_uzunluk(p), 4) { bildir(n); }""",
        lambda a, b, d: [2*sum(d), 2*min(d), len(str(a)), len("ç".encode()), 0],
    ),
    "gruplu": (
        """değişken t = grup_olustur(5);
        grup_koy(t, a, b);
        sec(grup_bul(t, a));
        bildir(dizi_boyut(grup_benzersiz(d)));
        grup_sil(t, a);
        sec(grup_bul(t, a));""",
        lambda a, b, d: [b, len(set(d)), "yok"],
    ),
    "temel/denetli": (
        """bildir(denetli_topla(a, 0 - b, "toplam"));
        bildir(denetli_carp(a, 0 - b, "çarpım"));
        yazdir_tam64(genis_deger((a - 5000) olarak tam64, (0 - b) olarak tam64));""",
        lambda a, b, d: [a - b, -a * b, (a - 5000) * 2**32 - b],
    ),
    "arama": (
        """değişken x: Dizi<tam32> = [0, a, a, a+1, 10001];
        bildir(alt_sinir(x,b)); bildir(ust_sinir(x,b));""",
        lambda a, b, d: [
            f([0, a, a, a + 1, 10001], b) for f in (bisect.bisect_left, bisect.bisect_right)
        ],
    ),
    "bit": (
        "bildir(bit_say(a*b)); bildir(bit_cevir(a,b%30));",
        lambda a, b, d: [(a * b).bit_count(), a ^ (1 << (b % 30))],
    ),
    "dizi": (
        "bildir(toplam_tam(d)); bildir(uzunluk(benzersiz(d)));",
        lambda a, b, d: [sum(d), len(set(d))],
    ),
    "dosya": (
        """eşleş yaz_metin("deneme",metin_birlestir("İ",s)) {
           hata(h)=>{yazdir_metin(h);}
           tamam(n)=>{eşleş boyut("deneme") {
               hata(h)=>{yazdir_metin(h);} tamam(k)=>{yazdir_metin(tam_metin(k));}
           }}
        }""",
        lambda a, b, d: len(f"İ{a}".encode()),
    ),
    "eslem": (
        """değişken k: Dizi<tam32> = [];
        değişken v: Dizi<tam32> = [];
        eslem_koy(k,v,a%5,a); eslem_koy(k,v,b%5,b);
        bildir(eslem_bul_ya_da(k,v,a%5,-1));""",
        lambda a, b, d: {a % 5: a, b % 5: b}[a % 5],
    ),
    "geometri": (
        "bildir(geo_uzaklik_kare(a,b,100,200));",
        lambda a, b, d: (a - 100) ** 2 + (b - 200) ** 2,
    ),
    "istatistik": (
        "sec(ist_medyan(d)); sec(ist_en_sik(d));",
        lambda a, b, d: [statistics.median(d), statistics.mode(d)],
    ),
    "json": (
        """değişken t: metin = metin_birlestir("[",metin_birlestir(s,",true,null]"));
        eşleş json_ayristir(t) { hata(h)=>{yazdir_metin(h);} tamam(x)=>{yazdir_metin(yaz(x));} }""",
        lambda a, b, d: json.dumps([a, True, None], separators=(",", ":")),
    ),
    "karma": (
        "bildir(karma_modcarp(a*10000,b*10000));",
        lambda a, b, d: (a * b * 10**8) % 1000000007,
    ),
    "kesir": (
        """değişken x: Dizi<tam32> = kesir_olustur(a-5000,b);
        yazdir_metin(metin_birlestir(tam_metin(kesir_pay(x) olarak tam64),
                   metin_birlestir("/",tam_metin(kesir_payda(x) olarak tam64))));""",
        kesir,
    ),
    "kuyruk": ("sec(kuyruk_on(kuyruk_cikar(d)));", lambda a, b, d: deque(d[1:]).popleft()),
    "matris": (
        """değişken x: Dizi<tam32> = [a,b];
        değişken y: Dizi<tam32> = [b,3];
        bildir(mat_al(mat_carp(x,y,1,2,1),1,0,0));""",
        lambda a, b, d: sum(i * j for i, j in zip([a, b], [b, 3])),
    ),
    "metin": (
        """değişken t: metin = metin_birlestir("İç",s);
        bildir(karakter_sayisi(t)); yazdir_metin(yansit(t));
        yazdir_metin(tekrarla(t,b%15));
        yazdir_metin(birlestir_liste(bol(metin_birlestir(t,",,a,"), ','), "|"));""",
        lambda a, b, d: [
            len(f"İç{a}"),
            f"İç{a}"[::-1],
            f"İç{a}" * (b % 15),
            "|".join(f"İç{a},,a,".split(",")),
        ],
    ),
    "obek": ("sec(obek_tepe(obek_cek(obek_kur(d))));", lambda a, b, d: ikinci(d)),
    "opsiyonel": (
        """değişken x: seçimlik<tam32> = hiç;
        eğer a>b { x=değer(a); }
        bildir(ya_da_varsayilan(x,b));""",
        lambda a, b, d: max(a, b),
    ),
    "rastgele": (
        "bildir(rastgele_sonraki(a*10000+b+1));",
        lambda a, b, d: ((a * 10000 + b + 1) * 16807) % 2147483647,
    ),
    "regex": (
        """eşleş derle("^[1-4][0-9]+$") {
            hata(h)=>{yazdir_metin(h);}
            tamam(r)=>{eğer eslesir(&değişken r,s) { bildir(1); } değilse { bildir(0); }}
        }""",
        lambda a, b, d: int(bool(re.fullmatch("[1-4][0-9]+", str(a)))),
    ),
    "sirali": (
        "değişken x: Dizi<tam32> = hizli_sirala(d); için z: x { bildir(z); }",
        lambda a, b, d: sorted(d),
    ),
    "sonuc": (
        """değişken x: sonuç<tam32,tam32> = hata(1);
        eğer a<b { x=tamam(a); }
        bildir(ya_da(x,b));""",
        lambda a, b, d: min(a, b),
    ),
    "tablo": (
        """değişken t: Dizi<tam32> = tablo_olustur(7);
        tablo_koy(t,a,b); tablo_koy(t,a+7,a); tablo_sil(t,a); sec(tablo_bul(t,a)); sec(tablo_bul(t,a+7));""",
        tablo,
    ),
    "temel/karsilastir": ("bildir(karsilastir(a,b));", lambda a, b, d: (a > b) - (a < b)),
    "temel/matematik": (
        "bildir(ikili_obeb(a,b)); bildir(us_mod(a,b,997));",
        lambda a, b, d: [math.gcd(a, b), pow(a, b, 997)],
    ),
    "temel/sayisal": (
        "sec(medyan(d)); bildir(dizi_aralik(d));",
        lambda a, b, d: [statistics.median(d), max(d) - min(d)],
    ),
    "yigin": ("sec(yigin_tepe(yigin_cek(d)));", lambda a, b, d: d[:-1].pop()),
    "zaman": (
        "bildir(gun_numarasi(a%9999+1,b%12+1,a%28+1));",
        lambda a, b, d: (date(a % 9999 + 1, b % 12 + 1, a % 28 + 1) - date(1970, 1, 1)).days,
    ),
    "kilit": (
        """değişken k: Kilit = olustur();
        bildir(kilitle(k, || { ver a+b; })); yok_et(k);""",
        lambda a, b, d: a + b,
    ),
    "semafor": (
        """değişken k: Semafor = olustur(1+b%3);
        bildir(semaforda(k, || { ver a-b; })); yok_et(k);""",
        lambda a, b, d: a - b,
    ),
    "bariyer": (
        """değişken k: Bariyer = olustur(1);
        değişken i: tam32 = 0;
        iken i < a%5+1 { i=i+1+bekle(k); }
        yok_et(k); bildir(i);""",
        lambda a, b, d: a % 5 + 1,
    ),
    "ag": (
        """// Geçersiz portun soket açılmadan reddedilmesini sınar.
        değişken y: yetki<Soket> = yetki_olustur(2,3);
        eşleş baglan(y, "127.0.0.1", 65536+a*10000+b) {
            hata(h)=>{yazdir_metin(h);} tamam(c)=>{kapat(c); yazdir_metin("bağlandı");}
        }""",
        lambda a, b, d: "gecersiz host veya port",
    ),
}


def karsilastir(ad, gelen, beklenen):
    if gelen != beklenen:
        for i, (g, b) in enumerate(zip(gelen.splitlines(), beklenen.splitlines())):
            if g != b:
                raise ValueError(f"{ad} satır {i+1} gelen {g!r} beklenen {b!r}")
        raise ValueError(f"{ad} bayt sayısı {len(gelen)} beklenen {len(beklenen)}")


def dene(td, ad, kaynak, beklenen):
    for tah in (False, True):
        ikili = derle(td, kaynak, tah, tah)
        # Ağır vektörler aynı ikiliyle küçük partilerde, bölge ömrü sınırlı.
        parca = 800 if ad.startswith("kripto") else len(GIRDI)
        sonuc = bytearray()
        for i in range(0, len(GIRDI), parca):
            (td / "ciftler").write_text(GIRDI[i : i + parca], encoding="ascii")
            sonuc.extend(kos(ikili))
        karsilastir(ad, sonuc, beklenen)
    print(f"{ad} {len(CIFTLER)} × (düz, ASan+tahliye) geçti", flush=True)


def ana(td, secim):
    bilinmeyen = set(secim) - set(DENEY) - {"kripto"}
    if bilinmeyen:
        raise ValueError(f"Bilinmeyen modül {bilinmeyen}")
    for ad, (islem, hesap) in DENEY.items():
        if secim and ad not in secim:
            continue
        bek = []
        for a, b in CIFTLER:
            sonuc = hesap(a, b, [a, b, a % 37, b % 41, a % 23])
            bek.extend(sonuc if isinstance(sonuc, list) else [sonuc])
        dene(
            td,
            ad,
            kutuphane(ad) + SUR.replace("ISLEM", islem),
            "".join(f"{v}\n" for v in bek).encode(),
        )
    if not secim or "kripto" in secim:
        from kripto import dogrula

        dogrula(td, CIFTLER, dene)
    if not secim:
        yollar = {
            str(p.relative_to("stdlib").with_suffix("")) for p in Path("stdlib").rglob("*.kem")
        }
        if yollar != set(DENEY) | set(oku("tests/stdlib/kripto_moduller.txt").split()):
            raise ValueError("Modül kümesi değişmiş")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as gecici:
        ana(Path(gecici), sys.argv[1:])
