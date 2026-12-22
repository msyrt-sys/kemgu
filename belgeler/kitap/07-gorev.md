# Görev ve kanal

İşi başlatan kod sonucu beklerken iki taraf arasında bir mesaj
gönderelim. `kanal_oluştur(1)` bir öğe saklayabilir. `kanal_al` mesaj
gelene kadar bekler. `görev_başlat` başarısız olabileceği için yalnız
`tamam` dalında mesaj bekliyoruz. `görev_birleştir` görevin bitmesini
bekler ve dönüş değerini verir.

<!-- kos cikis=0 -->
```kemgu
işlev uret(k: kanal<tam32>) -> tam32 {
    kanal_gönder(k, 21);
    ver 0;
}
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    eşleş görev_başlat(|| uret(k)) {
        tamam(g) => {
            yazdir_tam(kanal_al(k));
            ver görev_birleştir(g);
        }
        hata(m) => { yazdir_metin(m); ver 1; }
    }
}
```
```cikti
21
```

## Göreve ne taşınır?

Bir sayı kopyalanabilir. Kanal görevler arasında haberleşmek için
paylaşılır. Değiştirilebilir bir diziyi görev kapanışı yakalarsa
sahiplik taşınır. Eski bağlamadan yapılan erişim L002 verir.

<!-- ret L002 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1];
    eşleş görev_başlat(|| dizi_al(d, 0)) {
        tamam(g) => { dizi_yaz(d, 0, 2); ver görev_birleştir(g); }
        hata(m) => { ver 1; }
    }
}
```

Referansı taşımak da yeterli olmaz. Ana görev diziyi hâlâ
değiştirebilirdi. Aşağıda iki görev aynı diziyi büyütebileceği
için dışarıdaki referansın yakalanması DRF008 ile reddedilir.

<!-- ret DRF008 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1];
    değişken r: &değişken Dizi<tam32> = &değişken d;
    eşleş görev_başlat(|| { dizi_ekle(r, 2); ver 0; }) {
        tamam(g) => { dizi_ekle(d, 3); ver görev_birleştir(g); }
        hata(m) => { ver 1; }
    }
}
```

[Sonraki bölüm · Sabit süre ve yetki](08-yetki.md)
