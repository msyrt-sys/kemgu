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
