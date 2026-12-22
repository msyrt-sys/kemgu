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

[Sonraki bölüm · Veri](03-veri.md)
