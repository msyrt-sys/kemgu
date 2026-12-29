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

def denetle(ad, d, isler, n):
    if ad in ("kucukharf", "buyukharf"):
        return all(s["degistir"] == 0 and s["metin"] == 1 for s in d)
    if ad == "birlestir_liste" and any(s["buyu"] or not s["ekle"] for s in d):
        return False
    return 0 < isler[0] and isler[1] <= 7 * isler[0]
