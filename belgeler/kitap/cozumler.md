# Alıştırma çözümleri

Önce bölümdeki soruyu dene. Buradaki her çözüm ayrı derlenir ve çıktısı karşılaştırılır.

<a id="ders-01-1"></a>

## [01 · İlk program](01-baslangic.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken kalan: tam32 = 12 * 3;
    kalan = kalan - 5;
    yazdir_tam(kalan);
    ver 0;
}
```
```cikti
31
```

<a id="ders-01-2"></a>

## [01 · İlk program](01-baslangic.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: dtam8 = 200;
    değişken b: dtam8 = 200;
    yazdir_tam((a olarak tam32) + (b olarak tam32));
    ver 0;
}
```
```cikti
400
```

<a id="ders-01-3"></a>

## [01 · İlk program](01-baslangic.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(0x10 * 4);
    ver 0;
}
```
```cikti
64
```

<a id="ders-02-1"></a>

## [02 · Denetim akışı ve işlevler](02-akis.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev say(xs: Dizi<tam32>) -> tam32 {
    değişken adet: tam32 = 0;
    için x: xs {
        eğer x % 2 == 0 { adet = adet + 1; }
    }
    ver adet;
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [3, 6, 8, 11];
    yazdir_tam(say(d));
    ver 0;
}
```
```cikti
2
```

<a id="ders-02-2"></a>

## [02 · Denetim akışı ve işlevler](02-akis.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken kat: tam32 = 2;
    değişken carp = |n: tam32| n * kat;
    değişken x: tam32 = 3;
    değişken i: tam32 = 0;
    iken i < 3 {
        x = carp(x);
        i = i + 1;
    }
    yazdir_tam(x);
    ver 0;
}
```
```cikti
24
```

<a id="ders-02-3"></a>

## [02 · Denetim akışı ve işlevler](02-akis.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 1;
    değişken carpim = 1;
    iken n <= 4 {
        carpim = carpim * n;
        n = n + 1;
    }
    yazdir_tam(carpim);
    ver 0;
}
```
```cikti
24
```

<a id="ders-03-1"></a>

## [03 · Veriyi modelleme](03-veri.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken ad: metin = "ağ";
    yazdir_tam(metin_uzunluk(ad));
    yazdir_metin(metin_birlestir(ad, "!"));
    ver 0;
}
```
```cikti
3
ağ!
```

<a id="ders-03-2"></a>

## [03 · Veriyi modelleme](03-veri.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev bol(a: tam32, b: tam32) -> sonuç<tam32, metin> {
    eğer b == 0 { ver hata("bölen sıfır"); }
    ver tamam(a / b);
}
işlev main() -> tam32 {
    eşleş bol(12, 0) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
bölen sıfır
```

<a id="ders-03-3"></a>

## [03 · Veriyi modelleme](03-veri.md) · 3

<!-- kos cikis=0 -->
```kemgu
yapı Kutu { en: tam32; boy: tam32; }
işlev main() -> tam32 {
    değişken d = Kutu { en: 6, boy: 7 };
    yazdir_tam(d.en * d.boy);
    ver 0;
}
```
```cikti
42
```

<a id="ders-04-1"></a>

## [04 · Bellek ve yaşam süresi](04-bellek.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev son(d: &Dizi<tam32>) -> seçimlik<tam32> {
    değişken n: tam32 = dizi_boyut(d);
    eğer n == 0 { ver hiç; }
    ver değer(dizi_al(d, n - 1));
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = dizi_olustur(0);
    eşleş son(&d) {
        değer(x) => { yazdir_tam(x); }
        hiç => { yazdir_metin("boş"); }
    }
    ver 0;
}
```
```cikti
boş
```

<a id="ders-04-2"></a>

## [04 · Bellek ve yaşam süresi](04-bellek.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev sifirla(xs: &değişken Dizi<tam32>) {
    eğer dizi_boyut(xs) > 0 { dizi_yaz(xs, 0, 0); }
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [4, 5];
    sifirla(&değişken d);
    yazdir_tam(dizi_al(d, 0));
    ver 0;
}
```
```cikti
0
```

