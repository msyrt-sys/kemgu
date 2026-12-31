# Bellek ve yaşam süresi

Bir işlevin ürettiği geçici diziyi düşün. Derleyici değerin nerede
kullanıldığını izler. Dışarı çıkmayan ayırmaları yerel bir bölgede
toplayabilir. Bölge kapandığında depolama topluca geri alınır.
Dönen değer çağıranda yaşayacaksa bölgesinin de yeterince uzun
yaşaması gerekir. Bu yüzden her öğe için `free` yazmazsın. Canlı
nesneleri bulmak için arka planda çalışan bir çöp toplayıcı gerekmez.

Bunun bir bedeli var. Aynı bölgede sürekli yeni dizi üreten uzun bir
döngü bellek biriktirebilir. En dıştaki `iken doğru` döngüsünde derleyici
bölge büyüdükçe canlı değerleri yeni bir bölgeye taşıyıp eskisini
kapatabilir. Bu işlem her döngüde yapılmaz. Örneğin döngü başlarken
kapsamda bir bellek yetkisi, kapanış, kanal, görev ya da generic tipli
değer varsa taşıma yapılmaz. Koşullu döngülerde de (`iken i < n`) yapılmaz. Oralarda
mümkünse mevcut diziyi güncelle. `--tahliye-yok` taşımayı kapatır.

## Ödünç alma ve sınır

`&` okumaya, `&değişken` değiştirmeye izin veren referanstır.
Aşağıdaki iki işleve aynı diziyi veriyoruz. Okuma çağrısı artırma işleminin
yaptığı değişikliği görür.

<!-- kos cikis=0 -->
```kemgu
işlev artir(d: &değişken Dizi<tam32>) {
    eğer dizi_boyut(d) > 0 {
        dizi_yaz(d, 0, dizi_al(d, 0) + 1);
    }
}
işlev goster(d: &Dizi<tam32>, i: tam32) {
    eğer i >= 0 ve i < dizi_boyut(d) {
        yazdir_tam(dizi_al(d, i));
    } değilse {
        yazdir_metin("dizin geçersiz");
    }
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [9];
    artir(&değişken d);
    goster(&d, 0);
    goster(&d, 1);
    ver 0;
}
```
```cikti
10
dizin geçersiz
```

Tek öğenin dizini sıfırdır. Son çağrıda koruma olmasa `dizi_al`
sınır paniğiyle programı durdururdu. Bu paniği `eşleş` ile yakalayamazsın.
Sınır dışı erişimi ayrıca `make calistir_dizi_sinir_test` ile sınayabilirsin.

## Ham işaretçi

