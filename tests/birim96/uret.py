"""H1/H2 için tohumlu çok dosyalı örnekler. Numaralar sıfırdan başlar."""
import argparse
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from random import Random

SEKILLER = (
    "ic", "tek_ad", "glob", "zincir", "takma", "secili", "elmas", "opak",
    "lineer", "yuk", "islev", "yapi", "cesit", "ortak", "sinir", "dondur",
    "al", "sabit", "kuresel", "rt", "ciplak", "sure", "kanal", "ikiz", "ozel",
)
TUR = [(s,) for s in SEKILLER] + list(combinations(SEKILLER, 2))
TOHUM = 962026
SAYI = 10 * len(TUR)


@dataclass
class Program:
    sekiller: tuple
    kaynak: dict
    sonuc: int
    ihlal: str
    once: str
    sonra: str

    def yaz(self, dizin, bozuk=False):
        dizin.mkdir(parents=True, exist_ok=True)
        for ad, kod in self.kaynak.items():
            if ad == "ana" and bozuk:
                if kod.count(self.once) != 1:
                    raise ValueError(f"Tek değişiklik uygulanamadı: {self.once}")
                kod = kod.replace(self.once, self.sonra)
            (dizin / f"{ad}.kem").write_text(kod, encoding="utf-8")

    def beklenen(self):
        return self.sonuc % 97, f"{self.sonuc}\n".encode()


# Her kusur tek bir kullanım yerinde. Sağlam ikizin katkısı daima n.
def sinama(i, n):
    if i == 0:
        return ("tip", "genel işlev aktar(x: tam32) -> tam32 { ver x; }",
                "", "", f"kok::aktar({n})", f"kok::aktar({n})", 'kok::aktar("x")')
    if i == 1:
        return ("arite", "genel işlev aktar(x: tam32) -> tam32 { ver x; }",
                "", "", f"kok::aktar({n})", f"kok::aktar({n})", "kok::aktar()")
    if i == 2:
        return ("gizli", f"""genel yapı Veri {{ genel ac: tam32; kapali: tam32; }}
genel işlev getir() -> Veri {{ ver Veri {{ ac: {n}, kapali: 0 }}; }}""",
                "", "değişken v = kok::getir();", "v.ac", "v.ac", "v.kapali")
    if i == 3:
        return ("cift", """// Bileti dosya sınırında yalnız bir kez tüket.
genel yapı tekkez Bilet { genel id: tam32; }
genel işlev yak(b: Bilet) { imha(b); }""",
                "kullan kok::{Bilet};", f"değişken b = Bilet {{ id: {n} }}; değişken p = b.id; kok::yak(b);",
                "p", "kok::yak(b);", "kok::yak(b); kok::yak(b);")
    if i == 4:
        return ("desen", f"""genel çeşit Sec {{ Dolu(tam32), Bos }}
genel işlev sec() -> Sec {{ ver Sec::Dolu({n}); }}""",
                """kullan kok::{Sec};
işlev ac(s: Sec) -> tam32 { eşleş s { Sec::Dolu(p) => { ver p; } Sec::Bos => { ver 0; } } }""",
                "", "ac(kok::sec())", "Sec::Bos => { ver 0; }", "")
    return ("sinir", f"""genel yapı Puan {{ genel p: tam32; }}
genel işlev puan() -> Puan {{ ver Puan {{ p: {n} }}; }}""",
            """kullan kok::{Puan};
özellik Deger { işlev say(&kendin) -> tam32; }
uygula Deger için Puan { işlev say(&kendin) -> tam32 { ver kendin.p; } }
işlev olc<T: Deger>(x: T) -> tam32 { ver x.say(); }""",
            "", "olc(kok::puan())", "olc(kok::puan())", f"olc({n})")