<a id="ders-04-3"></a>

## [04 · Bellek ve yaşam süresi](04-bellek.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev adet(d: &Dizi<tam32>) -> tam32 { ver dizi_boyut(d); }
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [5, 7, 9];
    yazdir_tam(adet(&d));
    ver 0;
}
```
```cikti
3
```

<a id="ders-05-1"></a>

## [05 · Tek kullanımlık değerler](05-tekkez.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    değişken no: tam32 = kullan(b);
    yazdir_tam(no);
    yazdir_tam(no);
    ver 0;
}
```
```cikti
17
17
```

<a id="ders-05-2"></a>

## [05 · Tek kullanımlık değerler](05-tekkez.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev bitir(iptal: mantıksal) {
    değişken b = tekkez_olustur(17);
    eğer iptal {
        imha(b);
        yazdir_metin("iptal");
    } değilse {
        yazdir_tam(kullan(b));
    }
}
işlev main() -> tam32 {
    bitir(doğru);
    bitir(yanlış);
    ver 0;
}
```
```cikti
iptal
17
```

<a id="ders-05-3"></a>

## [05 · Tek kullanımlık değerler](05-tekkez.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // İlk bilet yalnız iptal yoluna gidebilir.
    değişken a = tekkez_olustur(10);
    // İkinci bilet tek bir okuma için ayrılmıştır.
    değişken b = tekkez_olustur(11);
    imha(a);
    yazdir_tam(kullan(b));
    ver 0;
}
```
```cikti
11
```

<a id="ders-06-1"></a>

## [06 · Genel işlevler ve modüller](06-moduller.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev ikinci<T>(ilk: T, son: T) -> T { ver son; }
işlev main() -> tam32 {
    yazdir_metin(ikinci("batı", "doğu"));
    yazdir_tam(ikinci(4, 9));
    ver 0;
}
```
```cikti
doğu
9
```

<a id="ders-06-2"></a>

## [06 · Genel işlevler ve modüller](06-moduller.md) · 2

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::{en_buyuk_uc, en_kucuk_uc};
işlev main() -> tam32 {
    değişken alt: tam32 = en_kucuk_uc(9, 2, 6);
    değişken ust: tam32 = en_buyuk_uc(9, 2, 6);
    yazdir_tam(ust - alt);
    ver 0;
}
```
```cikti
7
```

<a id="ders-06-3"></a>

## [06 · Genel işlevler ve modüller](06-moduller.md) · 3

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::bit olarak bitler;
işlev main() -> tam32 {
    yazdir_tam(bitler::bit_say(13));
    ver 0;
}
```
```cikti
3
```

<a id="ders-07-1"></a>

## [07 · Görev ve kanal](07-gorev.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = 7;
    eşleş görev_başlat(|| n * n) {
        tamam(g) => { yazdir_tam(görev_birleştir(g)); ver 0; }
        hata(m) => { yazdir_metin(m); ver 1; }
    }
}
```
```cikti
49
```

<a id="ders-07-2"></a>

## [07 · Görev ve kanal](07-gorev.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(2);
    kanal_gönder(k, 12);
    kanal_gönder(k, 5);
    değişken ilk: tam32 = kanal_al(k);
    değişken son: tam32 = kanal_al(k);
    yazdir_tam(ilk - son);
    ver 0;
}
```
```cikti
7
```

<a id="ders-07-3"></a>

## [07 · Görev ve kanal](07-gorev.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev oku(u: alan<tam32>) -> tam32 { ver 2 * kanal_al(u); }
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    kanal_gönder(k, 9);
    yazdir_tam(oku(alan(k)));
    ver 0;
}
```
```cikti
18
```

