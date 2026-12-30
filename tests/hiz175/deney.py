"""Her aralıkta yalnız çağrıyı ölç, sonucu ve girdiyi aralık dışında yaz."""
DENEY = {}


def ekle(modul, hazirlik, isler, son=""):
    kod = hazirlik + "\n"
    for i, (_, islem, bildir) in enumerate(isler, 1):
        kod += f"sinir175({i});\n{islem}\nsinir175(0);\n{bildir}\n"
    DENEY[modul] = kod + son, [isim for isim, _, _ in isler]


def cagir(ad, ifade, yaz="liste175"):
    return ad, f"değişken r_{ad} = {ifade};", f"{yaz}(r_{ad});"


ekle("metin", """
    değişken s = tekrarla("ÇĞİŞÖÜıiçğşöüAa", n);
    değişken rakam = tekrarla("3", n);
    değişken bos = tekrarla(" ", n);
    değişken p: Dizi<metin> = [s, rakam, bos];
    eğer değil olc {
        s = metin_kes(s, seed % 5, n);
        rakam = metin_birlestir(rakam, s);
        bos = metin_birlestir(bos, s);
        p = [s, "", rakam];
    }
""", [
    cagir("karakter_sayisi", "karakter_sayisi(s)", "bildir175"),
    cagir("yansit", "yansit(s)", "yazdir_metin"),
    cagir("birlestir_liste", 'birlestir_liste(p, ",")', "yazdir_metin"),
    cagir("sadece_rakam_mi", "sadece_rakam_mi(rakam)", "mantik175"),
    cagir("sadece_harf_mi", "sadece_harf_mi(s)", "mantik175"),
    cagir("kirp_sol", "kirp_sol(bos)", "yazdir_metin"),
    cagir("kirp_sag", "kirp_sag(bos)", "yazdir_metin"),
    cagir("sozluk_karsilastir", "sozluk_karsilastir(s, s)", "bildir175"),
    cagir("kod_noktalari", "kod_noktalari(s)"),
    cagir("kucukharf", "kucukharf(s)", "yazdir_metin"),
    cagir("buyukharf", "buyukharf(s)", "yazdir_metin"),
])

ekle("dosya", """
    değişken b175: Dizi<tam8> = dizi_olustur(n);
    i = 0;
    iken i < n {
        eğer değil olc ve i % 7 == 0 { dizi_ekle(b175, 46); }
        değilse { dizi_ekle(b175, 97); }
        i = i + 1;
    }
    değişken yol175 = metin_baytlardan(b175, 0, n);
    eşleş yaz_metin("ornek", yol175) { tamam(v) => { } hata(h) => { yazdir_metin(h); } }
""", [
    cagir("ust_dizinde_mi", "ust_dizinde_mi(yol175)", "mantik175"),
    cagir("uzanti", "uzanti(yol175)", "yazdir_metin"),
    ("ekle_satir", 'değişken e = ekle_satir("ornek", yol175);',
     "eşleş e { tamam(v) => { bildir175(v); } hata(h) => { yazdir_metin(h); } }"),
    ("oku_metin", 'değişken m = oku_metin("ornek");',
     "eşleş m { tamam(v) => { yazdir_metin(v); } hata(h) => { yazdir_metin(h); } }"),
    ("oku_satirlar", 'değişken r = oku_satirlar("ornek");',
     "eşleş r { tamam(v) => { için z: v { yazdir_metin(z); } } hata(h) => { yazdir_metin(h); } }"),
    ("boyut", 'değişken boy = boyut("ornek");',
     "eşleş boy { tamam(v) => { yazdir_metin(tam_metin(v)); } hata(h) => { yazdir_metin(h); } }"),
], """
    değişken yollar: Dizi<metin> = ["", "eksik", "nul", "bos", "satir"];
    için yol: yollar {
        eşleş oku_metin(yol) { tamam(v) => { bildir175(metin_uzunluk(v)); yazdir_metin(v); } hata(h) => { yazdir_metin(h); } }
        eşleş boyut(yol) { tamam(v) => { yazdir_metin(tam_metin(v)); } hata(h) => { yazdir_metin(h); } }
        eşleş oku_satirlar(yol) {
            tamam(v) => { bildir175(dizi_boyut(v)); için z: v { yazdir_metin(z); } }
            hata(h) => { yazdir_metin(h); }
        }
    }
""")

