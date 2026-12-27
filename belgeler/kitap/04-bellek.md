# Bellek ve yaşam süresi

Bir işlevin ürettiği geçici diziyi düşün. Derleyici değerin nerede
kullanıldığını izler. Dışarı çıkmayan ayırmaları yerel bir bölgede
toplayabilir. Bölge kapandığında depolama topluca geri alınır.
Dönen değer çağıranda yaşayacaksa bölgesinin de yeterince uzun
yaşaması gerekir. Bu yüzden her öğe için `free` yazmazsın. Canlı
nesneleri bulmak için arka planda çalışan bir çöp toplayıcı gerekmez.

Bunun bir bedeli var. Aynı bölgede sürekli yeni dizi üreten uzun bir
döngü bellek biriktirebilir. En dıştaki `iken doğru` döngüsünde derleyici
bunu kendisi çözer: bölge yeterince büyüyünce, tur başında yaşayan
değerleri yeni bir bölgeye taşır ve eskisini kapatır. Duraklama yaşayan
verinin boyuyla orantılıdır, döngü boştayken hiç olmaz. Döngü başlarken
kapsamda bir kapanış, kanal, görev ya da generic tipli değer varsa taşıma
yapılmaz. Koşullu döngülerde de (`iken i < n`) yapılmaz. Oralarda
mümkünse mevcut diziyi güncelle. `--tahliye-yok` taşımayı kapatır.

## Ödünç alma ve sınır

`&` okumaya, `&değişken` değiştirmeye izin veren referanstır.
Aşağıdaki iki işleve aynı diziyi veriyoruz. İkinci çağrı birincinin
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

Tek öğenin dizini sıfırdır. İkinci çağrıda koruma olmasa `dizi_al`
sınır paniğiyle programı durdururdu. Bu paniği `eşleş` ile yakalayamazsın.
Sınır dışı erişimi ayrıca `make calistir_dizi_sinir_test` ile sınayabilirsin.

## Ham işaretçi

`bölge_al` için bellek yetkisi gerekir. Aşağıda bir öğe ayırıyoruz.
`geri_al` yetkiyi tüketir. Ayrılan yerin ömrünü bölge belirler.
`*tam32` adresini `güvensiz` içinde kullanırken doğru dizini ve
yazmadan önce ayrılmış olmasını sağlamak sana düşer.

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
