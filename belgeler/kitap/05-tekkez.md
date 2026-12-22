# Tek kullanımlık değerler

Bir bileti bir kez okutmak istiyorsun. `tekkez_olustur` ile sarılan
numarayı `kullan` ile alırsın. Okutmadan iptal etmek için `imha`
kullan. İki işlem de bağlamayı tüketir. Birden çok alanı birlikte
izlemek için yapıyı `tekkez` olarak bildir.

<!-- kos cikis=0 -->
```kemgu
// İptal edilen bilet yeniden dolaşıma girmesin.
yapı tekkez Bilet { sira: tam32; }
işlev main() -> tam32 {
    // Numarayı yalnız bir çağrı alabilir.
    değişken no: tekkez<tam32> = tekkez_olustur(17);
    yazdir_tam(kullan(no));
    değişken iptal: Bilet = Bilet { sira: 18 };
    imha(iptal);
    ver 0;
}
```
```cikti
17
```

## L001 · Sahipsiz bırakma

İşlev bitiyor ama bilet hâlâ elde. İptal edeceksen çıkıştan önce
`imha(b)` çağır.

<!-- ret L001 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    ver 0;
}
```

## L002 · İkinci tüketim

İkinci çağrının alabileceği bir değer kalmadı. Numarayı yeniden
yazdırman gerekiyorsa ilk `kullan` sonucunu sakla.

<!-- ret L002 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    değişken ilk = kullan(b);
    değişken tekrar = kullan(b);
    ver 0;
}
```

## L005 · Dalların uyuşmaması

İptal yoksa bilet tüketilmeden kalıyor. `değilse` dalında numarayı
alıp işleyerek iki yolu da tamamla.

<!-- ret L005 -->
```kemgu
işlev bitir(iptal: mantıksal) {
    değişken b = tekkez_olustur(17);
    eğer iptal { imha(b); }
}
işlev main() -> tam32 { bitir(doğru); ver 0; }
```

## Alıştırma 1

L002 örneğindeki bileti bir kez tüketip numarasını iki kez yaz.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    değişken no: tam32 = kullan(b);
    yazdir_tam(no);
    yazdir_tam(no);
    ver 0;
}
```
```cikti
17
17
```

</details>

## Alıştırma 2

L005 örneğini düzelt. Hem iptal hem de geçiş yolunu çağır.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev bitir(iptal: mantıksal) {
    değişken b = tekkez_olustur(17);
    eğer iptal {
        imha(b);
        yazdir_metin("iptal");
    } değilse {
        yazdir_tam(kullan(b));
    }
}
işlev main() -> tam32 {
    bitir(doğru);
    bitir(yanlış);
    ver 0;
}
```
```cikti
iptal
17
```

</details>

[Sonraki bölüm · Genel işlevler ve modüller](06-moduller.md)
