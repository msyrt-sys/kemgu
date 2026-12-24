# Sık yapılan hatalar

Bu sıra `test/altin/sonuc.tsv` içindeki `test/check_korpus/` tanı kayıtlarına dayanır. Her kodun her görünümü bir kez sayıldı. `OK` bir tanı sayılmadı. Bu sayılar testlerin dağılımını gösterir. Gerçek kullanıcı sıklığı ölçülmedi. Aynı kodun diğer nedenleri için [tanı dizinine](tani-dizini.md) bak.

## T001 · Atamada tip (284)

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = "3";
    ver 0;
}
```

Başlangıç değerini bildirilen tipe uydur. Sayı yazacaksan tırnakları kaldır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = 3;
    yazdir_tam(n);
    ver 0;
}
```
```cikti
3
```

## L001 · Sahipsiz kaynak (66)

<!-- ret L001 -->
```kemgu
işlev main() -> tam32 {
    // Tüketilmeden bırakılan kaynağı gösterir.
    değişken k = tekkez_olustur(5);
    ver 0;
}
```

Bütün çıkış yollarında kaynağı tam bir kez tüket.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Kaynağın tek sahibi bu bağlamadır.
    değişken k = tekkez_olustur(5);
    imha(k);
    yazdir_metin("kapandı");
    ver 0;
}
```
```cikti
kapandı
```

## CT003 · Gizlilik etiketini kaybetme (64)

<!-- ret CT003 -->
```kemgu
işlev main() -> tam32 {
    değişken g: sabitsüre<tam32> = sabitsüre_olustur(5);
    yazdir_tam(g olarak tam32);
    ver 0;
}
```

Dönüşüm gizlilik etiketini kaldıramaz. Yalnız yayımlanması amaçlanan örnek sonucu açıkça ifşa et.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken g: sabitsüre<tam32> = sabitsüre_olustur(5);
    yazdir_tam(ifşa(g));
    ver 0;
}
```
```cikti
5
```

## T002 · Bilinmeyen ad (53)

<!-- ret T002 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(puan);
    ver 0;
}
```

İsmi önce bağla. Yazımını ve geçerli olduğu kapsamı denetle.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken puan = 9;
    yazdir_tam(puan);
    ver 0;
}
```
```cikti
9
```

## T013 · Dizide karışık tip (52)

<!-- ret T013 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, "2"];
    ver 0;
}
```

Dizinin bütün öğeleri tek bir öğe tipine uymalıdır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2];
    yazdir_tam(d[1]);
    ver 0;
}
```
```cikti
2
```

## T020 · Dönüş tipi (51)

<!-- ret T020 -->
```kemgu
işlev varlik() -> tam32 { ver doğru; }
işlev main() -> tam32 {
    yazdir_tam(varlik());
    ver 0;
}
```

İşlevin bildirdiği tip, döndürdüğün değerle uyuşmalı. Mantıksal sonucu koşulda kullan.

<!-- kos cikis=0 -->
```kemgu
işlev varlik() -> mantıksal { ver doğru; }
işlev main() -> tam32 {
    eğer varlik() { yazdir_metin("var"); }
    ver 0;
}
```
```cikti
var
```

## T024 · Aynı kapsamda iki bildirim (51)

<!-- ret T024 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 3;
    değişken n = 4;
    ver 0;
}
```

Mevcut değeri değiştirmek için yeniden bildirim yapmadan ata.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 3;
    n = 4;
    yazdir_tam(n);
    ver 0;
}
```
```cikti
4
```

## T022 · Atama hedefi (47)

<!-- ret T022 -->
```kemgu
işlev main() -> tam32 {
    5 = 3;
    ver 0;
}
```

Sayı sabiti depolama yeri olamaz. Yazılabilir bir değişken kullan.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 5;
    n = 3;
    yazdir_tam(n);
    ver 0;
}
```
```cikti
3
```

## G006 · Yerel adresin ömrü (45)

<!-- ret G006 -->
```kemgu
işlev verici() -> &tam32 { değişken n = 4; ver &n; }
işlev main() -> tam32 {
    ver 0;
}
```

İşlevden döndüğünde yerel hücre artık yaşamaz. Değerini kopyalayarak döndür.

<!-- kos cikis=0 -->
```kemgu
işlev verici() -> tam32 { değişken n = 4; ver n; }
işlev main() -> tam32 {
    yazdir_tam(verici());
    ver 0;
}
```
```cikti
4
```

## L002 · İkinci tüketim (43)

<!-- ret L002 -->
```kemgu
işlev main() -> tam32 {
    // İkinci tüketim reddedilir.
    değişken k = tekkez_olustur(9);
    imha(k);
    imha(k);
    ver 0;
}
```

İlk tüketimden sonra aynı bağlamayı tekrar kullanma.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Sahip tek bir kapatma yapar.
    değişken k = tekkez_olustur(9);
    imha(k);
    yazdir_metin("bitti");
    ver 0;
}
```
```cikti
bitti
```

## T014 · Boş dizi (30)

<!-- ret T014 -->
```kemgu
işlev main() -> tam32 {
    değişken d = [];
    ver 0;
}
```

Hiç öğe yoksa bağlama öğe tipini yaz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [];
    yazdir_tam(dizi_boyut(d));
    ver 0;
}
```
```cikti
0
```

## T043 · Sayının genişliği (30)

<!-- ret T043 -->
```kemgu
işlev main() -> tam32 {
    değişken n: dtam8 = 300;
    ver 0;
}
```

İşaretsiz sekiz bit en çok 255 tutar. Değeri korumak için daha geniş tip seç.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: dtam16 = 300;
    yazdir_tam(n olarak tam32);
    ver 0;
}
```
```cikti
300
```

## CP005 · Yetkiyi tüketme (27)

<!-- ret CP005 -->
```kemgu
işlev main() -> tam32 {
    // Açık kalan bellek iznini göstermek için.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    ver 0;
}
```

İzinle işin bittiğinde geri al. Aynı izni yeniden kullanma.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Bellek izni bu kapsamda son bulur.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    geri_al(y);
    yazdir_metin("iade");
    ver 0;
}
```
```cikti
iade
```

## P001 · Üst düzey ifade (27)

<!-- ret P001 -->
```kemgu
yazdir_tam(3);
işlev main() -> tam32 {
    ver 0;
}
```

Çalıştırılacak ifadeyi bir işlevin gövdesine taşı.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(3);
    ver 0;
}
```
```cikti
3
```

## LR002 · Yapıda doğrusal alan (23)

<!-- ret LR002 -->
```kemgu
// Alanın sahibinin de doğrusal olması gerekiyor.
yapı K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    ver 0;
}
```

Alan tek tüketim istiyorsa taşıyıcıyı da tek kullanımlık bildir.

<!-- kos cikis=0 -->
```kemgu
// Tek kullanımlık alan yalnız doğrusal yapıda taşınır.
yapı tekkez K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    yazdir_metin("tip hazır");
    ver 0;
}
```
```cikti
tip hazır
```

## Alıştırma 1

T014 almadan boş bir metin dizisi oluştur. Öğelerini say.

[Çözümü aç](cozumler.md#ders-15-1)

## Alıştırma 2

T043 almadan 256 sayısını işaretsiz bir tipte tut.

[Çözümü aç](cozumler.md#ders-15-2)

## Alıştırma 3

G006 almadan işlevin yerel ölçümünü çağırana aktar.

[Çözümü aç](cozumler.md#ders-15-3)

[İlk bölüme dön](01-baslangic.md)
