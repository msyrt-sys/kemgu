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

[Panikte](../dil/panik.md) standart çıktı boşaltılır. Açık dosyada ise
yalnız daha önce başarıyla boşalttığın veriye güven. `dosya_yaz(f, "")`
tamponu boşaltır. Fiziksel diskte kalıcılık için güvence vermez.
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

## Kalan ve çıkış kodu

Bölünen negatifse sıfırdan farklı kalan da negatiftir. Aşağıdaki
örnekte bölüm ile kalandan ilk sayıyı yeniden kurabilirsin.

<!-- kos cikis=7 -->
```kemgu
işlev main() -> tam32 {
    değişken n = -11;
    yazdir_tam(n / 3);
    yazdir_tam(n % 3);
    ver 7;
}
```
```cikti
-3
-2
```

Üç kere −3 ile −2'nin toplamı −11 eder. `main` işlevinin döndürdüğü 7
ekrana yazılmaz. Programı çalıştırdıktan hemen sonra Bash'te `echo $?`
ile çıkış kodunu görebilirsin. Bu örnek sıfırdan farklı kodla sonlanır.
[Aritmetik ve sonlanma](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-cal-001)
bölümünde diğer aritmetik işlemleri de bulabilirsin.

## Dizinin uzunluğunu oku

JSON, metinle veri taşıma biçimidir. Köşeli ayraçlar dizi kurar.
Ayrıştırma başarılıysa `json_uzunluk` ile bu dizinin öğelerini say.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::json::{json_ayristir, json_uzunluk};
işlev main() -> tam32 {
    eşleş json_ayristir("[5, 10, 15]") {
        tamam(d) => { yazdir_tam(json_uzunluk(d)); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
3
```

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
