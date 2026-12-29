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
""", [
    cagir("ust_dizinde_mi", "ust_dizinde_mi(yol175)", "mantik175"),
    cagir("uzanti", "uzanti(yol175)", "yazdir_metin"),
])

KAPASITE = {"birlestir_liste", "kuyruk_cikar", "yigin_cek", "obek_cek"}


def denetle(ad, d, isler, n):
    if ad in ("json_yaz", "ja_metin") and any(s["metin"] != 1 for s in d):
        return False
    if ad == "ja_sayi" and any(s["sayi"] or not s["metin"] for s in d):
        return False
    if ad in ("kucukharf", "buyukharf"):
        return all(s["degistir"] == 0 and s["metin"] == 1 for s in d)
    if ad in KAPASITE and any(s["buyu"] or not s["ekle"] for s in d):
        return False
    return 0 < isler[0] and isler[1] <= 7 * isler[0]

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