`bölge_al` için bellek yetkisi gerekir. Aşağıda bir öğe ayırıyoruz.
`geri_al` yetkiyi tüketir. [Ayrılan yerin ömrünü bölge belirler](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-003).
`*tam32` adresini `güvensiz` içinde kullanırken doğru dizini ve
yazmadan önce ayrılmış olmasını sağlamak sana düşer.
[Tahliye](../dil/KEMGU_Dil_Tanimi_1.0.md#tahliye-adresi) veriyi
taşırsa eski ham adresi kullanma. Yaşayan değerden yeniden adres al.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Tek hücre ayırmak için bellek yetkisi gerekiyor.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    değişken p: *tam32 = bölge_al(y, 1);
    geri_al(y);
    güvensiz {
        p[0] = 25;
        yazdir_tam(p[0]);
    }
    ver 0;
}
```
```cikti
25
```

Ham adresi açtığın yerde ömrün sürdüğünü kendin doğrula. Adresi
`güvensiz` dışında açmak G001 verir. Küresel değişkene erişmek de
`güvensiz` ister. Bu blok eşzamanlı yazmaları kendiliğinden sıralamaz.

## Modülün sayacı

Aynı işlevi iki kez çağırdığında sayacın kaldığı yerden devam etmesini
istiyorsun. Modülün küresel değişkenine erişimi tek işlevde topla.
Küresel değişkenin başlangıç değeri kendi tipinde bir literal olmalı.
Bu örnekte aynı anda yalnız bir görev çalışıyor.

<!-- kos cikis=0 -->
```kemgu
küresel değişken sıra: tam32 = 40;
işlev sonraki() -> tam32 {
    güvensiz {
        sıra = sıra + 1;
        ver sıra;
    }
}
işlev main() -> tam32 {
    yazdir_tam(sonraki());
    yazdir_tam(sonraki());
    ver 0;
}
```
```cikti
41
42
```

Başka bir dosyadan erişmek istersen işlevi `genel` olarak bildir.
Küresel değişkeni `genel` yapmak P051 verir. Ayrıntılar
[DT-BEL-004](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-004) kuralında.

<!-- ret P051 -->
```kemgu
genel küresel değişken sıra: tam32 = 40;
```

## Yazma ve saklama izni

Bir başvuruyu açmak veya ona yeni bir ad vermek yazma izni kazandırmaz.
Yazacaksan çağıran da değiştirilebilir başvuru vermeli. Saklayacaksan
başvurunun gösterdiği yerin ne zaman ortadan kalkacağını düşün.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T022 | `yaz(r: &S)` | İşlev, salt okunur başvuruyu açıp alana yazıyor. Yazma gereğini imzada bildir. | [`yaz(r: &değişken S)`](../../tests/kural169/ornek/yol.kem) |
| T022 | `dizi_ekle(&d, 42)` | Ekleme dizinin boyunu değiştirir. Burada değiştirilebilen diziyi doğrudan ver. | [`dizi_ekle(d, 42)`](../../tests/kural169/ornek/ekle.kem) |
| T022 | `eşleş &s` | Tek adla bağlanan değer de başvurudur. Alanı değiştireceksen yazılabilir başvuruyu sına. | [`eşleş &değişken s`](../../tests/kural169/ornek/desen.kem) |
| T007 | `rr.oku()` | Yöntem somut çift başvuruda aranmaz. Önce dış başvuruyu aç. | [`(*rr).oku()`](../../tests/kural169/ornek/cift.kem) |
| G006 | `-> &&S { ver &kendin; }` | Alıcının başvurusunu tutan yerel yuva dönüşte yok olur. Alıcının kendisine başvur. | [`-> &S { ver kendin; }`](../../tests/kural169/ornek/yuva.kem) |
| G006 | `dizi_ekle(d, w);` | Yapıdaki adres kapanıştan sonra geçersiz kalabilir. Sayıyı okuyup sayı dizisine ekle. | [`dizi_ekle(v, *w.p);`](../../tests/kural169/ornek/kapanis.kem) |
| G003 | `d = [42]` | Tipi yazılmayan yığın dizisini işlev değerine dinamik dizi gibi geçiremezsin. Tipi baştan belirt. | [`d: Dizi<tam32> = [42]`](../../tests/kural169/ornek/yigin.kem) |
| G001 | `p: *tam32` | Ham işaretçiye yeni ad vermek okumayı güvenli kılmaz. Yalnız ödünç okuma gerekiyorsa başvuru al. | [`p: &tam32`](../../tests/kural169/ornek/ham.kem) |

### Aynı nesneyi değiştir

Değiştirilebilir başvuruyu açıp yöntem çağırdığında alıcının kendisi
değişir. Bu kural küresel değişken için de geçerlidir. Çift başvuruda
alanı değiştirmek içteki başvuruyu değiştirmez. Salt okunur bir
başvuru bekleyen dizi öğesine veya varyant yüküne değiştirilebilir
başvuru verebilirsin. Tersi geçerli olmaz.

Bir çağrıda değiştirilebilir verdiğin yeri ikinci kez verme. Okunur
başvuru da sayılır: `f(&k, &değişken k)` olmaz. Aynı yapının `k.a` ve
`k.b` alanlarını birlikte verebilirsin.
[Aynı alanı iki kez](../dil/KEMGU_Dil_Tanimi_1.0.md#cift-basvuru)
verirsen T054 alırsın. `&değişken k` ile `&değişken k.a` da çakışır. Elindeki `r`
başvurusunu iki kez vermek (`f(r, r)`) de aynı hatadır.
Örnekte ikinci argümanı `&değişken k.b` yaparak hatayı gider.

<!-- ret T054 -->
```kemgu
yapı K { a: tam32; b: tam32; }
işlev yaz(x: &değişken tam32, y: &değişken tam32) {}
işlev main() -> tam32 {
    değişken k = K { a: 1, b: 2 };
    yaz(&değişken k.a, &değişken k.a);
    ver 0;
}
```

<!-- örnek sayaç -->
<!-- kos cikis=0 -->
```kemgu
yapı Sayaç { n: tam32; }
uygula Sayaç {
    işlev artır(&değişken kendin) { kendin.n = kendin.n + 1; }
    işlev oku(&kendin) -> &tam32 { ver &kendin.n; }
}
işlev ekle(r: &değişken Sayaç) { (*r).artır(); }
işlev sayı(r: &Sayaç) -> &tam32 { ver r.oku(); }
işlev main() -> tam32 {
    değişken s = Sayaç { n: 41 };
    ekle(&değişken s);
    yazdir_tam(*sayı(&s));
    ver 0;
}
```
```cikti
42
```

Burada dönen adres, çağıranın sayacındaki alana aittir. Bir yapı
kopyasının başvuru alanına yerel adresi koyabilmen, bu adresi
döndürebileceğin anlamına gelmez. Kopyadaki sayı dizisi tek başına
adres saklamaz. Başvuruyla verilen sayı veya kurucu ifadesi de
beklenen hedef tipini alır.

İşaretsiz sekiz bitlik 200, öğe sayısı veya ham indis olarak da
200 kalır. Ham işaretçiyle ulaştığın yapı alanında yazma sınırını
kendin doğrula. Olağan dizilerde 2⁶³ ve üstündeki indisler de sınır
denetimine girer. İlk öğeye erişmek için daima sıfırı kullan.

### Tanıyı kendin gör

<details>
<summary>G003 tanısını dene</summary>

<!-- örnek G003 -->
<!-- ret G003 -->
```kemgu
işlev main() -> tam32 {
    değişken d = [42];
    değişken ilk = |a: Dizi<tam32>| a[0];
    yazdir_tam(ilk(d));
    ver 0;
}
```

</details>

<details>
<summary>G006 tanısını dene</summary>

<!-- örnek G006 -->
<!-- ret G006 -->
```kemgu
yapı R { p: &tam32; }
işlev oku(f: işlev(R) -> tam32) {
    değişken n = 42;
    f(R { p: &n });
}
işlev main() -> tam32 {
    değişken d: Dizi<R> = [];
    değişken v: Dizi<tam32> = [];
    oku(|w: R| { dizi_ekle(d, w); ver 0; });
    yazdir_tam(v[0]);
    ver 0;
}
```

</details>

<details>
<summary>T022 tanısını dene</summary>

<!-- örnek T022 -->
<!-- ret T022 -->
```kemgu
yapı S { n: tam32; }
işlev yaz(r: &S) { (*r).n = 42; }
işlev main() -> tam32 {
    değişken s = S { n: 1 };
    yaz(&değişken s);
    yazdir_tam(s.n);
    ver 0;
}
```

</details>

<details>
<summary>T007 tanısını dene</summary>

<!-- örnek T007 -->
<!-- ret T007 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev oku(&kendin) -> tam32 { ver kendin.n; } }
işlev al(rr: &&S) -> tam32 { ver rr.oku(); }
işlev main() -> tam32 {
    değişken s = S { n: 42 };
    değişken r = &s;
    yazdir_tam(al(&r));
    ver 0;
}
```

</details>

## Alıştırma 1

Boş dizinin son öğesini güvenle sorgula. Yokluğu `hiç` ile bildir.

[Çözümü aç](cozumler.md#ders-04-1)

## Alıştırma 2

Bir işlev içinde dizinin ilk öğesini sıfırla. Değişikliği çağıranda oku.

[Çözümü aç](cozumler.md#ders-04-2)

## Alıştırma 3

Bir diziyi salt okuyan işlevde öğe sayısını bul.

[Çözümü aç](cozumler.md#ders-04-3)

[Sonraki bölüm · Tek kullanımlık değerler](05-tekkez.md)
