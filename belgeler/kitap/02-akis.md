# Denetim akışı ve işlevler

Bir sensörden gelen ölçümlerin yalnız eşiği aşanlarını toplayalım.
`için` dizinin öğelerini sırayla verir. `eğer` koşulu doğruysa
gövdeyi çalıştırır. `iken` her turdan önce koşulu yeniden sınar.

<!-- kos cikis=0 -->
```kemgu
işlev toplam(olcum: Dizi<tam32>, esik: tam32) -> tam32 {
    değişken tutar: tam32 = 0;
    için n: olcum {
        eğer n > esik { tutar = tutar + n; }
    }
    ver tutar;
}

işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [2, 5, 8];
    değişken alt: tam32 = 2;
    iken alt <= 5 {
        yazdir_tam(toplam(d, alt));
        alt = alt + 3;
    }
    ver 0;
}
```
```cikti
13
8
```

## Kapanış

`|n: tam32|` parametreyi belirler. Kapanış dışarıdaki `ek` değerini
yakaladığı için çağrıda yalnız ölçümü verirsin.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken ek: tam32 = 3;
    değişken duzelt = |n: tam32| n + ek;
    yazdir_tam(duzelt(8));
    ver 0;
}
```
```cikti
11
```

## Bütün durumları ele al

`eşleş` değere uyan dalı seçer. Kapalı bir `çeşit` için tüm seçenekler
kapsanmalı. Burada `Durdu` eksik olduğu için M001 alırsın. Eksik dalı
ekleyebilir veya kalan durumlar aynı anlama geliyorsa `_` kullanabilirsin.

<!-- ret M001 -->
```kemgu
çeşit Durum { Hazir, Durdu }
işlev kod(d: Durum) -> tam32 {
    eşleş d {
        Durum::Hazir => { ver 1; }
    }
}
işlev main() -> tam32 { ver 0; }
```

## Öncelik ve atama

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken kalan = 20;
    kalan = kalan - 2 * 3 - 4;
    yazdir_tam(kalan);
    ver 0;
}
```
```cikti
10
```

Çarpma önce yapılır. İki çıkarma soldan sağa gruplanır. Atama yeni
değeri yazılabilir bir yere koyar. Artırma için `kalan = kalan + 1;`
yaz. `+=` bir atama biçimi değildir.

## Alıştırma 1

Bir dizideki çift sayıların adedini döndüren bir işlev yaz.

<details>
<summary>Çözümü göster</summary>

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

</details>

## Alıştırma 2

İki katını alan bir kapanışı 3 sayısına art arda üç kez uygula.

<details>
<summary>Çözümü göster</summary>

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

</details>

[Sonraki bölüm · Veri](03-veri.md)
