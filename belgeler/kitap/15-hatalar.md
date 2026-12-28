# Sık yapılan hatalar

Bu on beş kod, derleyicinin kendi testlerinde en sık görülenlerdir. Gerçek kullanıcı sıklığı ölçülmedi. Aynı kodun diğer nedenleri için [tanı dizinine](tani-dizini.md) bak.

## T001 · Atamada tip

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = "3";
    ver 0;
}
```

T001 iletisi her zaman iki tipi de yazmaz. Burada soldaki `tam32` beklenen tiptir. Sağdaki `"3"` ise `metin` değeridir. Başlangıç değerini bildirilen tipe uydur. Sayı yazacaksan tırnakları kaldır.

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

## CT003 · Gizlilik etiketini kaybetme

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

## L001 · Sahipsiz kaynak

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

## L002 · İkinci tüketim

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

## T024 · Aynı kapsamda iki bildirim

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

## T020 · Dönüş tipi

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

## T002 · Bilinmeyen ad

<!-- ret T002 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(puan);
    ver 0;
}
```

İsmi önce bağla. Yazımını ve geçerli olduğu kapsamı denetle.

Birden çok ad birden bulunamıyorsa önce `kullan` satırına bak.
Örneğin `kullan model::*;` satırında `kullan: modul yuklenemedi` yazıyorsa
`model.kem` dosyasının yolunu denetle. Dosyayı doğrudan
`build/kemgu --check model.kem` ile sına. Modülün kendi ilk hatasını
düzeltip asıl dosyayı yeniden denetle. Eksik ad, yöntem ve özellik
bildirimlerine ilişkin hataların bir bölümü bu adımda ortadan kalkabilir.

Seçili bir adı `kullan model::{oku};` ile alırsın. `kullan model::oku;`
ayrı bir modül yolu arar. [Modül dersinde](06-moduller.md) iki dosyayı
birlikte deneyebilirsin.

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

## T022 · Atama hedefi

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

## G006 · Yerel adresin ömrü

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

## T013 · Dizide karışık tip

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

## T043 · Sayının genişliği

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

## T014 · Boş dizi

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

## CP005 · Yetkiyi tüketme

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

## T011 · Bilinmeyen tip

<!-- ret T011 -->
```kemgu
yapı Nokta { x: tam32; }
işlev main() -> tam32 {
    değişken n: Nokat = Nokta { x: 3 };
    ver 0;
}
```

Tip adının yazımını düzelt. Ad başka modüldeyse `kullan` ile al.

<!-- kos cikis=0 -->
```kemgu
yapı Nokta { x: tam32; }
işlev main() -> tam32 {
    değişken n: Nokta = Nokta { x: 3 };
    yazdir_tam(n.x);
    ver 0;
}
```
```cikti
3
```

## LR002 · Yapıda doğrusal alan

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

[Sonraki bölüm · Okunacak programlar](16-programlar.md)