def uret(no, tohum=TOHUM):
    tur, indis = divmod(no, len(TUR))
    sekiller = TUR[indis]
    rng = Random((tohum << 32) + no)
    q = rng.randrange(1, 100000)
    ihlal, api, bas, giris, deger, once, sonra = sinama((tur + indis) % 6, q)
    dosya = {"kok": api + "\n"}
    ithal = ["kullan kok;"]
    tanim = []
    adim = []
    sonuc = q

    def ekle(ad, kod):
        dosya[ad] = dosya.get(ad, "") + kod + "\n"

    for s in sekiller:
        n = rng.randrange(2, 10000)
        x = str(n)
        ifade = f"kok::{s}({x})"
        kod = f"genel işlev {s}(n: tam32) -> tam32 {{ ver n; }}"
        hedef = "kok"
        katki = n
        if s == "ic":
            kod = "modül alt { modül dip { " + kod + " } }"
            ifade = f"kok::alt::dip::ic({n})"
        elif s in ("tek_ad", "glob", "zincir"):
            ara = "ara_" + s
            secim = "*" if s == "glob" else "{" + s + "}"
            ekle(ara, f"genel kullan kok::{secim};")
            if s == "zincir":
                ekle("dis", "genel kullan ara_zincir::{zincir};")
                ara = "dis"
            ithal.append(f"kullan {ara};")
            ifade = f"{ara}::{s}({n})"
        elif s == "takma":
            ithal.append("kullan kok olarak k;")
            ifade = f"k::takma({n})"
        elif s == "secili":
            ithal.append("kullan kok::{secili};")
            ifade = f"secili({n})"
        elif s == "elmas":
            for ad, ek in (("sol", 1), ("sag", 2)):
                ekle(ad, f"kullan kok;\ngenel işlev yol() -> tam32 {{ ver kok::elmas({n}) + {ek}; }}")
                ithal.append(f"kullan {ad};")
            ifade, katki = "sol::yol() + sag::yol()", 2*n + 3
        elif s == "opak":
            kod = """genel yapı opak Kasa { giz: tam32; }
genel işlev kapat(n: tam32) -> Kasa { ver Kasa { giz: n }; }
genel işlev oku(k: Kasa) -> tam32 { ver k.giz; }"""
            ifade = f"kok::oku(kok::kapat({n}))"
        elif s == "lineer":
            kod = """// Modülün verdiği fiş yalnız bir çağrıda harcanır.
genel yapı tekkez Fis { genel n: tam32; }
genel işlev al(n: tam32) -> Fis { ver Fis { n: n }; }
genel işlev bitir(f: Fis) -> tam32 { değişken a = f.n; imha(f); ver a; }"""
            adim.append(f"değişken fis = kok::al({n});")
            ifade = "kok::bitir(fis)"
        elif s == "yuk":
            kod = """genel çeşit Olay { Geldi(tam32), Yok }
genel işlev olay(n: tam32) -> Olay { ver Olay::Geldi(n); }"""
            ithal.append("kullan kok::{Olay};")
            tanim.append("işlev cozum(o: Olay) -> tam32 { eşleş o { Olay::Geldi(a) => { ver a; } Olay::Yok => { ver 0; } } }")
            ifade = f"cozum(kok::olay({n}))"
        elif s in ("islev", "yapi", "cesit", "ortak", "sinir"):
            hedef = "tur"
            if s == "islev":
                kod = "genel işlev ayni<T>(x: T) -> T { ver x; }"
                ithal.append("kullan tur::{ayni};")
                ifade = f"(ayni({2**33+n} olarak tam64) - {2**33}) olarak tam32"
            elif s == "yapi":
                kod = "genel yapı Kutu<T> { genel ic: T; }"
                ithal.append("kullan tur::{Kutu};")
                adim.append(f"değişken kutu: Kutu<tam32> = Kutu {{ ic: {n} }};")
                ifade = "kutu.ic"
            elif s == "cesit":
                kod = "genel çeşit Yuk<T> { Var(T), Eksik }"
                ithal.append("kullan tur::{Yuk};")
                tanim.append("işlev coz(y: Yuk<tam32>) -> tam32 { eşleş y { Yuk::Var(a) => { ver a; } Yuk::Eksik => { ver 0; } } }")
                ifade = f"coz(Yuk::Var({n}))"
            elif s == "ortak":
                kod = """genel işlev ikile<T>(x: T) -> T { ver x + x; }
genel işlev yerel(x: tam32) -> tam32 { ver ikile(x); }"""
                ithal.append("kullan tur::{ikile, yerel};")
                ifade, katki = f"ikile({n}) + yerel({n+1})", 4*n+2
            else:
                kod = """özellik Boy { işlev boy(&kendin) -> tam32; }
genel yapı Cisim { genel n: tam32; }
uygula Boy için Cisim { işlev boy(&kendin) -> tam32 { ver kendin.n; } }
genel işlev boyut<T: Boy>(x: T) -> tam32 { ver x.boy(); }"""
                ithal.append("kullan tur::{Boy, Cisim, boyut};")
                ifade = f"boyut(Cisim {{ n: {n} }})"
        elif s == "dondur":
            kod = "genel işlev ekle(n: tam32) -> işlev(tam32) -> tam32 { ver |a: tam32| a + n; }"
            adim.append(f"değişken art = kok::ekle({n});")
            ifade, katki = "art(3)", n+3
        elif s == "al":
            kod = "genel işlev uyg(f: işlev(tam32) -> tam32, n: tam32) -> tam32 { ver f(n); }"
            ifade, katki = f"kok::uyg(|a: tam32| a + 7, {n})", n+7
        elif s == "sabit":
            kod, ifade = f"genel sabit PAY: tam32 = {n};", "kok::PAY"
        elif s == "kuresel":
            kod = f"""küresel değişken sayac: tam32 = {n};
genel işlev ilerle() -> tam32 {{ güvensiz {{ sayac = sayac + 1; ver sayac; }} }}"""
            ifade, katki = "kok::ilerle()", n+1
        elif s in ("rt", "ciplak"):
            kip = "gerçekzamanlı" if s == "rt" else "çıplak"
            kod = kod.replace("genel işlev", f"genel {kip} işlev")
            tanim.append(f"{kip} işlev sar_{s}() -> tam32 {{ ver {ifade}; }}")
            ifade = f"sar_{s}()"
        elif s == "sure":
            kod = "genel işlev sure(n: sabitsüre<tam32>) -> sabitsüre<tam32> { ver n + n; }"
            ifade, katki = f"ifşa(kok::sure(sabitsüre_olustur({n})))", 2*n
        elif s == "kanal":
            kod = f"genel işlev ilet(k: kanal<tam32>) -> tam32 {{ kanal_gönder(k, {n}); ver 0; }}"
            tanim.append("""işlev haber() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    eşleş görev_başlat(|| kok::ilet(k)) {
        tamam(g) => { değişken a = kanal_al(k); ver a + görev_birleştir(g); }
        hata(_) => { ver 0; }
    }
}""")
            ifade = "haber()"
        elif s == "ikiz":
            kod = """yapı Ikiz { a: tam32; }
genel işlev kur(n: tam32) -> tam32 { değişken v = Ikiz { a: n }; ver v.a; }"""
            ekle("diger", kod.replace("a: n", "a: n + 1"))
            ithal.append("kullan diger;")
            ifade, katki = f"kok::kur({n}) + diger::kur({n})", 2*n+1
        elif s == "ozel":
            kod = """yapı Sakli { genel n: tam32; }
genel işlev yap(n: tam32) -> Sakli { ver Sakli { n: n }; }
genel işlev deger(k: Sakli) -> tam32 { ver k.n; }"""
            ifade = f"kok::deger(kok::yap({n}))"
        else:
            raise ValueError(s)
        ekle(hedef, kod)
        adim.append(f"toplam = toplam + ({ifade});")
        sonuc += katki

    ana = [*ithal, bas, *tanim, "işlev main() -> tam32 {", giris,
           f"değişken toplam: tam32 = {deger};", *adim,
           "yazdir_tam(toplam);", "ver toplam % 97;", "}"]
    ekle("ana", "\n".join(filter(None, ana)))
    return Program(sekiller, dosya, sonuc, ihlal, once, sonra)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("no", type=int)
    p.add_argument("dizin", type=Path)
    p.add_argument("--tohum", type=int, default=TOHUM)
    p.add_argument("--bozuk", action="store_true")
    a = p.parse_args()
    ornek = uret(a.no, a.tohum)
    ornek.yaz(a.dizin, a.bozuk)
    print(ornek.sekiller, ornek.ihlal if a.bozuk else ornek.beklenen())