ekle("json", """
    değişken b175: Dizi<tam8> = [];
    değişken t175: Dizi<tam8> = [];
    dizi_ekle(b175, 34);
    dizi_ekle(t175, 91);
    i = 0;
    iken i < n {
        için c: metin_baytlari("ş€🌊") { dizi_ekle(b175, c); }
        eğer i > 0 { dizi_ekle(t175, 44); }
        için c: metin_baytlari(tam_metin(x[i] olarak tam64)) { dizi_ekle(t175, c); }
        i = i + 1;
    }
    dizi_ekle(b175, 34);
    dizi_ekle(t175, 93);
    değişken s = metin_baytlardan(b175, 0, dizi_boyut(b175));
    değişken t = metin_baytlardan(t175, 0, dizi_boyut(t175));
    değişken anahtar: Dizi<metin> = [tirnak(), ters_bolu(), kod_metin(10), kod_metin(7), "fazla"];
    değişken v: Dizi<JsonDeger> = [JsonDeger::Metin(s), JsonDeger::Sayi(seed olarak tam64),
        JsonDeger::Mantik(n > 1), JsonDeger::Ondalik(2.5)];
    değişken agac = JsonDeger::Nesne(anahtar, v);
    i = 0;
    iken i < n / 10 {
        değişken alt: Dizi<JsonDeger> = [agac, JsonDeger::Bos];
        agac = JsonDeger::Dizi(alt);
        i = i + 1;
    }
""", [
    cagir("json_yaz", "yaz(agac)", "yazdir_metin"),
    ("ja_metin", "değişken sonuc1 = json_ayristir(s);",
     "eşleş sonuc1 { tamam(a) => { yazdir_metin(yaz(a)); } hata(h) => { yazdir_metin(h); } }"),
    ("ja_sayi", "değişken sonuc2 = json_ayristir(t);",
     "eşleş sonuc2 { tamam(a) => { yazdir_metin(yaz(a)); } hata(h) => { yazdir_metin(h); } }"),
], """
    // NUL dışındaki bütün tek baytlı denetim işaretleri.
    i = 1;
    iken i < 32 {
        yazdir_metin(yaz(JsonDeger::Metin(kod_metin(i))));
        i = i + 1;
    }
    değişken buyuk = metin_kesirli("1e308");
    değişken sonsuz = buyuk * buyuk;
    değişken bozuk: Dizi<JsonDeger> = [agac, JsonDeger::Ondalik(sonsuz)];
    yazdir_metin(yaz(JsonDeger::Dizi(bozuk)));
    yazdir_metin(yaz(JsonDeger::Ondalik(sonsuz - sonsuz)));
    değişken durumlar: Dizi<metin> = ["-0", "-00", "0.0", "1e999", "-9223372036854775808",
        "9223372036854775807", "-9223372036854775809", "9223372036854775808", "[", "{}",
        metin_kes(s, 0, n + 1), metin_birlestir(tirnak(), metin_kes("🌊", 0, seed % 4))];
    için g: durumlar {
        eşleş json_ayristir(g) {
            tamam(a) => { yazdir_metin(yaz(a)); }
            hata(h) => { yazdir_metin(h); }
        }
    }
""")

for modul, ad in [("kuyruk", "kuyruk_cikar"), ("yigin", "yigin_cek"), ("obek", "obek_cek")]:
    ekle(modul, "obek_kur(x);" if modul == "obek" else "", [cagir(ad, ad + "(x)")])

