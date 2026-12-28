"""Metin soruları ve bağımsız deneyler. Beklentiler sorular134.tsv'de."""
from ornek129 import ana


def metinler():
    yield "M1", ana("""// Tahsis yetkisiyle ayrılan tek hücrenin bölge ömrünü sına.
değişken y: yetki<Bellek> = yetki_olustur(3, 3);
değişken p: *tam32 = bölge_al(y, 1);
güvensiz { p[0] = 25; }
geri_al(y);
güvensiz { yazdir_tam(p[0]); }""")
    yield "M2", ana("""değişken b: Dizi<tam8> = [0, 65, 0, 66];
yazdir_tam(metin_uzunluk(metin_baytlardan(b, 0, 4)));
yazdir_tam(metin_uzunluk(metin_baytlardan(b, 1, 3)));""")
    yield "M3", ana("""değişken a: tam32 = -2147483648;
değişken b: tam32 = 2147483647;
yazdir_tam64((a olarak karakter) olarak tam64);
yazdir_tam64((b olarak karakter) olarak tam64);
değişken c: tam64 = 4294967297;
yazdir_tam64((c olarak karakter) olarak tam64);""")
    yield "M4", ana("""değişken f = dosya_ac("yok", "okuma");
dosya_kapat(f);
dosya_kapat(dosya_gecersiz());
yazdir_tam(7);""")


