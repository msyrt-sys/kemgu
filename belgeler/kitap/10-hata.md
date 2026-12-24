# Hata işleme

<!-- kos cikis=0 -->
```kemgu
işlev paylastir(elma: tam32, kisi: tam32) -> sonuç<tam32, metin> {
    eğer kisi <= 0 { ver hata("kişi sayısı pozitif olmalı"); }
    ver tamam(elma / kisi);
}
işlev bildir(n: tam32) {
    eşleş paylastir(11, n) {
        tamam(pay) => { yazdir_tam(pay); }
        hata(neden) => { yazdir_metin(neden); }
    }
}
işlev main() -> tam32 {
    bildir(3);
    bildir(0);
    ver 0;
}
```
```cikti
3
kişi sayısı pozitif olmalı
```

İkinci çağrıda böleni kullanmadan önce denetledik. Sıfıra tamsayı bölme panik üretir.
`eşleş` paniği yakalayamaz. Burada çağıran, `hata` içindeki metni yazıp çalışmayı sürdürür.
Bölüm sıfıra doğru kırpılır. Örneğin −11 bölü 3 işleminin sonucu −3 olur.

## Başarıyı bir sonraki adıma taşı

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::json::{json_ayristir, json_sayi_al};
işlev puan(s: metin) -> sonuç<tam64, metin> {
    eşleş json_ayristir(s) {
        hata(h) => { ver hata(h); }
        tamam(d) => {
            eşleş json_sayi_al(d) {
                değer(n) => { ver tamam(n); }
                hiç => { ver hata("tamsayı gerekli"); }
            }
        }
    }
    ver hata("okunamadı");
}
işlev main() -> tam32 {
    eşleş puan("1.5") {
        tamam(n) => { yazdir_tam64(n); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
tamsayı gerekli
```

Burada sözdizimi geçerli. `json_sayi_al` yalnız tam sayı varyantını açar.
`hiç` değerine uygulamanın bildiği nedeni ekledik. Ayrıştırıcının kendi hatası
varsa onu değiştirmeden üst katmana taşıyoruz.

## Alıştırma 1

Boş ad için neden içeren bir hata döndür. Hatayı yazdır.

[Çözümü aç](cozumler.md#ders-10-1)

## Alıştırma 2

Boş seçimlik için 17 yedek değerini kullan.

[Çözümü aç](cozumler.md#ders-10-2)

## Alıştırma 3

`[2,3]` metnini JSON olarak oku. Başarıda öğe sayısını yaz.

[Çözümü aç](cozumler.md#ders-10-3)

[Sonraki bölüm · Tip parametreleri](11-generic.md)
