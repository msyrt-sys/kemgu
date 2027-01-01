"""Küçük programları tanımdan ve daha önce incelenmiş sınama kümelerinden al."""
from dataclasses import dataclass, field
from pathlib import Path
import re
import runpy
import shutil
import subprocess

from madde import DIZIN, TANIM, oku
import dilkural134
import dt129
import panik129
import sayi129
import yer129
from ornek129 import ana


DER = shutil.which("build/codegen")


def kos(*komut, **ek):
    return subprocess.run(komut, timeout=8, capture_output=True, **ek)


@dataclass(frozen=True)
class Tanik:
    kaynak: str
    kod: str = ""
    cikti: str = ""
    hata: str = ""
    cikis: int = 0
    moduller: dict = field(default_factory=dict)
    dosya: bytes | None = None
    arg: tuple = ()
    ileti: tuple = ()
    yol: Path | None = None


def oncekiler():
    for kural, bloklar in oku(TANIM.read_text(encoding="utf-8")).items():
        for i, (o, satir) in enumerate(bloklar, 1):
            yield f"{kural}#{i}", (Tanik(o.kaynak, o.beklenen) if satir else
                                    Tanik(o.kaynak, cikti=o.cikti, cikis=int(o.beklenen)))

    for grup in (dt129.dil, dt129.modul, dt129.bellek, dt129.es, sayi129.sayi,
                 panik129.panik, yer129.dosya, yer129.ayrilmis, yer129.metin):
        for o in grup():
            if o.arg or o.girdi or o.bagla or o.yalniz_kontrol:
                continue
            for i, (arg, cikti, hata) in enumerate(o.turlar or [((), o.cikti, o.hata)]):
                ad = o.ad + (f"-{i}" if o.turlar else "")
                yield ad, Tanik(o.kaynak, o.ret.partition(":")[0], cikti, hata,
                                -6 if hata else 0, o.dosya, arg=arg, ileti=o.bildirim)

    # 134 soru metnini ve ayrı tabloda tutulan, gözden geçirilmiş
    # beklentilerini kullan. Bekleme deneyi ayrı bir koşucu gerektiriyor.
    eski = Path("test/dilkural129/sorular134.tsv").read_text(encoding="utf-8").splitlines()[1:]
    for satir, (ad, dosyalar) in zip(eski, dilkural134.kaynaklar(), strict=True):
        no, _, _, bek = satir.split("\t")
        if no != ad:
            raise ValueError(f"134 soru sırası {no} ≠ {ad}")
        if bek == "bekliyor" or "dosya=" in bek:
            continue
        kod = ",".join(re.findall(r"([A-Z]+\d{3}):\d+:\d+", bek))
        hata, _, cikti = bek.partition("|") if bek.startswith("panik ") else ("", "", bek)
        yield ad, Tanik(dosyalar.pop("ana.kem"), kod, "" if kod else cikti.replace(r"\n", "\n"),
                        "PANIK: " + hata[6:] + "\n" if hata else "", -6 if hata else 0, dosyalar)

    karar = runpy.run_path(str(DIZIN.parent / "kural171/kapi.py"))
    for o in karar["ornekler"]():
        yield "K" + o.ad.replace(" ", ""), Tanik(o.kaynak, o.tani, o.cikti,
                               "PANIK: sifira bolme\n" if o.iz is not None else "",
                               -6 if o.iz is not None else 0, dosya=o.iz,
                               ileti=(o.baslik,) if o.baslik else ())

    # Kural korpusundaki çok dosyalı girişin asıl yolunu koru.
    for yol in Path("test/kural_korpus").glob("*.kem"):
        kaynak = yol.read_text(encoding="utf-8")
        m = re.match(r"// RET (\w+) \d+ \d+ (\d+)\n", kaynak)
        if m:
            iyi = yol.with_name(yol.stem + "_ok.kem")
            yield "k" + m[2], Tanik(iyi.read_text(encoding="utf-8"), yol=iyi)
            yield "k" + m[2] + "-ret", Tanik(kaynak, m[1], yol=yol)


