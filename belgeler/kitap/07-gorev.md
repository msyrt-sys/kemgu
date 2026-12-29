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
sahiplik taşınır. Görev birleştirilene kadar eski bağlamadan erişim L002 verir.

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

## Kanalı yönüne göre paylaş

<!-- kos cikis=0 -->
```kemgu
işlev bildir(u: gönderen<tam32>) { kanal_gönder(u, 17); }
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    bildir(gönderen(k));
    yazdir_tam(kanal_al(alan(k)));
    ver 0;
}
```
```cikti
17
```

`gönderen(k)` işlevin yalnız yazmasını sağlar. `alan(k)` ile alıcı
ucunu seçersin. Yalnız okuyan bir işlevin parametresini
`u: alan<tam32>` yaz ve gövdede `kanal_al(u)` çağır. Ters yönde kullanım DRF007 verir. Dolu kanalda
gönderici, boş kanalda alıcı bekler.

## Kilidi tipiyle taşı

`kilit_olustur` bir `KilitTutamacı` verir. Onu işleve geçirebilir, yapıda
saklayabilirsin. Metin ya da başka tür bir tutamaç yerine kullanamazsın.

<!-- kos cikis=0 -->
```kemgu
işlev iki_kez(k: KilitTutamacı) -> tam32 {
    kilit_al(k);
    kilit_birak(k);
    kilit_al(k);
    kilit_birak(k);
    ver 2;
}
işlev main() -> tam32 {
    değişken k = kilit_olustur();
    yazdir_tam(iki_kez(k));
    kilit_yok(k);
    ver 0;
}
```
```cikti
2
```

`kilit_yok` sonrasında aynı kilidi kullanan program panikle durur. Kilidi
elle bırakmayı unutma riskini `stdlib::kilit` modülündeki `kilitle` kaldırır.

## Alıştırma 1

Bir göreve sayı yakalat. Görevin karesini hesapladığı sayının sonucunu ana görevde yaz.

[Çözümü aç](cozumler.md#ders-07-1)

## Alıştırma 2

İki iletilik kanala iki sayı gönder. Sayıları gönderim sırasıyla alıp farkını yaz.

[Çözümü aç](cozumler.md#ders-07-2)

## Alıştırma 3

Kanalın yalnız alıcı ucunu bir işleve geçir. 9 değerinin iki katını yaz.

[Çözümü aç](cozumler.md#ders-07-3)

[Sonraki bölüm · Sabit süre ve yetki](08-yetki.md)
