# Bellek ve yaşam süresi

Bir işlevin ürettiği geçici diziyi düşün. Derleyici değerin nerede
kullanıldığını izler. Dışarı çıkmayan ayırmaları yerel bir bölgede
toplayabilir. Bölge kapandığında depolama topluca geri alınır.
Dönen değer çağıranda yaşayacaksa bölgesinin de yeterince uzun
yaşaması gerekir. Bu yüzden her öğe için `free` yazmazsın. Canlı
nesneleri bulmak için arka planda çalışan bir çöp toplayıcı gerekmez.

Bunun bir bedeli var. Aynı bölgede sürekli yeni dizi üreten uzun bir
döngü bellek biriktirebilir. Arka plan tahliyesi henüz yok (D-780).
Mümkünse mevcut diziyi güncelle.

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

## Alıştırma 1

Boş dizinin son öğesini güvenle sorgula. Yokluğu `hiç` ile bildir.

<details>
<summary>Çözümü göster</summary>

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

</details>

## Alıştırma 2

Bir işlev içinde dizinin ilk öğesini sıfırla. Değişikliği çağıranda oku.

<details>
<summary>Çözümü göster</summary>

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

</details>

[Sonraki bölüm · Tek kullanımlık değerler](05-tekkez.md)