def cift(ad, kaynak, once, sonra, kod, cikti=""):
    if kaynak.count(once) != 1 or once == sonra:
        raise ValueError(f"{ad} değişiklik tek olmalı")
    yield ad, Tanik(kaynak, cikti=cikti)
    yield ad + "-ret", Tanik(kaynak.replace(once, sonra), kod)


def ekler():
    yield from cift("aralık", ana("yazdir_tam(-1);"), "-1", "1..2", "P122", "-1\n")
    yield from cift("yorum", ana("/* dış /* iç */ */ yazdir_tam(1);"), "*/ */", "*/", "L012", "1\n")
    yield from cift("üst", ana("değişken bölge1 = 2;"), "bölge1", "bölge", "P046")
    yield from cift("koşul", ana("iken yanlış { ver 1; }"), "yanlış", "1", "T021")
    yield from cift("sonuç", ana(""), "ver 0", 'ver "0"', "T020")
    yield from cift("üye", ana("değişken d: Dizi<tam32> = [1,2]; yazdir_tam(d[1]);"),
                    "1,2", '1,"2"', "T013", "2\n")
    yield from cift("okuma", ana("değişken d: Dizi<tam32> = [1]; yazdir_tam(d[0]);"),
                    "d[0]", "d[yanlış]", "T005", "1\n")
    yield from cift("ileti", ana("yazdir_tam(f(4));", "işlev f(x: tam32) -> tam32 { ver x; }\n"),
                    "f(4)", "f()", "T010", "4\n")
    yield from cift("geniş", ana("değişken x: tam64 = 4; yazdir_tam(x olarak tam32);"),
                    "x olarak tam32", "x", "T001", "4\n")
    yield from cift("alan-yaz", ana("değişken k = K { a: 1 }; değişken f = || { değişken v = k; v.a = 5; ver v.a; }; yazdir_tam(f());",
                                   "yapı K { a: tam32; }\n"), "v.a = 5", "k.a = 5", "T022", "5\n")
    yield from cift("hedef", ana("değişken k = K { a: 1 }; değişken r = &değişken k; değişken f = || { r.a = 5; }; f(); yazdir_tam(k.a);",
                                "yapı K { a: tam32; }\n"), "&değişken k", "&k", "T022", "5\n")
    yield from cift("sayı", ana("değişken x: tam32 = 1; yazdir_tam(x + 2);"),
                    "x + 2", 'x + "2"', "T003", "3\n")
    yield from cift("anahtar", ana("yazdir_tam(kimlik(4));", "işlev kimlik<T,>(x: T) -> T { ver x; }\n"),
                    "<T,>", "<>", "P024", "4\n")
    yield from cift("doğruluk", ana("değişken n: tam32 = 1; değişken r = &n; eşleş r { 0 => {} x => { yazdir_tam(*x); } }"),
                    "x => { yazdir_tam(*x); }", "", "M001", "1\n")
    yield from cift("şerit", ana("değişken v: vektör<tam32,4> = vektor_doldur(2); yazdir_tam(vektor_eleman(v,1));"),
                    "v,1", "v,yanlış", "V020", "2\n")
    yield from cift("vektör", ana("değişken v: vektör<tam32,4> = vektor_doldur(2); değişken w = v + v; yazdir_tam(vektor_eleman(w,0));"),
                    "v + v", 'v + "1"', "V004", "4\n")
    yield from cift("adım", ana("değişken x = 4; değişken y = &değişken x; güvensiz { *y = 5; } yazdir_tam(x);"),
                    "güvensiz ", "", "T022", "5\n")
    yield from cift("kaynak-tipi", ana("""// Bölgenin tek öğesini okumak için bellek izni al.
değişken y: yetki<Bellek> = yetki_olustur(3, 3);
değişken p: *tam32 = bölge_al(y, 1);
geri_al(y);
güvensiz { p[0] = 7; yazdir_tam(p[0]); }"""), "bölge_al(y, 1)", "bölge_al(y, doğru)", "BL002", "7\n")
    yield from cift("zaman", ana("yazdir_tam(g(K { n: 1 }));", """yapı K { n: tam32; }
uygula K { gerçekzamanlı işlev al(&kendin) -> tam32 { ver 3; } }
gerçekzamanlı işlev g(k: K) -> tam32 { ver k.al(); }
"""), "gerçekzamanlı işlev al", "işlev al", "RT004", "3\n")
    yield from cift("gizli", ana("değişken x: sabitsüre<tam32> = sabitsüre_olustur(8); yazdir_tam(ifşa(x + 2));"),
                    "x + 2", "x / 2", "CT004", "10\n")
    yield from cift("kilit", ana("değişken k = kilit_olustur(); kilit_yok(k);"),
                    "kilit_yok(k)", "semafor_yok(k)", "T001")
    yield from cift("bayt", ana('değişken d = metin_baytlari("abc"); yazdir_metin(metin_baytlardan(d,0,2));'),
                    "d,0,2", "d,0,yanlış", "T001", "ab\n")
    yield from cift("örtük", ana("değişken x: tam32 = 257; değişken y = x olarak sabitsüre<tam8>; yazdir_tam(ifşa(y) olarak tam32);"),
                    "x: tam32", "x: tam64", "E004", "1\n")
    yield from cift("kopyalanan", ana("""değişken x = 7; değişken d: Dizi<&tam32> = [&x];
değişken f = || d;
{ değişken y = 9; dizi_ekle(f(), &x); }
yazdir_tam(*d[1]);"""), "f(), &x", "f(), &y", "G006", "7\n")
    yield from cift("aynı-dizi", ana("""değişken d: Dizi<tam32> = [1]; değişken e: Dizi<tam32> = [2];
uzat(&değişken d, e); yazdir_tam(dizi_boyut(d));""", """işlev uzat(a: &değişken Dizi<tam32>, b: Dizi<tam32>) { dizi_ekle(a, b[0]); }
"""), "d, e)", "d, d)", "T054", "2\n")
    yield from cift("sakla", ana("""değişken x = 2;
değişken d: Dizi<tam32> = [];
sakla(d, x); yazdir_tam(d[0]);""", """işlev sakla<T>(d: Dizi<T>, x: T) {
değişken f = |y: T| { dizi_ekle(d, y); };
f(x);
}
"""), "Dizi<tam32> = [];\nsakla(d, x); yazdir_tam(d[0]);",
                    "Dizi<&tam32> = [];\nsakla(d, &x); yazdir_tam(*d[0]);", "G006", "2\n")
    yield from cift("varsayılan", ana("değişken a = A { n: 1 }; yazdir_tam(a.al());",
                                   """özellik P { işlev al(kendin) -> tam32 { ver 2; } }
yapı A { n: tam32; }
uygula P için A {}
"""), "yapı A", "yapı tekkez A", "L001", "2\n")
    yield from cift("işlem", ana("""// Bilet tek çağrıda açılmalı.
değişken x: tekkez<tam32> = tekkez_olustur(5);
değişken f = || kullan(x);
yazdir_tam(f());"""), "f =", "f: işlev() -> tam32 =", "LC001", "5\n")
    yield from cift("isimsiz", ana("""değişken k = K { r: tekkez_olustur(5) };
kullan(k.r); imha(k);""", """// Alanın kendisi de bir kez tüketilmelidir.
yapı tekkez K { r: tekkez<tam32>; }
"""), "kullan(k.r);", "k.r;", "L001")
    yield from cift("sınırlı", ana("yazdir_tam(g(K { n: 1 }));", """özellik P { işlev al(&kendin) -> tam32; }
yapı K { n: tam32; }
uygula P için K { gerçekzamanlı işlev al(&kendin) -> tam32 { ver 3; } }
gerçekzamanlı işlev g(k: K) -> tam32 { ver k.al(); }
"""), "g(k: K)", "g<T:P>(k: T)", "RT005", "3\n")
    yield "eksi-öğe", Tanik(ana("""// Eksi uzunluğun tahsisten önce durduğunu sına.
değişken y: yetki<Bellek> = yetki_olustur(3, 3);
değişken n: tam64 = -1;
değişken p: *tam32 = bölge_al(y, n);
geri_al(y);"""), hata="PANIK: bellek bitti\n", cikis=-6)