<a id="ders-08-1"></a>

## [08 · Sabit süre ve yetki](08-yetki.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: sabitsüre<dtam8> = sabitsüre_olustur(3 olarak dtam8);
    değişken b: sabitsüre<dtam8> = sabitsüre_olustur(5 olarak dtam8);
    eğer ifşa(a == b) { yazdir_metin("aynı"); }
    değilse { yazdir_metin("farklı"); }
    ver 0;
}
```
```cikti
farklı
```

<a id="ders-08-2"></a>

## [08 · Sabit süre ve yetki](08-yetki.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Ayırmadan vazgeçildiğinde bellek iznini geri vermek için.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    geri_al(y);
    yazdir_metin("izin kapandı");
    ver 0;
}
```
```cikti
izin kapandı
```

<a id="ders-08-3"></a>

## [08 · Sabit süre ve yetki](08-yetki.md) · 3

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev kare(n: tam32) -> tam32 { ver n * n; }
işlev main() -> tam32 {
    yazdir_tam(kare(7));
    ver 0;
}
```
```cikti
49
```

<a id="ders-09-1"></a>

## [09 · Metin ve Türkçe harfler](09-metin.md) · 1

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::metin::{karakter_sayisi};
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk("çığ"));
    yazdir_tam(karakter_sayisi("çığ"));
    ver 0;
}
```
```cikti
6
3
```

<a id="ders-09-2"></a>

## [09 · Metin ve Türkçe harfler](09-metin.md) · 2

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::metin::{kucukharf};
işlev main() -> tam32 {
    yazdir_metin(kucukharf("İNCİR"));
    ver 0;
}
```
```cikti
incir
```

<a id="ders-09-3"></a>

## [09 · Metin ve Türkçe harfler](09-metin.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin(metin_kes("şeker", 0, 2));
    ver 0;
}
```
```cikti
ş
```

<a id="ders-10-1"></a>

## [10 · Hata işleme](10-hata.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev ad(s: metin) -> sonuç<metin, metin> {
    eğer metin_uzunluk(s) == 0 { ver hata("boş ad"); }
    ver tamam(s);
}
işlev main() -> tam32 {
    eşleş ad("") {
        tamam(s) => { yazdir_metin(s); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
boş ad
```

<a id="ders-10-2"></a>

## [10 · Hata işleme](10-hata.md) · 2

Üçüncü dersteki `eşleş` ile `değer` dalında gelen sayıyı,
`hiç` dalında 17’yi döndürebilirsin. `ya_da_varsayilan` bunu
tek çağrıda yapar.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::opsiyonel::{ya_da_varsayilan};
işlev main() -> tam32 {
    değişken n: seçimlik<tam32> = hiç;
    yazdir_tam(ya_da_varsayilan(n, 17));
    ver 0;
}
```
```cikti
17
```

<a id="ders-10-3"></a>

## [10 · Hata işleme](10-hata.md) · 3

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::json::{json_ayristir, json_uzunluk};
işlev main() -> tam32 {
    eşleş json_ayristir("[2,3]") {
        hata(h) => { yazdir_metin(h); }
        tamam(d) => { yazdir_tam(json_uzunluk(d)); }
    }
    ver 0;
}
```
```cikti
2
```

<a id="ders-11-1"></a>

## [11 · Generic işlevler ve özellikler](11-generic.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev ilk<T>(a: T, b: T) -> T { ver a; }
işlev main() -> tam32 {
    yazdir_tam(ilk(4, 9));
    yazdir_metin(ilk("elma", "armut"));
    ver 0;
}
```
```cikti
4
elma
```

<a id="ders-11-2"></a>

## [11 · Generic işlevler ve özellikler](11-generic.md) · 2

<!-- kos cikis=0 -->
```kemgu
özellik Kayitli {}
yapı Kart { no: tam32; }
uygula Kayitli için Kart {}
işlev tasi<T: Kayitli>(x: T) -> T { ver x; }
işlev main() -> tam32 {
    değişken a = Kart { no: 12 };
    yazdir_tam(tasi(a).no);
    ver 0;
}
```
```cikti
12
```

<a id="ders-11-3"></a>

## [11 · Generic işlevler ve özellikler](11-generic.md) · 3

<!-- kos cikis=0 -->
```kemgu
özellik Boy { işlev boy(kendin) -> tam32; }
yapı Serit { cm: tam32; }
uygula Boy için Serit {
    işlev boy(kendin) -> tam32 { ver kendin.cm; }
}
işlev oku<T: Boy>(x: T) -> tam32 { ver x.boy(); }
işlev main() -> tam32 {
    değişken s = Serit { cm: 32 };
    yazdir_tam(oku(s));
    ver 0;
}
```
```cikti
32
```

<a id="ders-12-1"></a>

## [12 · Standart kütüphane turu](12-stdlib.md) · 1

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::arama::{alt_sinir, ust_sinir};
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 2, 2, 4];
    yazdir_tam(ust_sinir(d, 2) - alt_sinir(d, 2));
    ver 0;
}
```
```cikti
3
```

<a id="ders-12-2"></a>

## [12 · Standart kütüphane turu](12-stdlib.md) · 2

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::zaman::{ay_gun_sayisi};
işlev main() -> tam32 {
    yazdir_tam(ay_gun_sayisi(2024, 2));
    ver 0;
}
```
```cikti
29
```

<a id="ders-12-3"></a>

## [12 · Standart kütüphane turu](12-stdlib.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 2> = vektor_doldur(21);
    yazdir_tam(vektor_eleman(v, 0));
    ver 0;
}
```
```cikti
21
```

<a id="ders-13-1"></a>

## [13 · Derleme, tanılar ve dil sunucusu](13-araclar.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(0o10 + 0b10);
    ver 0;
}
```
```cikti
10
```

