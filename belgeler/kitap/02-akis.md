# Denetim akışı ve işlevler

[İlk bölümdeki](01-baslangic.md) dosyayı aç. Her örneği tek başına
kaydet ve aynı dört komutla çalıştır. Hata örneğinde ilk komutta dur.

## Eşiği aşanları topla

Bir sensör 2, 5 ve 8 ölçtü. Eşik 2 olduğunda hangi değerler toplanır?
Önce tahmin et. Ardından programı çalıştır.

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

| Eşik | Eşiği aşanlar | Toplam |
|---|---|---|
| 2 | 5 ve 8 | 13 |
| 5 | 8 | 8 |

`main` ölçümleri bir dizide tutar. `iken` her turdan önce eşiği
sınar. `toplam` her çağrıda sıfırdan başlar. `için` diziyi sırayla
gezer. `eğer n > esik` eşit olanı atlar. Son turdan sonra eşik 8
olur ve döngü biter.

## Koşulu tersine çevir

`değil` doğruyu yanlışa, yanlışı doğruya çevirir. Tek başına
`!` yazarsan L013 alırsın. İki değerin farklı olup olmadığını
sınamak için `!=` kullanabilirsin.

<!-- kos cikis=0 -->
```kemgu
işlev bildir(dolu: mantıksal) {
    eğer değil dolu { yazdir_metin("yer var"); }
    değilse { yazdir_metin("dolu"); }
}
işlev main() -> tam32 {
    bildir(yanlış);
    bildir(doğru);
    ver 0;
}
```
```cikti
yer var
dolu
```

Bu yanlış yazımı ayrı bir dosyada yalnız denetle.

<!-- ret L013 -->
```kemgu
işlev main() -> tam32 {
    eğer !yanlış { ver 1; }
    ver 0;
}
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

Burada `duzelt(8)` dışarıdaki 3 değerini ekledi. Kapanış,
oluşturulduğu yerdeki bir değeri kullanabilen işlevdir.
`ek` sayısı kapanış kurulurken kopyalanır. Hesabın sonucunu döndür.
[Yakalanan bağa atama](../dil/KEMGU_Dil_Tanimi_1.0.md#kapanis-atama)
T022 verir. Bu kural metin ve yapı alanı için de geçerli. Diziyi yeniden
bağlayamazsın ama `d[0] = 5` ile öğesini değiştirirsen dışarıdan da 5 okursun.

Aşağıdaki kapanışta `ek` değerine yazmayı dene. Hatayı gidermek için
gövdeye yalnız `ver ek + 1;` yaz. Bu değişiklikle çağrı 4 döndürür.

<!-- ret T022 -->
```kemgu
işlev main() -> tam32 {
    değişken ek = 3;
    değişken artır = || { ek = ek + 1; ver ek; };
    yazdir_tam(artır());
    ver 0;
}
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

İkinci dal olarak `Durum::Durdu => { ver 0; }` ekleyip yeniden
denetle. İki durum da karşılanınca eksik dal hatası kalkar.

