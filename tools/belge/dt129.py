"""Belgeden çıkarılan küçük tanıklar. Satır hesabı için değişiklikler yereldir."""
from ornek129 import Ornek, ana, cift


def dil():
    yield Ornek("ad", "SOZ.1.1.4.11", "\ufeff" + ana("""
değişken Ç = 3; değişken ç = 7;
değişken d: Dizi<tam32> = [Ç, ç];
yazdir_tam(d[0]*10+d[1]);""", "yapı opak K { n: tam32; }\n"), "37\n")
    yield from cift("nul", "SOZ.1.9", ana("// normal"), "normal", "\0", "L013")
    yield Ornek("metin", "SOZ.3.5.10.12.14", ana('''yazdir_metin(r#"a
b"#);
yaz_karakter(10 olarak karakter);
yazdir_tam('ğ' olarak tam32);
yaz_karakter(55296 olarak karakter);
yaz_karakter((-1) olarak karakter);
yazdir_karakter(1114112 olarak karakter);'''), "a\nb\n\n" + str("ğ".encode()[0]) + "\n���\n")
    yield Ornek("oncelik", "SOZDIZIM.1.2.4 SOZ.2.6", ana("""değişken d = [3,5];
yazdir_tam(-d[1] * 2 + 1);
eğer yanlış ve yan() { ver 1; }
eğer doğru veya yan() { yazdir_tam(7); }""",
        "işlev yan() -> mantıksal { yazdir_tam(0); ver doğru; }\n"), "-9\n7\n")
    yield from cift("atama", "SOZDIZIM.1.6", ana("değişken x = 1; x = 2; yazdir_tam(x);"),
                    "x = 2", "x += 2", "P101", "2\n")
    yield from cift("eksi-literal", "TIP.2.6", ana("değişken x = -2147483648; yazdir_tam(x);"),
                    "-2147483648", "-2147483649", "T001", "-2147483648\n")
    yield from cift("ifade-kati", "SOZDIZIM.2.12.13", ana("yazdir_tam(" + "("*900 + "7" + ")"*900 + ");"),
                    "7", "("*200 + "7" + ")"*200, "P073", "7\n")
    yield from cift("blok-kati", "SOZDIZIM.2.12.13", ana("{"*100 + "yazdir_tam(7);" + "}"*100),
                    "yazdir_tam(7);", "{"*100 + "}"*100, "P072", "7\n")
    yield from cift("donus", "SOZDIZIM.2.5.7.8", ana("g();", """işlev g() {
değişken d: Dizi<tam32> = [3,1]; için x: d { yaz_tam(x); }
ver;
}
"""), "ver;", "ver 1;", "T020", "31")
    # Gövde bir kat sayılır: 127 iç blok sınırda, bir fazlası dışarıda. Zincirde sınır 997 halka.
    yield from cift("ickat", "SOZDIZIM.2.9.10", ana("{ " * 127 + "yazdir_tam(7); " + "} " * 127),
                    "yazdir_tam(7);", "{ yazdir_tam(7); }", "P072", "7\n")
    yield from cift("zincir", "SOZDIZIM.2.9.10", ana("eğer yanlış { } " + "değilse eğer yanlış { } " * 997
                    + "değilse { yazdir_tam(7); }"),
                    "değilse { yaz", "değilse eğer yanlış { } değilse { yaz", "P073", "7\n")
    yield Ornek("sabit", "SOZDIZIM.3.5", ana("""yazdir_tam(f(a[0]));
eşleş b { değer(x) => { yazdir_tam(x.n); } hiç => { ver 1; } }""",
        """yapı K { n: tam32; }
sabit a: Dizi<tam32> = [7];
sabit f: işlev(tam32) -> tam32 = |x: tam32| x+1;
sabit b: seçimlik<K> = değer(K { n: 3 });
"""), "8\n3\n")
    yield from cift("ham", "TIP.3.10 BEL.4.2", ana("""değişken n: tam8 = 0;
güvensiz { değişken p = (&n) olarak *tam8; oku(p); }""",
        "işlev oku(p: *tam8) { güvensiz { yazdir_tam(metin_uzunluk(p olarak metin)); } }\n"),
        "güvensiz { yazdir", "{ yazdir", "E002", "0\n")
    yield from cift("alan", "TIP.4.3", ana("""değişken k = K { a: 1, b: 2 };
eşleş k { K { a, b } => { yazdir_tam(a); } }""", "yapı K { a: tam32; b: tam32; }\n"),
        "a, b", "a", "T012", "1\n")
    yield from cift("desen-islem", "TIP.7.12", ana("değişken x = 3; eşleş x { 3 => { yazdir_tam(7); } _ => { } }"),
                    "3 =>", "1 + 2 =>", "P220", "7\n")
    yield from cift("desen-turu", "TIP.7.13", ana("değişken x = 3; eşleş x { 3 => { yazdir_tam(7); } _ => { } }"),
                    "3 =>", "hiç =>", "T001", "7\n")
    yield Ornek("desen-basvuru", "TIP.7.14", ana('''değişken m = "a"; değişken n = 4;
eşleş &m { "a" => { yazdir_tam(7); } _ => { } }
eşleş &n { 4 => { yazdir_tam(8); } _ => { } }'''), "7\n8\n")
    yield from cift("desen-cift-basvuru", "TIP.7.16", ana("değişken n = 4; değişken r = &n; değişken rr = &r; "
                    "eşleş *rr { 4 => { yazdir_tam(7); } _ => { } }"), "eşleş *rr", "eşleş rr", "T001", "7\n")
    yield from cift("desen-dusus", "TIP.7.15", ana("değişken x = 'b'; değişken b: tekkez<tam32> = tekkez_olustur(7); "
                    "eşleş x { 'a' => { imha(b); ver 1; } } yazdir_tam(kullan(b));"), "yazdir_tam(kullan(b));", "yazdir_tam(0);", "L001", "7\n")
    yield from cift("desen-lineer-yuk", "TIP.11.6", ana("""değişken k = K::A(tekkez_olustur(7));
eşleş k { K::A(t) => { yazdir_tam(kullan(t)); } K::B => { } }""", "çeşit K { A(tekkez<tam32>), B }\n"),
                    "K::A(t) => { yazdir_tam(kullan(t)); }", "K::A => { }", "L001", "7\n")
    yield from cift("yakalanan-dizi", "TIP.5.9", ana("""değişken d: Dizi<tam32> = [1];
değişken f = || { d[0] = 5; };
f();
yazdir_tam(d[0]);"""), "d[0] = 5", "d = [5]", "T022", "5\n")
    yield from cift("yakala", "TIP.5.6", ana("değişken f = al(4); yazdir_tam(f());",
        'işlev al(x: tam32) -> işlev() -> tam32 { değişken m = "a"; ver || x; }\n'),
        "|| x", "|| metin_uzunluk(m)", "G005", "4\n")
    yield from cift("yerlesik", "TIP.5.7", ana('değişken f = metin_uzunluk;\nyazdir_tam(f("ağ"));'),
                    "metin_uzunluk", "dizi_al", "T002", "3\n")
    yield from cift("iki-sinir", "TIP.6.6.9 TIP.10.1.7", ana("""değişken k = K { x: 9 };
yazdir_tam(al(k));""", """özellik A { işlev n(&kendin) -> tam32 { ver 5; } }
özellik B { işlev m(&kendin) -> tam32; }
yapı K { x: tam32; }
uygula A için K {}
uygula B için K { işlev m(&kendin) -> tam32 { değişken v = *kendin; ver v.x; } }
işlev al<T: A + B>(t: T) -> tam32 { ver t.n() + t.m(); }
"""), "B için K", "K", "T030:9", "14\n")
    adlar = ",".join("A" + str(i) for i in range(256))
    yield from cift("varyant-sinir", "TIP.7.2", ana("değişken v = V::A255;",
                    "çeşit V { " + adlar + " }\n"), ",A255 ", ",A255,A256 ", "T052")
    yield from cift("ic-desen", "TIP.7.4.7.9 TIP.11.1.3", ana("""değişken d: seçimlik<V> = değer(V::Y(2,7));
eşleş d {
değer(V::Y(2,5)) => { ver 1; }
değer(V::Y(a,b)) => { yazdir_tam(10*a+b); }
değer(V::Z) => { ver 2; }
hiç => { ver 3; }
}
değişken z = V::Z;""", "çeşit V { Y(tam32,tam32), Z }\n"),
        "değer(V::Y(a,b)) => { yazdir_tam(10*a+b); }", "", "M001:4", "27\n")
    yield from cift("serit", "TIP.8.2.16.20", ana("""değişken i: sabitsüre<tam32> = sabitsüre_olustur(0);
değişken v: vektör<kesirli32,2> = vektor_doldur(3.0);
değişken w = vektor_eleman_yerlestir(v,ifşa(i),5.0);
değişken m: vektör<mantıksal,2> = vektor_kucuk(v,w);
eğer vektor_eleman(m,0) { yazdir_tam(vektor_eleman(v,0) olarak tam32); }"""),
        "ifşa(i)", "i", "CT002", "3\n")
    yield from cift("nominal", "TIP.9.2", ana("""değişken a: K<tam32> = K { x: 3 };
değişken b: K<tam32> = a;""", "yapı K<T> { x: T; }\n"), "b: K<tam32>", "b: K<tam64>", "T001")
    yield from cift("sarici", "TIP.9.4", ana("""değişken a: seçimlik<tam32> = değer(2);
değişken b: seçimlik<tam32> = a;"""), "b: seçimlik<tam32>", "b: seçimlik<tam64>", "T001")
    yield from cift("ozel-yontem", "TIP.10.10", ana("""değişken k = K { x: 1 };
yazdir_tam(k.al());""", """yapı K<T> { x: T; }
uygula K<tam32> { işlev al(kendin) -> tam32 { ver kendin.x; } }
"""), "x: 1", 'x: "a"', "T009:5", "1\n")
    yield from cift("ozyineleme", "TIP.12.3", ana("", """yapı K<T> { x: Dizi<T>; }
yapı A { k: K<A>; }
"""), "Dizi<T>", "T", "T050:2")
    yield Ornek("adres", "TIP.13.2", ana("""değişken a = 1; değişken b = 1;
değişken p = &a;
eğer p == &a ve p != &b { yazdir_tam(*p); }"""), "1\n")
    iyi, kotu = cift("tani", "TIP.13.6", ana('yazdir_tam(yarisi(6));',
        "işlev yarisi<T>(x: T) -> T { ver x / 2; }\n"),
        'yazdir_tam(yarisi(6))', 'yazdir_metin(yarisi("a"))', "T003", "3\n")
    kotu.bildirim = ("yarisi", "metin")
    yield iyi
    yield kotu


