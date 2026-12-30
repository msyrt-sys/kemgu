# Rust'tan geçiş

Rust'taki `Option` için `seçimlik`, `Result` için `sonuç` kullan.
`Some` ile `None` karşılığında `değer` ile `hiç` yazarsın.
Rust'taki `match` yerine `eşleş` yaz. Bir kolun sonundaki değeri
döndürmek için `ver` kullan.

## Eksik kayıt ile geçersiz kaydı ayır

Bir sıcaklık ölçülmemiş olabilir. Ölçüm varsa eksi 273'ün altındaki
tam dereceleri reddedelim. İçteki seçeneği dıştaki sonuçtan ayrı aç.

<!-- kos cikis=0 -->
```kemgu
işlev oku(x: seçimlik<tam32>) -> sonuç<seçimlik<tam32>, metin> {
    eşleş x {
        hiç => { ver tamam(hiç); }
        değer(t) => {
            eğer t < -273 { ver hata("geçersiz"); }
            ver tamam(değer(t));
        }
    }
}
işlev bildir(x: seçimlik<tam32>) {
    eşleş oku(x) {
        hata(m) => { yazdir_metin(m); }
        tamam(kayıt) => {
            eşleş kayıt {
                hiç => { yazdir_metin("eksik"); }
                değer(t) => { yazdir_tam(t); }
            }
        }
    }
}
işlev main() -> tam32 {
    bildir(hiç);
    bildir(değer(-274));
    bildir(değer(0));
    ver 0;
}
```
```cikti
eksik
geçersiz
0
```

`hiç` tek başına öğe tipini söylemez. Burada `bildir` imzası tipi
belirliyor. Tür belirsiz kalırsa yerel bağa açık tip yaz.
Kaynak sahipliğini taşırken Rust'taki kapsam sonu temizliğine güvenme.
[Tek kullanımlık değerler](05-tekkez.md) dersinde her dönüş yolunda
kaynağı nasıl teslim edeceğini görebilirsin.

## Alıştırma 1

−273 değerini de dene. `<` yerine `<=` yazarsan hangi geçerli kaydı kaybedersin?

[Çözümü aç](cozumler.md#ders-21-1)

## Alıştırma 2

Boş ölçümü önce yerel bir ada bağla. Türü nasıl belirtirsin?

[Çözümü aç](cozumler.md#ders-21-2)

## Alıştırma 3

İçteki seçeneği kaldır. Eksik ölçümle sınır dışı ölçümü iki farklı hata olarak bildir.

[Çözümü aç](cozumler.md#ders-21-3)

[Sonraki bölüm · Çekirdekte KEMGU](22-cekirdek.md)