ekle("dizi", """
    // Gruplu veride aynı üyelik sonucu pek çok kez istenir.
    değişken gruplu: Dizi<tam32> = [];
    değişken karsit: Dizi<tam32> = [];
    değişken gec: Dizi<tam32> = [];
    i = 0;
    iken i < n {
        eğer olc {
            dizi_ekle(gruplu, i * 16 / n);
            dizi_ekle(karsit, i * 16 / n + 8);
            eğer i == n - 1 { dizi_ekle(gec, 0); }
            değilse { dizi_ekle(gec, i); }
        } değilse {
            dizi_ekle(gruplu, x[i]);
            dizi_ekle(karsit, y[i]);
            dizi_ekle(gec, x[i]);
        }
        i = i + 1;
    }
""", [
    cagir("grup_benzersiz", "benzersiz(gruplu)"),
    cagir("grup_kesisim", "kesisim(gruplu, karsit)"),
    cagir("grup_fark", "fark(gruplu, karsit)"),
    cagir("grup_birlesim", "birlesim(gruplu, karsit)"),
    cagir("gec_tekrar", "tekrar_eden_mi(gec)", "mantik175"),
    cagir("kopyala", "kopyala(x)"),
    cagir("birlestir_iki", "birlestir_iki(x, y)"),
    cagir("dilimle", "dilimle(x, n / 5, n + 1)"),
    cagir("tekrarla", "tekrarla(x, 3)"),
    cagir("aralik", "aralik(0 - n, n)"),
    cagir("aralik_adim", "aralik_adim(0 - n, n, 3)"),
    cagir("son_n", "son_n(x, n / 3)"),
], """
    // Ayrı oluşturulmuş eşit metinler de aynı üyelik kuralından geçer.
    değişken a: Dizi<metin> = ["z", metin_birlestir("", "z"), "a", "z", "a"];
    değişken b: Dizi<metin> = ["z", "z", "z", "b"];
    için s: benzersiz(a) { yazdir_metin(s); }
    için s: kesisim(a,b) { yazdir_metin(s); }
    için s: fark(a,b) { yazdir_metin(s); }
    için s: birlesim(a,b) { yazdir_metin(s); }
    mantik175(tekrar_eden_mi(a));
    liste175(tekrarla(x, -1));
    liste175(son_n(x, -2));
    liste175(son_n(x, n + 1));
    liste175(aralik(4, -2));
    liste175(aralik_adim(3, 8, 0));
    liste175(aralik_adim(-2147483647 - 1, 2147483647, 2147483647));
    liste175(dilimle(x, -4, 2147483647));
    liste175(dilimle(x, 2147483647, -2147483647 - 1));
""")
ekle("sirali", "hizli_sirala(y);", [
    cagir("hizli_sirala", "hizli_sirala(x)"),
    cagir("sirali_ekle", "sirali_ekle(x, 5)"),
    cagir("birlestir_sirali", "birlestir_sirali(x, y)"),
], """
    // Eşit sıfırların işareti sıralamadan sonra da aynı sırada kalmalı.
    değişken eksi = metin_kesirli("-0.0");
    değişken sifirlar: Dizi<kesirli64> = [eksi, 1.0, 0.0, -1.0, eksi, 0.0, eksi];
    için z: hizli_sirala(sifirlar) { yazdir_metin(kesirli_metin(z)); }
    değişken genis: Dizi<tam64> = [8589934592, 3, -8589934591, 4, 3];
    için z: hizli_sirala(genis) { yazdir_metin(tam_metin(z)); }
""")
ekle("rastgele", "", [
    cagir("rastgele_dizi", "rastgele_dizi(n, seed)"),
    cagir("rastgele_boyut", "rastgele_boyut(x)", "bildir175"),
], "liste175(rastgele_dizi(-1, seed));")
ekle("matris", """
    değişken sut = 1;
    eğer olc { sut = 16; }
    değişken sat = n / sut;
    değişken sag = y;
    değişken en = sat;
    eğer olc {
        en = 16;
        değişken b: Dizi<tam32> = [];
        i = 0;
        iken i < sut * en { dizi_ekle(b, i % 17 - 8); i = i + 1; }
        sag = b;
    }
    değişken kenar = n % 9;
    eğer olc {
        kenar = 8;
        eğer n > 128 { kenar = 16; }
        eğer n > 512 { kenar = 25; }
    }
""", [
    cagir("mat_olustur", "mat_olustur(sat, sut, seed)"),
    cagir("mat_birim", "mat_birim(kenar)"),
    cagir("mat_topla", "mat_topla(x, y)"),
    cagir("mat_skaler_carp", "mat_skaler_carp(x, -2)"),
    cagir("mat_transpoze", "mat_transpoze(x, sat, sut)"),
    cagir("mat_carp", "mat_carp(x, sag, sat, sut, en)"),
    ("mat_konum", "değişken yer = 0; eğer n > 0 { yer = mat_al(x, sut, sat - 1, sut - 1); }", "bildir175(yer);"),
], """
    // Python: sum([h*h]*3 + [-h*h]*3) == 0, 3*h*h > 2**63.
    değişken h: tam32 = 2147483647;
    değişken u: Dizi<tam32> = [h,h,h,h,h,h];
    değişken v: Dizi<tam32> = [h,-h,h, h,-h,h, h,-h,h, -h,h,-h, -h,h,-h, -h,h,-h];
    liste175(mat_carp(u, v, 1, 6, 3));
    değişken bos175: Dizi<tam32> = [];
    liste175(mat_carp(bos175, bos175, 2, 0, 3));
""")
ekle("tablo", "", [
    ("tablo_olustur", "değişken t = tablo_olustur(n);", """
        liste175(t);
        i = 0;
        iken i < n {
            bildir175(tablo_koy(t, (i - 1) * n - 1, x[i]));
            i = i + 1;
        }
    """),
    cagir("tablo_boyut", "tablo_boyut(t)", "bildir175"),
    cagir("tablo_bos_mu", "tablo_bos_mu(t)", "mantik175"),
    ("tablo_bul", "değişken b = tablo_bul(t, -1 - 2 * n);",
     "eşleş b { hiç => { bildir175(-1); } değer(v) => { bildir175(v); } }"),
    cagir("tablo_koy", "tablo_koy(t, -1 - 2 * n, 13)", "bildir175"),
    cagir("tablo_sil", "tablo_sil(t, (n - 2) * n - 1)", "mantik175"),
], """
    liste175(t);
    bildir175(tablo_koy(t, -1, 23));
    bildir175(tablo_koy(t, -1 - 2 * n, seed));
    liste175(t);
    için a: x {
        mantik175(tablo_sil(t, a));
        bildir175(tablo_koy(t, a, seed));
        mantik175(tablo_var_mi(t, a));
    }
    liste175(t);
""")