def ikinci_tur():
    serit = "değişken v: vektör<tam32,4> = vektor_doldur(3);\n"
    yield from cift("vektör-alanı", ana(serit + "yazdir_tam(vektor_eleman(v, 0));"),
                    "vektor_eleman(v, 0)", "v.alan", "T007", "3\n")
    yield from cift("vektör-döngü", ana(serit + "değişken d = [3, 3]; için x: d { yazdir_tam(x); }"),
                    "için x: d", "için x: v", "T027", "3\n" * 2)
    govde = ana("değişken v = m::al(); eşleş v { m::V::A => { yazdir_tam(9); } _ => {} }", "kullan m;\n")
    for onek in ("genel ", ""):
        ek = {"m.kem": onek + "çeşit V { A } genel işlev al() -> V { ver V::A; }"}
        if onek:
            yield "özel-çeşit", Tanik(govde, cikti="9\n", moduller=ek)
        else:
            yield "özel-çeşit-ret", Tanik(govde, "T041", moduller=ek)
    modul = {"m.kem": "genel işlev oku() -> tam32 { ver 4; }"}
    kod = ana("yazdir_tam(iç::al());", """modül iç {
kullan m;
genel işlev al() -> tam32 { ver m::oku(); }
}
""")
    yield "iç-yol", Tanik(kod, cikti="4\n", moduller=modul)
    yield "iç-yol-ret", Tanik(kod.replace("iç::al()", "m::oku()"), "T016", moduller=modul)
    tut = "değişken f = dosya_gecersiz();\n"
    yield from cift("tutamaç-dönüşüm", ana(tut + "değişken k = f; dosya_kapat(k);"),
                    "k = f", "k = 0 olarak DosyaTutamacı", "E002")
    yield from cift("tutamaç-eşit", ana(tut + "eğer değil dosya_gecerli(f) { yazdir_tam(1); }"),
                    "değil dosya_gecerli(f)", "f == f", "T053", "1\n")