<a id="ders-13-2"></a>

## [13 · Derleme, tanılar ve dil sunucusu](13-araclar.md) · 2

<!-- kos cikis=0 -->
```kemgu
sabit KENAR: tam32 = 9;
işlev main() -> tam32 {
    yazdir_tam(KENAR * KENAR);
    ver 0;
}
```
```cikti
81
```

<a id="ders-13-3"></a>

## [13 · Derleme, tanılar ve dil sunucusu](13-araclar.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk("İz"));
    ver 0;
}
```
```cikti
3
```

<a id="ders-14-1"></a>

## [14 · İki dosyalı bir proje](14-proje.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken x = 1;
    eğer doğru {
        değişken x = 2;
        yazdir_tam(x);
    }
    yazdir_tam(x);
    ver 0;
}
```
```cikti
2
1
```

<a id="ders-14-2"></a>

## [14 · İki dosyalı bir proje](14-proje.md) · 2

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan kat::{ucle};
işlev main() -> tam32 {
    yazdir_tam(ucle(8));
    ver 0;
}
// dosya: kat.kem
genel işlev ucle(n: tam32) -> tam32 { ver n * 3; }
```
```cikti
24
```

<a id="ders-14-3"></a>

## [14 · İki dosyalı bir proje](14-proje.md) · 3

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan satis;
işlev main() -> tam32 {
    yazdir_tam(satis::son(40));
    ver 0;
}
// dosya: satis.kem
işlev indir(n: tam32) -> tam32 { ver n - 5; }
genel işlev son(n: tam32) -> tam32 { ver indir(n); }
```
```cikti
35
```

<a id="ders-15-1"></a>

## [15 · Sık yapılan hatalar](15-hatalar.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<metin> = [];
    yazdir_tam(dizi_boyut(d));
    ver 0;
}
```
```cikti
0
```

<a id="ders-15-2"></a>

## [15 · Sık yapılan hatalar](15-hatalar.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: dtam16 = 256;
    yazdir_tam(n olarak tam32);
    ver 0;
}
```
```cikti
256
```