def modul():
    a = "genel işlev x() -> tam32 { ver 3; }\n"
    b = a.replace("3;", "7;")
    yield from cift("miras", "MOD.1.5", ana("yazdir_tam(m::x());",
        "kullan m; sabit Y: tam32 = 1;\n"), "kullan m;", "kullan n;", "T002:1",
        "3\n", dosya={"m.kem": a, "n.kem": a.replace("3;", "Y;")})
    yield from cift("belirsiz", "MOD.2.5", ana("yazdir_tam(m::x());",
        "kullan m::*; kullan n::*;\n"), "m::x", "x", "T042", "3\n",
        dosya={"m.kem": a, "n.kem": b})
    yield Ornek("ozellik", "MOD.2.8", ana("değişken k = K { n: 3 }; yazdir_tam(f(k));",
        """kullan m::{A};
yapı K { n: tam32; }
uygula A için K {}
işlev f<T:A>(t: T) -> tam32 { ver 1; }
"""), "1\n", dosya={"m.kem": "özellik A {}"})
    yield from cift("tekrar", "MOD.2.9.27", ana("yazdir_tam(ic::x());",
        "modül ic { genel kullan m::{x}; }\n"), "genel kullan", "kullan", "T002:3",
        "3\n", dosya={"m.kem": a})
    yield from cift("liste", "MOD.3.3", ana("yazdir_tam(x());", "genel kullan m::*;\n"),
                    "m::*", "m", "P051", "3\n", dosya={"m.kem": a})
    yield Ornek("disa", "MOD.2.11", ana("yazdir_tam(x());", a.replace("genel", "dışa")), "3\n")
    yield Ornek("yol", "MOD.2.12.13", ana("yazdir_tam(alt::ara::oku(alt::m::kur()));",
        "kullan alt::ara; kullan alt::m;\n"), "7\n", dosya={
            "alt/ara.kem": "kullan m; genel işlev oku(v: m::K) -> tam32 { ver v.n; }",
            "alt/m.kem": "genel yapı K { genel n: tam32; } genel işlev kur() -> K { ver K { n: 7 }; }",
            "m.kem": a})
    yield from cift("giris", "MOD.2.15", ana("", "kullan m;\n"), "kullan m;", "kullan ana;",
                    "T051", dosya={"m.kem": a})
    yield from cift("ic", "MOD.2.17", ana("yazdir_tam(m::x());",
        "kullan m;\nmodül k { işlev x() -> tam32 { ver 3; } }\n"),
        "m::x()", "m::k::x()", "T041", "3\n", dosya={"m.kem":
        "modül k { işlev x() -> tam32 { ver 3; } } genel işlev x() -> tam32 { ver k::x(); }"})
    yield Ornek("ozel", "MOD.2.19", ana("değişken v = m::al(); yazdir_tam(v.x);",
        "kullan m;\n"), "4\n", dosya={"m.kem":
        "yapı K { genel x: tam32; } genel işlev al() -> K { ver K { x: 4 }; }"})
    tip = "genel çeşit V { A } genel yapı K { genel x: tam32; }"
    for ad, yol, kod in [("uye", "m::Y", "T002"), ("cesit", "n::V", "T001"),
                         ("yok", "u::V", "T016")]:
        yield from cift(ad, "MOD.2.21.22.24", ana(
            "değişken a = m::V::A;\neşleş a { m::V::A => { yazdir_tam(1); } _ => {} }",
            "kullan m; kullan n;\n"), "m::V::A =>", yol + "::A =>", kod, "1\n",
            dosya={"m.kem": tip, "n.kem": tip + " genel sabit AYRI: tam32 = 9;"})
    sabit = "genel sabit S: tam32 = 5; genel sabit T: tam32 = 6;"
    yield from cift("adas", "MOD.2.30", ana("yazdir_tam(m::S + n::al());",
        "kullan n;\nmodül m { genel sabit S: tam32 = 10; }\n"), "m::S", "m::T", "T002:4", "15\n",
        dosya={"m.kem": sabit, "n.kem": "kullan m; genel işlev al() -> tam32 { ver m::S; }"})
    yield Ornek("yapi-yolu", "MOD.2.23", ana("""değişken a = m::K { x: 4 };
eşleş a { m::K { x } => { yazdir_tam(x); } }""", "kullan m;\n"), "4\n",
        dosya={"m.kem": tip})


