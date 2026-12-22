# Genel işlevler ve modüller

`T` bir tip parametresidir. `ayni` aldığı değeri aynen döndürür.
`yaz` ise bir ölçü ister. `T: Olculu` kısıtı (bound), `boy`
metodunun varlığını bildirir. `özellik` imzayı tanımlar, `uygula`
bu imzanın `Kutu` için nasıl çalışacağını gösterir.

<!-- kos cikis=0 -->
```kemgu
işlev ayni<T>(x: T) -> T { ver x; }
özellik Olculu { işlev boy(kendin) -> tam32; }
yapı Kutu { uzunluk: tam32; }
uygula Olculu için Kutu {
    işlev boy(kendin) -> tam32 { ver kendin.uzunluk; }
}
işlev yaz<T: Olculu>(x: T) { yazdir_tam(x.boy()); }
işlev main() -> tam32 {
    değişken k: Kutu = Kutu { uzunluk: ayni(14) };
    yaz(k);
    ver 0;
}
```
```cikti
14
```

## Bir modüle üç yoldan ulaşmak

[Karşılaştırma modülünde](../../stdlib/temel/karsilastir.kem)
`genel` ile başlayan bildirimler dışarı açılır. Dosya yolundaki
ayraçları `::` ile değiştir, `.kem` uzantısını bırak.
Bir ad yeterliyse onu süslü ayraçlarla seç.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::{en_kucuk_uc};
işlev main() -> tam32 {
    yazdir_tam(en_kucuk_uc(8, 3, 5));
    ver 0;
}
```
```cikti
3
```

Tüm genel adlar için yıldız (glob) kullan. İki modül aynı adı
sunuyorsa takma ad ile hangi modülü çağırdığını göster.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::*;
işlev main() -> tam32 {
    yazdir_tam(en_buyuk_uc(8, 3, 5));
    ver 0;
}
```
```cikti
8
```

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir olarak sira;
işlev main() -> tam32 {
    yazdir_tam(sira::karsilastir(8, 8));
    ver 0;
}
```
```cikti
0
```

## Alıştırma 1

Aynı genel işlevle bir metin ve bir tamsayı çiftinden ikinci öğeyi seç.

<details>
<summary>Çözümü göster</summary>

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

</details>

## Alıştırma 2

Yalnız iki işlevi içe aktar. Üç sayının en büyüğü ile en küçüğünün farkını bul.

<details>
<summary>Çözümü göster</summary>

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

</details>

[Sonraki bölüm · Eşzamanlılık](07-gorev.md)