def ucuncu_tur():
    yield from cift("vektör-dönüşüm", ana("""değişken v: vektör<tam64,2> = vektor_doldur(7);
değişken w = v olarak vektör<tam32,2>;
yazdir_tam(vektor_eleman(w, 0) olarak tam32);"""), "vektör<tam32,2>", "vektör<tam8,2>", "E004", "7\n")
    yield from cift("kapanış-ömrü", ana("""değişken d: Dizi<işlev() -> tam32> = [];
ekle(d);
değişken f = d[0]; yazdir_tam(f());""", """işlev ekle(d: Dizi<işlev() -> tam32>) {
değişken m = metin_birlestir("a","b");
değişken n = metin_uzunluk(m);
dizi_ekle(d, || n);
}
"""), "|| n", "|| metin_uzunluk(m)", "G006", "2\n")
    yield from cift("özellik-adı", ana("yazdir_tam(al(K { a: 1 }));", """özellik P {}
yapı K { a: tam32; }
uygula P için K {}
işlev al<T: P>(n: T) -> tam32 { ver 3; }
"""), "T: P", "T: Yok", "T031", "3\n")
    yield from cift("kesir-sınırı", ana("değişken x = f(3.0); yazdir_tam(x olarak tam32);",
                                        "işlev f<T>(x: T) -> T { ver x + 1.5; }\n"),
                    "f(3.0)", "f(3)", "T001", "4\n")
    yield from cift("küresel-üye", ana("yazdir_tam(m::oku());", """modül m {
küresel değişken x: tam32 = 2;
genel işlev oku() -> tam32 { güvensiz { ver x; } }
}
"""), "küresel değişken", "genel küresel değişken", "P051", "2\n")


