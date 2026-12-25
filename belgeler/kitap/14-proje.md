# İki dosyalı bir proje

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan tutar::{toplam};
işlev main() -> tam32 {
    değişken fiyat: tam32 = 20;
    eğer doğru {
        değişken fiyat: tam32 = 15;
        yazdir_tam(toplam(fiyat, 2));
    }
    yazdir_tam(toplam(fiyat, 2));
    ver 0;
}
// dosya: tutar.kem
işlev indirim(n: tam32) -> tam32 { ver n / 10; }
genel işlev toplam(fiyat: tam32, adet: tam32) -> tam32 {
    değişken tutar: tam32 = fiyat * adet;
    ver tutar - indirim(tutar);
}
```
```cikti
27
36
```

İki dosyayı aynı klasöre kaydet. `// dosya` satırları örneğin sınırlarını
gösterir. Giriş dosyası `ana.kem`. `kullan tutar::{toplam};` satırı
`tutar.kem` dosyasından yalnız genel işlevi seçer. Derleyiciye giriş
dosyasını ver. Kardeş dosyayı kendisi bulur.

```sh
build/kemgu --llvm build/ana.kem > build/ana.ll
clang -O2 build/ana.ll build/kdl_runtime.o -o build/ana && build/ana
```

İç bloktaki `fiyat` dıştakini gölgeler. Blok bitince eski değer görünür.
Aynı blokta iki kez aynı adı bağlarsan T024 alırsın.

## Özel yardımcı

<!-- ret T041 -->
```kemgu
// dosya: ana.kem
kullan tutar;
işlev main() -> tam32 { ver tutar::indirim(30); }
// dosya: tutar.kem
işlev indirim(n: tam32) -> tam32 { ver n / 10; }
```

`indirim` modül içinde kalır. Modül adını yazmak özel işleve erişim
sağlamaz. Tutarı hesaplarken yalnız `toplam` işlevine başvur.

## Alıştırma 1

İç blokta 1 değerini 2 ile gölgele. Önce içteki sonra dıştaki değeri yaz.

[Çözümü aç](cozumler.md#ders-14-1)

## Alıştırma 2

Kardeş modülden bir üçleme işlevini seç. 8 için çağır.

[Çözümü aç](cozumler.md#ders-14-2)

## Alıştırma 3

Özel yardımcı ile fiyatı beş azalt. Dışarıya yalnız son fiyatı aç.

[Çözümü aç](cozumler.md#ders-14-3)

[Sonraki bölüm · Sık yapılan hatalar](15-hatalar.md)