Tamsayıda [kalan değerleri karşılayan bir kol](../dil/KEMGU_Dil_Tanimi_1.0.md#tamsayi-kolu)
yoksa M001 alırsın. O değeri kullanacaksan son kola bir ad, atlayacaksan `_` yaz.
Örneğin iki dışında her sayıda 0 yazmak için
`eşleş n { 2 => { yazdir_tam(2); } _ => { yazdir_tam(0); } }` kullan.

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

## Atamadan sonra kaynağı oku

Her sayı çiftinde önce değişen adı, sonra kaynağı oku. İşlevin sayı
parametresi, `eşleş` kolunun açtığı sayı ve `için` döngüsünün öğesi
birer kopyadır. Son çiftte `a` ile `b` aynı diziyi gösterir.
`a[0].n` alanına yazınca iki adla da 8 okursun.

<!-- kos cikis=0 -->
```kemgu
yapı K { n: tam32; }

işlev değiştir(x: tam32) {
    x = 2;
    yazdir_tam(x);
}

işlev main() -> tam32 {
    değişken x = 1;
    değiştir(x);
    yazdir_tam(x);

    değişken o = değer(3);
    eşleş o { değer(n) => { n = 4; yazdir_tam(n); } hiç => { ver 1; } }
    eşleş o { değer(n) => { yazdir_tam(n); } hiç => { ver 1; } }

    değişken d: Dizi<tam32> = [5];
    için i: d { i = 6; yazdir_tam(i); }
    yazdir_tam(d[0]);

    değişken a: Dizi<K> = [K { n: 7 }];
    değişken b = a;
    a[0].n = 8;
    yazdir_tam(a[0].n);
    yazdir_tam(b[0].n);
    ver 0;
}
```
```cikti
2
1
4
3
6
5
8
8
```

## Kalanı sına

`n % 3`, sayıyı üçe böldüğünde kalan değerdir. Örneğin
`6 % 3 == 0` doğrudur. Bir sayının tam bölündüğünü böyle anlarsın.
Bölen sıfır olamaz.

## İşlev mi, çağrı sonucu mu?

Bir alanın tipi işlevse parantez, alandaki işlevi çağırır. İkinci
parantez ancak dönen değer de işlevse anlamlıdır. Son sütundaki
bağlantılar her değişikliği tam bir program içinde gösterir.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T001 | `yazdir_tam(k.f)` | Sayı beklenen yere işlevin kendisi gidiyor. Döndürdüğü sayıyı yazdır. | [`yazdir_tam(k.f())`](../../tests/kural169/ornek/adres.kem) |
| T006 | `yazdir_tam(oku()())` | İlk çağrı bir sayı veriyor. Sayıyı yeniden çağıramazsın. | [`yazdir_tam(oku())`](../../tests/kural169/ornek/cagri.kem) |
| T001 | `f("42")` | Tek kullanımlık işlev de kendi imzasını korur. Sayı bekliyorsa metin veremezsin. | [`f(42)`](../../tests/kural169/ornek/tekcagri.kem) |
| G004 | `f = art; ver f(41);` | İşlev parametresine yeniden atama yapılamaz. Yeni işlevi ayrı bir ada bağla. | [`değişken g = art; ver g(41);`](../../tests/kural169/ornek/islev.kem) |

### Tanıyı kendin gör

<details>
<summary>G004 tanısını dene</summary>

<!-- örnek G004 -->
<!-- ret G004 -->
```kemgu
işlev kim(n: tam32) -> tam32 { ver n; }
işlev art(n: tam32) -> tam32 { ver n + 1; }
işlev dene(f: işlev(tam32) -> tam32) -> tam32 {
    f = art; ver f(41);
}
işlev main() -> tam32 {
    yazdir_tam(dene(kim));
    ver 0;
}
```

</details>

<details>
<summary>T001 tanısını dene</summary>

<!-- örnek T001 -->
<!-- ret T001 -->
```kemgu
yapı Kap { f: işlev() -> tam32; }
işlev main() -> tam32 {
    değişken k = Kap { f: || 42 };
    yazdir_tam(k.f);
    ver 0;
}
```

</details>

<details>
<summary>T006 tanısını dene</summary>

<!-- örnek T006 -->
<!-- ret T006 -->
```kemgu
işlev oku() -> tam32 { ver 42; }
işlev main() -> tam32 {
    yazdir_tam(oku()());
    ver 0;
}
```

</details>

## Alıştırma 1

Bir dizideki çift sayıların adedini döndüren bir işlev yaz.

[Çözümü aç](cozumler.md#ders-02-1)

## Alıştırma 2

İki katını alan bir kapanışı 3 sayısına art arda üç kez uygula.

[Çözümü aç](cozumler.md#ders-02-2)

## Alıştırma 3

`iken` ile 1, 2, 3 ve 4 sayılarının çarpımını hesapla.

[Çözümü aç](cozumler.md#ders-02-3)

[Sonraki bölüm · Veri](03-veri.md)