BOYLAR = {"istatistik": "ist_boyut", "geometri": "geo_boyut",
          "temel/karsilastir": "dizi_uzunluk", "temel/sayisal": "dizi_say",
          "kesir": "kesir_gecerli_mi"}
for modul, ad in BOYLAR.items():
    ekle(modul, "", [cagir(ad, ad + "(x)", "mantik175" if modul == "kesir" else "bildir175")])

# Genel sürümün == sözleşmesini daraltmadan deney dizinindeki tam32 önerisini ölç.
ekle("kume", "", [
    cagir("benzersiz", "benzersiz(x)"),
    cagir("kesisim", "kesisim(x, y)"),
    cagir("birlesim", "birlesim(x, y)"),
    cagir("fark", "fark(x, y)"),
    cagir("tekrar_eden_mi", "tekrar_eden_mi(x)", "mantik175"),
], """
    değişken uc: Dizi<tam32> = [2147483647, -2147483647 - 1, 0, 2147483647];
    liste175(benzersiz(uc));
    liste175(kesisim(uc, x));
    liste175(birlesim(x, uc));
    liste175(fark(uc, x));
    mantik175(tekrar_eden_mi(uc));
""")


KAPASITE = set("""birlestir_liste kuyruk_cikar yigin_cek obek_cek
    kopyala birlestir_iki dilimle tekrarla aralik aralik_adim son_n
    sirali_ekle birlestir_sirali rastgele_dizi mat_olustur mat_birim mat_topla
    mat_skaler_carp mat_transpoze mat_carp tablo_olustur""".split())


def olcum_boylari(n):
    return [n, 4*n, 10*n]


def denetle(ad, d, isler, n):
    # Tavanlar bağlar. Derleyici erişimi döngüye açınca çağrı sayacı sıfıra iner; işin yapıldığını çıktı özeti kanıtlar.
    # Bir blokluk sınır farkı ve kapasitenin ikiye katlanması için pay bırak.
    if d[2]["tepe"] > 20 * (65536 + d[0]["tepe"]):
        return False
    if ad in KAPASITE and d[2]["bolge"] > 16 * (64 + d[0]["bolge"]):
        return False
    sinir = {"grup_benzersiz": 3, "grup_birlesim": 6, "gec_tekrar": 1}
    if ad in sinir and d[0]["oku"] > sinir[ad] * n:
        return False
    if ad in ("ekle_satir", "boyut", "oku_metin", "oku_satirlar"):
        adet = 2 if ad.startswith("oku_") else 1
        if any(s["dosya"] != adet for s in d):
            return False
    if ad in BOYLAR.values() or ad == "rastgele_boyut":
        return 0 < isler[0] <= 5 and len(set(isler)) == 1 and not d[0]["oku"]
    if ad == "mat_carp" and d[0]["oku"] > 24*n:
        return False
    if ad == "tablo_bos_mu" and any(s["oku"] > 2 for s in d):
        return False
    if ad == "mat_konum" and any(s["bol"] != 1 for s in d):
        return False
    if ad in ("tablo_bul", "tablo_koy", "tablo_sil"):
        # Üç anahtar da kova aralığının dışında. İkinin kuvvetinde
        # tablo_kova maske kullanır, diğer boylarda tek kalan alır.
        if [s["bol"] for s in d] != [int(k.bit_count() != 1) for k in olcum_boylari(n)]:
            return False
    if ad == "hizli_sirala":
        # Geçici dizi çağıranın bölgesinde kalmamalı.
        if any(s["bolge"] for s in d):
            return False
        if not (d[0]["oku"] <= 16*n and d[0]["ekle"] <= n and d[0]["yaz"] <= 7*n):
            return False
    if ad in ("json_yaz", "ja_metin") and any(s["metin"] != 1 for s in d):
        return False
    if ad == "ja_sayi" and any(s["sayi"] for s in d):
        return False
    if ad in ("kucukharf", "buyukharf"):
        return all(s["degistir"] == 0 and s["metin"] == 1 for s in d)
    if ad in KAPASITE and any(s["buyu"] for s in d):
        return False
    return min(isler) > 0 and isler[1] <= 7 * isler[0]
