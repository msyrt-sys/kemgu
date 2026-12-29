# Metin ve Türkçe harfler

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::metin::{karakter_sayisi, buyukharf, kucukharf};
işlev main() -> tam32 {
    değişken ad = "Iğdır";
    yazdir_tam(metin_uzunluk(ad));
    yazdir_tam(karakter_sayisi(ad));
    yazdir_metin(buyukharf(ad));
    yazdir_metin(kucukharf("İZMİR"));
    ver 0;
}
```
```cikti
7
5
IĞDIR
izmir
```

`ğ` ve `ı` ikişer UTF-8 baytı tutar. İlk satır baytları, ikinci satır kod noktalarını sayar.
Birleşen işaretler içeren bir yazıda tek görünür harf birden fazla kod noktası içerebilir.
Türkçe dönüşümde `i` büyüyünce `İ`, `I` küçülünce `ı` olur.

## İki karakteri karşılaştır

`'a' != 'b'` doğrudur. `<` ise sayı ister. İki `karakter` değerini
bu işleçle sıralayamazsın.

<!-- ret T003 -->
```kemgu
işlev main() -> tam32 {
    eğer 'a' < 'b' { ver 1; }
    ver 0;
}
```

## Bir alanı kes

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::metin::{indeks};
işlev main() -> tam32 {
    değişken s = "çay=12";
    eşleş indeks(s, "=") {
        değer(i) => { yazdir_tam(i); yazdir_metin(metin_kes(s, 0, i)); }
        hiç => { yazdir_metin("ayraç yok"); }
    }
    ver 0;
}
```
```cikti
4
çay
```

`indeks` ve `metin_kes` aynı birimi kullanır. İlk baytın indisi sıfırdır.
İlk harfi almak için bu metinden iki bayt kesmelisin. Bir bayt kesersen
yarım bir UTF-8 dizisi elde edersin. Bir karakter sabiti için `'a'` gibi
tek bayt seç. Çok baytlı harfi çift tırnakla metin olarak taşı.

Metinlerde `==`, `!=` ve `metin_esit` içeriği karşılaştırır.
Örneğin `metin_birlestir("ç", "ay") == "çay"` doğrudur.
Ayrıntılar [DT-TIP-013](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-013) kuralında.

## Ortadan kes

`metin_kes(s, başlangıç, uzunluk)` üçüncü yerde bayt sayısı
ister. Bitişin hemen önünde durmak için başlangıcı bitişten çıkar.
Örneğin 1 ve 2 numaralı baytları almak için uzunluk 3 − 1 olur.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin(metin_kes("abcd", 1, 2));
    yazdir_metin(metin_kes("açık", 1, 3 - 1));
    ver 0;
}
```
```cikti
bc
ç
```

## Baytı işaretsiz oku

`metin_bayt` işaretli `tam8` verir. Geçerli bir indis kullan.
UTF-8’de `ç` harfinin ilk baytı 195’tir. Bu değer 127’yi aştığı
için `tam32` tipine genişletince 195 − 256 yani −61 görürsün.
`& 255` işlemi yalnız en alttaki sekiz biti tutar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken s = "ç";
    değişken i = 0;
    iken i < metin_uzunluk(s) {
        değişken b = metin_bayt(s, i) olarak tam32;
        yazdir_tam(b);
        yazdir_tam(b & 255);
        i = i + 1;
    }
    ver 0;
}
```
```cikti
-61
195
-89
167
```

## Tek baytlı işaretleri tanı

ASCII, harf ve işaretlere 0 ile 127 arasında numara verir.
Nokta 46, rakamlar 48–57, büyük İngilizce harfler 65–90 arasındadır.
Örneğin `7` rakamının sayı değerini bulmak için baytından 48 çıkar.
Önce aralığı denetle.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken b = metin_bayt("7", 0) olarak tam32;
    eğer b >= 48 ve b <= 57 { yazdir_tam(b - 48); }
    ver 0;
}
```
```cikti
7
```

## Metnin içinde tırnak

Çift tırnaklı metinde ters bölü, tarayıcıya bir sonraki baytı atlatır.
Değerde iki bayt da kalır. Tırnakları ters bölü eklemeden yazmak
için ham metnin başına ve sonuna aynı sayıda `#` koy.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk("\n"));
    yazdir_metin(r#"Bir "örnek" yaz."#);
    ver 0;
}
```
```cikti
2
Bir "örnek" yaz.
```

İlk satırdaki iki bayt ters bölü ve `n` harfidir. Gerçek satır sonu
için `kod_metin(10)` kullan. Ham metin kuralları
[DT-SOZ-003](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-soz-003) altında.

## Metinleri karşılaştır

Bir başvuruyu açıp metinle karşılaştırdığında iki metnin içeriği
karşılaştırılır. Ayrı yerlerde tutulan aynı yazı eşit çıkar.

<!-- örnek metin -->
<!-- kos cikis=0 -->
```kemgu
işlev aynı(r: &metin, s: metin) -> mantıksal { ver *r == s; }
işlev main() -> tam32 {
    değişken ad = metin_birlestir("de", "niz");
    eğer aynı(&ad, "deniz") { yazdir_metin(ad); }
    ver 0;
}
```
```cikti
deniz
```

## Alıştırma 1

`çığ` sözcüğünün hem bayt hem kod noktası sayısını yaz.

[Çözümü aç](cozumler.md#ders-09-1)

## Alıştırma 2

`İNCİR` sözcüğünü küçük harflere çevir.

[Çözümü aç](cozumler.md#ders-09-2)

## Alıştırma 3

`şeker` sözcüğünün ilk harfini bayt kesitiyle al.

[Çözümü aç](cozumler.md#ders-09-3)

[Sonraki bölüm · Hata işleme](10-hata.md)