def tamamlayici():
    # İki tip parçasının yanında aynı kuralları çalışan birer çağrıyla da sına.
    govde = ana("değişken k = m::kur(); yazdir_tam(k.a);", "kullan m;\n")
    for acik in (True, False):
        erisim = "genel " if acik else ""
        kod = "genel yapı K { " + erisim + "a: tam32; } genel işlev kur() -> K { ver K { a: 6 }; }"
        ad = "görünürlük" if acik else "görünürlük-ret"
        yield ad, Tanik(govde, "" if acik else "T045", "6\n" if acik else "", moduller={"m.kem": kod})
    yield from cift("sıradan-tip", ana("""// Biletin içeriği açılınca sıradan argüman olabilir.
değişken t: tekkez<tam32> = tekkez_olustur(7);
yazdir_tam(al(kullan(t)));""", "işlev al<T>(x: T) -> T { ver x; }\n"),
                    "yazdir_tam(al(kullan(t)))", "yazdir_tam(kullan(al(t)))", "LR002", "7\n")
    yield from cift("imza", ana("""değişken f: işlev(tam32,tam64) -> tam32 = al;
yazdir_tam(f(1,2));""", "işlev al(x: tam32, y: tam64) -> tam32 { ver x; }\n"),
                    "işlev(tam32,tam64)", "işlev(tam64,tam32)", "T001", "1\n")
    yield from cift("yük-boş", ana("eşleş tamam(42) { tamam(n) => { yazdir_tam(n); } hata(_) => {} }"),
                    "hata(_) => {}", "hata(e) => { yazdir_tam(e+1); }", "T014", "42\n")
    yield from cift("dal", ana("eğer doğru { yazdir_tam(1); }"), "doğru", "3", "T021", "1\n")
    yield from cift("kopya-dizi", ana("değişken d: Dizi<tam32> = [1]; yaz(d); yazdir_tam(d[0]);",
                                    "işlev yaz(d: Dizi<tam32>) { d[0] = 2; d = [3]; }\n"),
                    "d = [3]", "d = [yanlış]", "T013", "2\n")
    yield from cift("kısaltma", ana("değişken n: tam8 = 127; yazdir_tam((n+1) olarak tam32);"),
                    "127", "128", "T043", f"{-2**7}\n")
    yield from cift("bölüm", ana("değişken n: tam32 = -7; yazdir_tam(n/2); yazdir_tam(n%2);"),
                    "n/2", 'n/"2"', "T003", "-3\n-1\n")
    yield from cift("geçersiz-dosya", ana('değişken f = dosya_gecersiz(); dosya_kapat(f); yazdir_tam(dosya_bayt_oku(f));'),
                    "dosya_kapat(f)", "dosya_kapat(1)", "T001", "-2\n")
    # Numaraları ayrı ayrı sınarken hiçbir aygıta veya dosyaya erişme.
    for i, tip in enumerate(("Dosya", "Soket", "Bellek", "Donanim", "OTP_Anahtar", "MMIO"), 1):
        yield from cift("kaynak-" + tip, ana(f"""// Yalnız kaynak numarası ile izin tipinin uyumunu sına.
değişken y: yetki<{tip}> = yetki_olustur({i}, 3);
geri_al(y);"""), f"({i}, 3)", f"({i % 6 + 1}, 3)", "T001")


YENI = (ekler, ikinci_tur, ucuncu_tur, tamamlayici)


def katalog():
    sonuc = {}
    for grup in (oncekiler, *YENI):
        for ad, o in grup():
            if ad in sonuc or not o.kaynak.strip():
                raise ValueError(f"{ad} çift ad veya boş program")
            sonuc[ad] = o
    return sonuc