def bellek():
    yield Ornek("kopya", "BEL.1.1.7.11.13 BEL.5.1", ana("""değişken x = 4;
değişken y = &x;
değişken d: Dizi<K> = [kur()];
değişken p = &d[0].n;
değişken q = &kur().n;
değişken s = [5,6];
f(x,d); x = 7;
yazdir_tam(*y); yazdir_tam(d[0].n); yazdir_tam(*p + *q + s[1]);""",
        """yapı K { n: tam32; }
işlev kur() -> K { ver K { n: 2 }; }
işlev f(a: tam32, d: Dizi<K>) { a = 9; d[0] = K { n: a }; }
"""), "7\n9\n10\n")
    yield Ornek("bolge", "BEL.1.8.9.17", ana("""değişken a = al("el");
değişken b = al("dal");
yazdir_metin(a[0]); yazdir_metin(b[0]);""",
        """işlev al(x: metin) -> Dizi<metin> {
değişken d: Dizi<metin> = [metin_birlestir(x,"ma")]; ver d;
}
"""), "elma\ndalma\n", kip=(0,2))
    yield from cift("dizi-yaz", "BEL.1.3", ana("değişken d: Dizi<tam32> = [1]; f(&değişken d); yazdir_tam(d[0]);",
        "işlev f(d: &değişken Dizi<tam32>) { dizi_yaz(d,0,2); }\n"),
        "&değişken Dizi", "&Dizi", "T022", "2\n")
    yield from cift("oge", "BEL.1.15", ana("""değişken d: Dizi<tam32> = [2];
değişken p = &d[0]; yazdir_tam(*p);"""), "&d", "&değişken d", "T022", "2\n")
    yield from cift("kacis", "BEL.1.16", ana("""değişken a = 2;
değişken k = Kap { b: &a }; değişken r = &değişken k;
değişken f = |x: tam32| { r.b = r.b; };
f(1); yazdir_tam(*k.b);""", "yapı Kap { b: &tam32; }\n"), "{ r.b = r.b;", "{ r.b = &x;", "G006", "2\n")
    yield from cift("parca", "BEL.2.5", ana("imha(kur());",
        "yapı tekkez K { x: tam32; }\nişlev kur() -> K { ver K { x: 1 }; }\n"),
        "imha(kur())", "kur().x", "L001")
    bilet = "// Biletin döngüde yalnız bir kez tüketilebilmesini sına.\ndeğişken a: tekkez<tam32> = tekkez_olustur(1);\n"
    yield from cift("dongu", "BEL.2.6", ana(bilet + "imha(a);"), "imha(a);",
                    "iken yanlış { imha(a); }", "L005")
    yield from cift("lineer", "BEL.2.8", ana(bilet + "imha(a);"),
                    "imha(a);", "değişken d = [a];", "LR002")
    izin = "// Bellek kaynağından yalnız okuma izni devret.\ndeğişken y: yetki<Bellek> = yetki_olustur(3,3);\n"
    yield from cift("kaynak", "BEL.3.2.6", ana("değişken t: tam16 = 3;\n" + izin +
        "değişken a = delege(y,1); geri_al(a); geri_al(y);"), "(3,3)", "(t,3)", "CP004")
    yield from cift("odunc", "BEL.3.5", ana(izin + "f(&y); geri_al(y);",
        "// Ödünç izin çağırana aittir.\nişlev f(y: &yetki<Bellek>) {}\n"),
        "{}", "{ geri_al(*y); }", "CP006")
    yield from cift("kuresel", "BEL.4.6", ana("güvensiz { yazdir_tam(m::oku()); }",
        "modül m { küresel değişken x: tam32 = 3; genel işlev oku() -> tam32 { güvensiz { ver x; } } }\n"),
        "m::oku()", "m::x", "T041", "3\n")
    yield from cift("ciplak", "BEL.4.7", ana("yazdir_tam(g());",
        "çıplak işlev f() -> tam32 { ver 3; }\nçıplak işlev g() -> tam32 { ver f(); }\n"),
        "çıplak işlev f", "işlev f", "E013:2", "3\n")


