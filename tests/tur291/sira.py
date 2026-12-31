"""Kavramların ilk kullanımını derleyicinin --ast dökümünde ara."""

# Her satır bir derstir. Giriş kalıbı ilk dersle birlikte öğrenilir.
KONULAR = [
    "PROGRAM ISLEV BLOK TIP_BASIT:tam32 IFADE_DEYIMI CAGRI TANIMLAYICI METIN VER TAM yazdir_metin",
    "yazdir_tam",
    "DEGISKEN",
    "IKILI:+",
    "ATAMA",
    "IKILI:*",
    "IKILI:/",
    "IKILI:%",
    "TIP_BASIT:metin",
    "metin_uzunluk",
    "EGER MANTIKSAL",
    "IKILI:<",
    "TIP_BASIT:mantıksal",
    "değilse",
    "IKILI:ve",
    "IKEN",
    "PARAMETRE yardımcı",
    "çoklu",
    "çıkarım",
    "DIZI_OLUSTUR INDEKS",
    "TIP_DIZI dizi_boyut",
    "ICIN",
    "ESLES ESLES_KOLU DESEN_LITERAL DESEN_JOKER",
    "TIP_SECIMLIK DESEN_TANIMLAYICI DESEN_YAPICI:değer",
    "TIP_SONUC DESEN_YAPICI:tamam DESEN_YAPICI:hata",
]


def kavramlar(dokum):
    # Çocuk sırası, aynı düğüm türünün farklı kullanımlarını ayırır.
    kokler = []
    yigin = [kokler]
    for satir in dokum.decode().splitlines():
        derinlik, tur, ad, _, _ = satir.split("\t")
        del yigin[int(derinlik)+1:]
        alt = []
        yigin[-1].append((tur, ad, alt))
        yigin.append(alt)
    kok, = kokler
    islevler = {ad for tur, ad, _ in kok[2] if tur == "ISLEV"}

    def tara(dugum):
        tur, ad, alt = dugum
        yield tur + ":" + ad if tur in ("IKILI", "TIP_BASIT", "DESEN_YAPICI") else tur
        if tur == "CAGRI":
            isim = alt[0][1]
            if isim not in islevler and isim not in {"değer", "tamam", "hata"}:
                yield isim
        if tur == "ISLEV" and ad != "main":
            yield "yardımcı"
            if sum(t == "PARAMETRE" for t, _, _ in alt) > 1:
                yield "çoklu"
        if tur == "EGER" and len(alt) > 2:
            yield "değilse"
        if tur == "DEGISKEN" and not alt[0][0].startswith("TIP_"):
            yield "çıkarım"
        for cocuk in alt:
            yield from tara(cocuk)

    return set(tara(kok))


def denetle(n, kullanilan, baslangic=False):
    i = int(n)
    gelecek = kullanilan - set(" ".join(KONULAR[:i]).split())
    eksik = set(KONULAR[i-1].split()) - kullanilan
    if gelecek or (eksik and not baslangic):
        raise ValueError(("sıra", n, "erken", sorted(gelecek), "eksik", sorted(eksik)))