<a id="ders-15-3"></a>

## [15 · Sık yapılan hatalar](15-hatalar.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev olc() -> tam32 {
    değişken n = 6;
    ver n;
}
işlev main() -> tam32 {
    yazdir_tam(olc());
    ver 0;
}
```
```cikti
6
```

<a id="ders-16-1"></a>

## [16 · Okunacak programlar](16-programlar.md) · 1

100’e tam bölünen yılların artık yıl olması için 400’e de tam bölünmesi
gerekir. Bu iki yıldan yalnızca 2000 bu koşulu sağlar.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::takvim::tarih::{uzunluk};
işlev main() -> tam32 {
    yazdir_tam(uzunluk(1900, 2));
    yazdir_tam(uzunluk(2000, 2));
    ver 0;
}
```
```cikti
28
29
```

<a id="ders-16-2"></a>

## [16 · Okunacak programlar](16-programlar.md) · 2

`hesap` böleni kontrol eder. Çağıran da hatayı eşleşmeyle açar.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::betik::aritmetik::{hesap};
işlev main() -> tam32 {
    eşleş hesap("/", 8, 0) {
        tamam(n) => { yazdir_metin(tam_metin(n)); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
sıfır bölen
```

<a id="ders-16-3"></a>

## [16 · Okunacak programlar](16-programlar.md) · 3

`bicim` iki yıldız arasını işlerken & işaretini `&amp;` olarak yazar.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::markdown::satirici::{bicim};
işlev main() -> tam32 {
    yazdir_metin(bicim("**a & b**"));
    ver 0;
}
```
```cikti
<strong>a &amp; b</strong>
```

<a id="ders-17-1"></a>

## [17 · Hızlı program yazmak](17-hizli-program.md) · 1

Yalnız daha küçük bir puan gördüğümüzde dizini değiştiririz.
İkinci 2, ilk 2'nin yerini almaz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken puan: Dizi<tam32> = [7, 2, 2];
    değişken seçilen = 0;
    değişken i = 1;
    iken i < dizi_boyut(puan) {
        eğer puan[i] < puan[seçilen] { seçilen = i; }
        i = i + 1;
    }
    yazdir_tam(seçilen);
    ver 0;
}
```
```cikti
1
```

<a id="ders-17-2"></a>

## [17 · Hızlı program yazmak](17-hizli-program.md) · 2

Baştaki sıfırları da sayarız. İkinci girdi on rakamlı olduğu için
kısa yolun dışında kalır. Burada girdilerin tamamı ASCII rakamıdır.

<!-- kos cikis=0 -->
```kemgu
işlev oku(s: metin) -> tam32 {
    değişken n = metin_uzunluk(s);
    eğer n == 0 veya n > 9 { ver -1; }
    değişken i = 0;
    değişken x = 0;
    iken i < n {
        değişken b = metin_bayt(s, i) olarak tam32;
        eğer b < 48 veya b > 57 { ver -1; }
        x = 10 * x + (b - 48);
        i = i + 1;
    }
    ver x;
}

işlev main() -> tam32 {
    yazdir_tam(oku("000000042"));
    yazdir_tam(oku("0000000042"));
    ver 0;
}
```
```cikti
42
-1
```

<a id="ders-17-3"></a>

## [17 · Hızlı program yazmak](17-hizli-program.md) · 3

Beş değeri küçükten büyüğe sıralayınca üçüncü değer ortancadır.
En büyük değerin artması üçüncü değeri değiştirmez. Kodda her
adayın iki yanında kaç değer kaldığını sayıyoruz.

<!-- kos cikis=0 -->
```kemgu
işlev ortanca(son: tam32) -> tam32 {
    değişken süre: Dizi<tam32> = [4242, 4280, 4191, son, 4230];
    için aday: süre {
        değişken küçük = 0;
        değişken büyük = 0;
        için t: süre {
            eğer t < aday { küçük = küçük + 1; }
            eğer t > aday { büyük = büyük + 1; }
        }
        eğer küçük <= 2 ve büyük <= 2 { ver aday; }
    }
    ver -1;
}

işlev main() -> tam32 {
    yazdir_tam(ortanca(4310));
    yazdir_tam(ortanca(9000));
    ver 0;
}
```
```cikti
4242
4242
```

<a id="ders-18-1"></a>

## [18 · Bir rota bul](18-rota.md) · 1

İlk satır üç, ikinci satır iki kare. Başlangıç ve hedefin
bulunması tek başına yetmez. Her satır aynı genişlikte olmalı.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
işlev main() -> tam32 {
    değişken g: Dizi<metin> = ["S..", ".H"];
    değişken h = Harita {
        en: metin_uzunluk(g[0]), boy: dizi_boyut(g),
        simge: doldur(0, 0), uç: [-1, -1]
    };
    yazdir_metin(yükle(h, g));
    ver 0;
}
```
```cikti
genişlik
```

<a id="ders-18-2"></a>

## [18 · Bir rota bul](18-rota.md) · 2

Harita geçerli. Duvardan geçemediğimiz için hedefe varamıyoruz.
Yol bulunamadığında öncül zincirini izlememeliyiz.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
kullan examples::orta::rota::arama::*;
işlev main() -> tam32 {
    değişken g = satırlar("S#H");
    değişken h = Harita {
        en: 3, boy: 1, simge: doldur(0, 0), uç: [-1, -1]
    };
    eğer yükle(h, g) != "" { ver 1; }
    değişken n = dizi_boyut(h.simge);
    yazdir_tam(ara(h, doldur(n, -1), doldur(n, 0)));
    ver 0;
}
```
```cikti
-1
```

<a id="ders-18-3"></a>

## [18 · Bir rota bul](18-rota.md) · 3

Üst yol 3 + 1, alt yol 1 + 1 + 1 + 1 tutar. Üst yolun çizilmesi
bedeli veya yol sayısını değiştirmez. Yalnız çizilen adım sayısı
ikiye iner.

<!-- kos cikis=0 -->
```kemgu
kullan examples::orta::ortak::*;
kullan examples::orta::rota::harita::*;
kullan examples::orta::rota::arama::*;
işlev main() -> tam32 {
    değişken g: Dizi<metin> = ["S3H", "..."];
    değişken h = Harita {
        en: 3, boy: 2, simge: doldur(0, 0), uç: [-1, -1]
    };
    eğer yükle(h, g) != "" { ver 1; }
    değişken n = dizi_boyut(h.simge);
    değişken adet = doldur(n, 0);
    değişken bedel = ara(h, doldur(n, -1), adet);
    yazdir_tam(bedel);
    yazdir_tam(adet[h.uç[1]]);
    ver 0;
}
```
```cikti
4
2
```

<a id="ders-19-1"></a>

## [19 · İki görevle bir toplam bul](19-is-bolumu.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev aralık(a: tam32, b: tam32) -> tam32 {
    değişken i = a;
    değişken s = 0;
    iken i < b {
        s = s + i;
        i = i + 1;
    }
    ver s;
}

işlev toplam() -> tam32 {
    eşleş görev_başlat(|| aralık(1, 6)) {
        hata(m) => { ver aralık(1, 9); }
        tamam(sol) => {
            eşleş görev_başlat(|| aralık(6, 9)) {
                hata(m) => { ver görev_birleştir(sol) + aralık(6, 9); }
                tamam(sağ) => {
                    değişken a = görev_birleştir(sol);
                    değişken b = görev_birleştir(sağ);
                    ver a + b;
                }
            }
        }
    }
}
işlev main() -> tam32 {
    yazdir_tam(toplam());
    yazdir_tam(aralık(1, 9));
    ver 0;
}
```
```cikti
36
36
```

<a id="ders-19-2"></a>

## [19 · İki görevle bir toplam bul](19-is-bolumu.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev aralık(a: tam32, b: tam32) -> tam32 {
    değişken i = a;
    değişken s = 0;
    iken i < b {
        s = s + i;
        i = i + 1;
    }
    ver s;
}

işlev main() -> tam32 {
    yazdir_tam(aralık(1, 1));
    yazdir_tam(aralık(1, 1) + aralık(1, 9));
    ver 0;
}
```
```cikti
0
36
```

<a id="ders-19-3"></a>

## [19 · İki görevle bir toplam bul](19-is-bolumu.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev yolla(k: kanal<tam32>) -> tam32 {
    kanal_gönder(k, 10);
    kanal_gönder(k, 26);
    ver 0;
}
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    eşleş görev_başlat(|| yolla(k)) {
        tamam(g) => {
            değişken a = kanal_al(k);
            değişken b = kanal_al(k);
            yazdir_tam(a + b);
            ver görev_birleştir(g);
        }
        hata(m) => { ver 1; }
    }
}
```
```cikti
36
```

<a id="ders-20-1"></a>

## [20 · C'den geçiş](20-c.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev boy(d: Dizi<dtam8>) -> sonuç<tam32, metin> {
    eğer dizi_boyut(d) < 2 { ver hata("kısa başlık"); }
    değişken üst = d[0] olarak tam32;
    değişken alt = d[1] olarak tam32;
    ver tamam((üst << 8) | alt);
}
işlev göster(d: Dizi<dtam8>) {
    eşleş boy(d) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
}
işlev main() -> tam32 {
    değişken tam: Dizi<dtam8> = [0, 0];
    değişken kısa: Dizi<dtam8> = [1];
    göster(tam);
    göster(kısa);
    ver 0;
}
```
```cikti
0
kısa başlık
```

<a id="ders-20-2"></a>

## [20 · C'den geçiş](20-c.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev boy(d: Dizi<dtam8>) -> sonuç<tam32, metin> {
    eğer dizi_boyut(d) < 2 { ver hata("kısa başlık"); }
    değişken üst = d[0] olarak tam32;
    değişken alt = d[1] olarak tam32;
    ver tamam((alt << 8) | üst);
}
işlev göster(d: Dizi<dtam8>) {
    eşleş boy(d) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
}
işlev main() -> tam32 {
    değişken tam: Dizi<dtam8> = [1, 2];
    değişken kısa: Dizi<dtam8> = [1];
    göster(tam);
    göster(kısa);
    ver 0;
}
```
```cikti
513
kısa başlık
```

