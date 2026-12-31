# Standart kütüphane turu

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::sirali::{hizli_sirala};
kullan stdlib::arama::{alt_sinir, ust_sinir};
işlev main() -> tam32 {
    değişken olcum: Dizi<tam32> = [9, 4, 1, 4];
    değişken s: Dizi<tam32> = hizli_sirala(olcum);
    yazdir_tam(alt_sinir(s, 4));
    yazdir_tam(ust_sinir(s, 4));
    ver 0;
}
```
```cikti
1
3
```

Sıralama girdiyi yerinde değiştirir. Sıralı dizide 4 değerleri 1 ve 2
indislerindedir. Üst sınır ilk büyük öğenin konumudur. İki sınırın farkı
tekrar sayısını verir. İkili arama sıralı girdi ister.

`Dizi<tam32>` yazımı dinamik dizinin başlığını oluşturur. Yalnız
`değişken d = [9, 4];` yazarsan yığın dizisi elde edersin. Başlık
bekleyen bir işleve bu değişkeni doğrudan veremezsin. Çağrıda
doğrudan `[9, 4]` yazarsan parametre dizinin tipini belirler.

## Birden çok şeritte aynı değer

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken renk: vektör<tam32, 4> = vektor_doldur(255);
    yazdir_tam(vektor_eleman(renk, 3));
    ver 0;
}
```
```cikti
255
```

Bu dört şeridin sonuncusu 3 numaralıdır. Şeritlerin tipi aynıdır.
Şerit sayısı 2, 4, 8, 16, 32 veya 64 olabilir.
[İmza ve maliyet dizininde](../stdlib/README.md) her modülün önkoşuluna
ve onu kullanan testlere bakabilirsin. [Çağrı rehberi](../stdlib/Cagrilar.md)
örnekleri ve panik koşullarını yan yana gösterir.

Şerit sayısını onaltılık, ikilik veya alt çizgili sayı olarak da
yazabilirsin. Burada üç gösterim de dört şerit bildirir.

<!-- örnek şerit -->
<!-- kos cikis=0 -->
```kemgu
işlev aktar(v: vektör<tam32, 0x4>) -> vektör<tam32, 0b100> { ver v; }
işlev main() -> tam32 {
    değişken v: vektör<tam32, 0_4> = vektor_doldur(7);
    yazdir_tam(vektor_topla(aktar(v)));
    ver 0;
}
```
```cikti
28
```

### İki yarının yerini değiştir

`vektor_ust` son iki şeridi, `vektor_alt` ilk ikisini seçer.
`vektor_birlestir` ilk argümanını başa koyar. Aşağıdaki örnekte 300
değeri bu yüzden 3 numaralı şeritten 1 numaralı şeride geçer.
Her şeridi ayrı ayrı sekiz bite daraltınca 300'ün alt sekiz biti 44 eder.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: vektör<tam32, 4> = vektor_doldur(0);
    a = vektor_eleman_yerlestir(a, 3, 300);
    değişken b = vektor_birlestir(vektor_ust(a), vektor_alt(a));
    değişken k = b olarak vektör<dtam8, 4>;
    yazdir_tam(vektor_eleman(k, 1) olarak tam32);
    ver 0;
}
```
```cikti
44
```

Sıra baştan belliyse aynı sonucu `vektor_karistir(a, 2, 3, 0, 1)`
ile elde edebilirsin. Dizinler çalışırken belirleniyorsa 16 baytlık
[vektör tablosunu](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-008) kullan.

## Bir ayın günlerini say

Standart kütüphanedeki `stdlib::zaman` modülü `ay_gun_sayisi` sunar.
Aşağıdaki örnek takvimin `uzunluk` işlevi de aynı sırayı kullanır.
Önce yılı, sonra 1 ile 12 arasında ayı ver. Şubat artık yıllarda 29 gün sürer. Dörde bölünen yıllar
artıktır. Yüze bölünenlerde ise dört yüze de bölünme şartı aranır.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::takvim::tarih::{uzunluk};
işlev main() -> tam32 {
    yazdir_tam(uzunluk(2023, 2));
    ver 0;
}
```
```cikti
28
```

## Alıştırma 1

`[1,2,2,2,4]` içinde 2 kaç kez geçiyor? İki sınırı kullan.

[Çözümü aç](cozumler.md#ders-12-1)

## Alıştırma 2

2024 yılının şubat ayı kaç gün sürer?

[Çözümü aç](cozumler.md#ders-12-2)

## Alıştırma 3

İki şeridi de 21 ile doldur. İlkini oku.

[Çözümü aç](cozumler.md#ders-12-3)

[Sonraki bölüm · Araçlar](13-araclar.md)