def es():
    yield from cift("gorev", "ES.1.3.4.5.7", ana("""değişken a = 3;
değişken d: Dizi<tam32> = [5];
değişken kopya = d;
eşleş görev_başlat(|| { d[0] = a; ver a; }) {
tamam(g) => {
a = 8;
yazdir_tam(görev_birleştir(g)); yazdir_tam(d[0]); yazdir_tam(a);
}
hata(e) => { ver 1; }
}"""), "a = 8;", "a = kopya[0];", "L002", "3\n3\n8\n")
    yield from cift("ortak", "ES.1.6", ana("""değişken k: kanal<Dizi<tam32>> = kanal_oluştur(1);
değişken a: Dizi<tam32> = [1];
değişken b: Dizi<tam32> = [2];
f(k,a,b);""", """işlev f(k: kanal<Dizi<tam32>>, x: Dizi<tam32>, y: Dizi<tam32>) {
kanal_gönder(k,x); yazdir_tam(y[0]);
}
"""), "f(k,a,b)", "f(k,a,a)", "L002", "2\n")
    # Kanal işlevin içinde kalıyorsa gönderilen dizi başka göreve geçmez.
    yield Ornek("ortak-yerel", "ES.1.6", ana("""değişken a: Dizi<tam32> = [2];
f(a,a);""", """işlev f(x: Dizi<tam32>, y: Dizi<tam32>) {
değişken k: kanal<Dizi<tam32>> = kanal_oluştur(1);
kanal_gönder(k,x); yazdir_tam(y[0]);
}
"""), "2\n")
    yield from cift("yeni", "ES.1.8.10", ana("""değişken k: kanal<Dizi<tam32>> = kanal_oluştur(1);
değişken a: Dizi<tam32> = [4];
kanal_gönder(k,a);
a = [3]; yazdir_tam(a[0]);"""), "a = [3];", "", "L002", "3\n")
    yield from cift("basvuru", "ES.1.9", ana("""değişken a = 3; değişken p = &a;
eşleş görev_başlat(|| a) {
tamam(g) => { yazdir_tam(görev_birleştir(g)); }
hata(e) => { ver 1; }
}"""), "|| a", "|| *p", "DRF008", "3\n")
    yield from cift("uc", "ES.4.2", ana("""değişken k: kanal<tam32> = kanal_oluştur(1);
g(gönderen(k)); yazdir_tam(kanal_al(k));""",
        "işlev g(x: gönderen<tam32>) { kanal_gönder(x,4); }\n"),
        "g(gönderen(k))", "g(k)", "T001", "4\n")
    yield Ornek("bekle", "ES.1.12.13", ana("""f(0); f(-1);""", """işlev f(n: tam32) {
değişken k: kanal<tam32> = kanal_oluştur(n);
değişken i = 0;
iken i < 16 { kanal_gönder(k,i); i = i+1; }
eşleş görev_başlat(|| { kanal_gönder(k,16); ver 0; }) {
tamam(g) => {
yazdir_tam(kanal_al(k)); görev_birleştir(g);
iken i > 0 { yaz_tam(kanal_al(k)); i = i-1; }
yazdir_satir();
}
hata(e) => { yazdir_metin(e); }
}
}
"""), ("0\n" + "".join(map(str, range(1,17))) + "\n") * 2)
    yield from cift("gercek", "ES.3.1.3.6", ana('eğer f("x") { yazdir_tam(1); }',
        "gerçekzamanlı işlev f(x: metin) -> mantıksal { ver doğru; }\n"),
        "doğru", "x == x", "RT004", "1\n")
    import platform
    mimari = "arm64" if platform.machine() == "aarch64" else "x86_64"
    yield from cift("cevrim", "ES.3.4.5 SOZ.1.11", ana("f();",
        'gerçekzamanlı işlev f() { güvensiz { satıriçi_asm { mimari: ' +
        mimari + ' şablon: "nop" çevrim: 1 } } }\n'), "çevrim: 1", "", "RT007")


def ayni():
    tip = "genel çeşit V { A }"
    yield from cift("ayri-modul", "MOD.2.22.24", ana(
        "değişken a = m::V::A;\neşleş a { m::V::A => {} _ => {} }", "kullan m; kullan n;\n"),
        "m::V::A =>", "n::V::A =>", "T001", dosya={"m.kem": tip, "n.kem": tip})