<a id="ders-20-3"></a>

## [20 · C'den geçiş](20-c.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev boy(d: Dizi<dtam8>) -> sonuç<tam32, metin> {
    eğer dizi_boyut(d) < 2 { ver hata("kısa başlık"); }
    değişken üst = d[0] olarak tam32;
    değişken alt = d[1] olarak tam32;
    ver tamam((üst << 8) | alt);
}
işlev dene(d: Dizi<dtam8>) {
    eşleş boy(d) {
        hata(m) => { yazdir_metin(m); }
        tamam(n) => { yazdir_tam(dizi_boyut(d) - 2 - n); }
    }
}
işlev main() -> tam32 {
    değişken a: Dizi<dtam8> = [0, 1, 7];
    değişken b: Dizi<dtam8> = [0, 1];
    dene(a);
    dene(b);
    ver 0;
}
```
```cikti
0
-1
```

<a id="ders-21-1"></a>

## [21 · Rust'tan geçiş](21-rust.md) · 1

<!-- kos cikis=0 -->
```kemgu
işlev oku(x: seçimlik<tam32>) -> sonuç<seçimlik<tam32>, metin> {
    eşleş x {
        hiç => { ver tamam(hiç); }
        değer(t) => {
            eğer t < -273 { ver hata("geçersiz"); }
            ver tamam(değer(t));
        }
    }
}
işlev bildir(x: seçimlik<tam32>) {
    eşleş oku(x) {
        hata(m) => { yazdir_metin(m); }
        tamam(kayıt) => {
            eşleş kayıt {
                hiç => { yazdir_metin("eksik"); }
                değer(t) => { yazdir_tam(t); }
            }
        }
    }
}
işlev main() -> tam32 {
    bildir(değer(-273));
    ver 0;
}
```
```cikti
-273
```

<a id="ders-21-2"></a>

## [21 · Rust'tan geçiş](21-rust.md) · 2

<!-- kos cikis=0 -->
```kemgu
işlev oku(x: seçimlik<tam32>) -> sonuç<seçimlik<tam32>, metin> {
    eşleş x {
        hiç => { ver tamam(hiç); }
        değer(t) => {
            eğer t < -273 { ver hata("geçersiz"); }
            ver tamam(değer(t));
        }
    }
}
işlev bildir(x: seçimlik<tam32>) {
    eşleş oku(x) {
        hata(m) => { yazdir_metin(m); }
        tamam(kayıt) => {
            eşleş kayıt {
                hiç => { yazdir_metin("eksik"); }
                değer(t) => { yazdir_tam(t); }
            }
        }
    }
}
işlev main() -> tam32 {
    değişken yok: seçimlik<tam32> = hiç;
    bildir(yok);
    ver 0;
}
```
```cikti
eksik
```

<a id="ders-21-3"></a>

## [21 · Rust'tan geçiş](21-rust.md) · 3

<!-- kos cikis=0 -->
```kemgu
işlev zorunlu(x: seçimlik<tam32>) -> sonuç<tam32, metin> {
    eşleş x {
        hiç => { ver hata("eksik"); }
        değer(t) => {
            eğer t < -273 { ver hata("geçersiz"); }
            ver tamam(t);
        }
    }
}
işlev yaz(x: seçimlik<tam32>) {
    eşleş zorunlu(x) {
        hata(m) => { yazdir_metin(m); }
        tamam(t) => { yazdir_tam(t); }
    }
}
işlev main() -> tam32 {
    yaz(hiç);
    yaz(değer(-274));
    yaz(değer(0));
    ver 0;
}
```
```cikti
eksik
geçersiz
0
```

<a id="ders-22-1"></a>

## [22 · Çekirdekte KEMGU](22-cekirdek.md) · 1

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev durum(s: tam32) -> tam32 {
    eğer (s & 2) != 0 { ver -1; }
    ver s & 1;
}
işlev main() -> tam32 {
    için s: [4, 5, 6, 7] { yazdir_tam(durum(s)); }
    ver 0;
}
```
```cikti
0
1
-1
-1
```

<a id="ders-22-2"></a>

## [22 · Çekirdekte KEMGU](22-cekirdek.md) · 2

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev durum(s: tam32) -> tam32 {
    eğer (s & 2) != 0 { ver -1; }
    ver s & 1;
}
işlev main() -> tam32 {
    değişken n = 0;
    iken n < 8 {
        eğer durum(n) < 0 { yazdir_tam(n); }
        n = n + 1;
    }
    ver 0;
}
```
```cikti
2
3
6
7
```

<a id="ders-22-3"></a>

## [22 · Çekirdekte KEMGU](22-cekirdek.md) · 3

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev yeni(s: tam32) -> tam32 {
    eğer (s & 2) != 0 { ver -1; }
    ver (s >> 2) & 1;
}
işlev main() -> tam32 {
    yazdir_tam(yeni(1));
    yazdir_tam(yeni(4));
    yazdir_tam(yeni(6));
    ver 0;
}
```
```cikti
0
1
-1
```