def ekler():
    iz = """işlev izle(n: tam32) -> tam32 { yaz_tam(n); ver n; }
"""
    k = "yapı K { n: tam32; }\n"
    d = "değişken d: Dizi<tam32> = [1, 2];\n"
    a = "değişken a = K { n: 1 };\n"
    yield "B01", ana("yazdir_tam(izle(1) * izle(2) + izle(3));", iz)
    yield "B02", ana("yazdir_tam(f(izle(3), izle(1), izle(2)));",
                     iz + "işlev f(a: tam32, b: tam32, c: tam32) -> tam32 { ver a-b-c; }\n")
    yield "B03", ana("değişken p = P { b: izle(2), a: izle(1) }; yazdir_tam(p.a);",
                     iz + "yapı P { a: tam32; b: tam32; }\n")
    yield "B04", ana("değişken d = [izle(3), izle(2)]; yazdir_tam(d[0]);", iz)
    yield "B05", ana(d + "d[izle(1)] = izle(3); yazdir_tam(d[1]);", iz)
    yield "B06", ana("yazdir_tam(al().artır(izle(2)));", iz + k + """işlev al() -> K { ver K { n: izle(1) }; }
uygula K { işlev artır(kendin, x: tam32) -> tam32 { ver kendin.n + x; } }
""")
    yield "B07", ana("""eğer yanlış ve (izle(1) == 1) { ver 1; }
eğer doğru veya (izle(2) == 2) { yazdir_tam(3); }""", iz)
    yield "B08", ana("""eğer doğru ve (izle(4) == 4) { yaz_tam(5); }
eğer yanlış veya (izle(6) == 6) { yazdir_tam(7); }""", iz)
    yield "B09", ana("için x: üret() { yaz_tam(x); } yazdir_satir();",
                     "işlev üret() -> Dizi<tam32> { yaz_tam(9); ver [1, 2]; }\n")
    yield "B10", ana(d + "için x: d { yaz_tam(x); d[1] = 8; } yazdir_satir();")
    yield "B11", ana(d + "için x: d { yaz_tam(x); d = [7, 8, 9]; } yazdir_satir();")
    yield "B12", ana("eşleş izle(2) { 1 => { ver 1; } 2 => { yazdir_tam(3); } _ => { ver 2; } }", iz)
    yield "B13", ana("eşleş 2 { 2 => { yazdir_tam(4); } 2 => { yazdir_tam(5); } _ => {} }")
    yield "B14", ana(a + "değişken b = a; a.n = 8; yazdir_tam(b.n);", k)
    yield "B15", ana(d + "değişken b = d; b[0] = 7; dizi_ekle(b, 3); yazdir_tam(d[0]); yazdir_tam(dizi_boyut(d));")
    yield "B16", ana(d + "değişken p = P { d: d }; değişken q = p; q.d[1] = 8; yazdir_tam(p.d[1]);",
                     "yapı P { d: Dizi<tam32>; }\n")
    yield "B17", ana('değişken s = "a"; değişken t = s; s = metin_birlestir(s, "b"); yazdir_metin(t); yazdir_metin(s);')
    yield "B18", ana('değişken b = metin_baytlari("abc"); değişken s = metin_baytlardan(b,0,3); b[0] = 90; yazdir_metin(s);')
    yield "B19", ana(d + "değişken f = || d[0]; d[0] = 4; d = [9]; yazdir_tam(f());")
    yield "B20", ana(a + "değişken f = || a.n; a.n = 9; yazdir_tam(f());", k)
    for no, tip, yap, desen, diger, ust in [
            (21, "C", "C::A", "C::A(x)", "C::B", "çeşit C { A(K), B }\n"),
            (22, "seçimlik<K>", "değer", "değer(x)", "hiç", ""),
            (23, "sonuç<K,tam32>", "tamam", "tamam(x)", "hata(e)", ""),
            (24, "sonuç<tam32,K>", "hata", "hata(x)", "tamam(e)", "")]:
        yield f"B{no}", ana(a + f"""değişken s: {tip} = {yap}(a);
değişken t = s; a.n = 8;
eşleş t {{ {desen} => {{ yazdir_tam(x.n); x.n = 6; }} {diger} => {{ ver 1; }} }}
eşleş s {{ {desen} => {{ yazdir_tam(x.n); }} {diger} => {{ ver 2; }} }}""", k + ust)
    for no, tip, yap, desen, diger, ust in [
            (25, "C", "C::A", "C::A(x)", "C::B", "çeşit C { A(Dizi<tam32>), B }\n"),
            (26, "seçimlik<Dizi<tam32>>", "değer", "değer(x)", "hiç", ""),
            (27, "sonuç<Dizi<tam32>,tam32>", "tamam", "tamam(x)", "hata(e)", "")]:
        yield f"B{no}", ana(d + f"""değişken s: {tip} = {yap}(d);
eşleş s {{ {desen} => {{ x[0] = 6; }} {diger} => {{ ver 1; }} }}
yazdir_tam(d[0]);""", ust)
    yield "B28", ana(d + "değişken r = &d[0]; d[0] = 4; dizi_ekle(d,3); yazdir_tam(*r);")
    yield "B29", ana("değişken x = 5; değişken r = &x; { değişken y = 6; r = &y; } yazdir_tam(*r);")
    yield "B30", ana("değişken f = döndür(8); yazdir_tam(f());",
                     "işlev döndür(x: tam32) -> işlev() -> tam32 { ver || x; }\n")
    yield "B31", ana("değişken x = 3; { değişken x = x + 1; yaz_tam(x); } yazdir_tam(x);")
    yield "B32", ana("değişken x = 3; değişken x = 4; yazdir_tam(x);")
    yield "B33", ana("değişken x = 5; eşleş değer(3) { değer(x) => { yaz_tam(x); } hiç => {} } yazdir_tam(x);")
    yield "B34", ana("eğer yanlış { yazdir_tam(X); } yazdir_tam(4);", "sabit X: tam32 = 1 / 0;\n")
    yield "B35", ana("değişken b = A; b[0] = 9; yazdir_tam(A[0]);", "sabit A: Dizi<tam32> = [3];\n")
    yield "B36", ana("güvensiz { yaz_tam(b); yazdir_tam(a); }",
                     "küresel değişken b: tam32 = 7;\nküresel değişken a: tam32 = 4;\n")
    yield "B37", ana("güvensiz { yazdir_tam(b); }",
                     "küresel değişken a: tam32 = 4;\nküresel değişken b: tam32 = a;\n")
    yield "B38", ana("değişken x: tam16 = 32767; yazdir_tam((x + 1) olarak tam32);")
    yield "B39", ana("değişken x: dtam8 = 255; yazdir_tam((x + 1) olarak tam32);")
    yield "B40", ana("değişken z = 0; yazdir_tam(9 % z);")
    yield "B41", ana("değişken x: tam32 = 511; yazdir_tam((x olarak tam8) olarak tam32);")
    yield "B42", ana("yazdir_tam((-3.75) olarak tam32); yazdir_tam((0.0 / 0.0) olarak tam32);")
    yield "B43", ana("değişken n = 32; yazdir_tam(1 << n);")
    yield "B44", ana("değişken n = -7.5; eğer n % 2.0 == -1.5 { yazdir_tam(1); }")
    yield "B45", ana("değişken k: kanal<tam32> = kanal_oluştur(1); kanal_gönder(k, 9); yazdir_tam(kanal_al(k));")
    yield "B46", ana("değişken p = bellek_al(1);")
    yield "B47", ana('bellek_kopyala("a", "b", 0);')
    yield "B48", ana('yazdir_metin("önce"); değişken z = 0; yazdir_tam(1 / z);')
    for no, ek in [(49, ""), (50, 'dosya_yaz(f, "");')]:
        yield f"B{no}", ana(f"""değişken f = dosya_ac("iz", "yazma");
eğer dosya_yaz(f, "abc") != 3 {{ dosya_kapat(f); ver 1; }}
{ek}
değişken z = 0; yazdir_tam(1 / z);
dosya_kapat(f);""")
    yield "B51", ana("yazdir_tam(0x1_0 + 0b11);")
    yield "B52", ana("değişken x = 2; yazdir_tam(x);", "sabit x: tam32 = 5;\n")
    yield "B53", ana("değişken x = 1; için x: [3, 4] { yaz_tam(x); } yazdir_tam(x);")
    yield "B54", ana("değişken x: tam64 = -9223372036854775808; değişken y: tam64 = -1; yazdir_tam64(x/y); yazdir_tam64(x%y);")
    yield "B55", ana("değişken x: tam16 = -32768; değişken y: tam16 = -1; yazdir_tam((x/y) olarak tam32); yazdir_tam((x%y) olarak tam32);")
    yield "B56", ana(d + "yaz(&d);", "işlev yaz(r: &Dizi<tam32>) { r[0] = 7; }\n")
    yield "B57", ana(a + "oku(&a); yazdir_tam(a.n);", k + """uygula K { işlev değiştir(kendin) { kendin.n = 8; yazdir_tam(kendin.n); } }
işlev oku(r: &K) { r.değiştir(); }
""")
    yield "B58", ana("""değişken d: Dizi<tam32> = [1, 5];
değişken v: vektör<tam32, 2> = vektor_yukle(d, 0);
değişken w: vektör<tam32, 2> = vektor_doldur(2);
değişken toplam = v + w;
yazdir_tam(vektor_eleman(toplam, 0)); yazdir_tam(vektor_eleman(toplam, 1));""")
    yield "B59", ana("""değişken f = dosya_ac("iz", "yazma"); değişken g = f;
dosya_kapat(f); dosya_kapat(g);""")
    yield "B60", ana("güvensiz { yazdir_tam(b); }",
                     "işlev ilk() -> tam32 { ver 8; }\nküresel değişken b: tam32 = ilk();\n")
    yield "B61", ana("yaz_tam(42);")
    yield "B62", ana("""değişken x = 1; değişken s = 2;
eşleş s { x => { yaz_tam(x); } _ => { ver 1; } } yazdir_tam(x);""")
    yield "B63", ana(d + "yazdir_tam(d[2]);")
    yield "B64", ana("""değişken x: tam32 = 2;
eşleş x { 1 => { yazdir_tam(1); } _ => { yazdir_tam(2); } }
yazdir_tam(9);""")
