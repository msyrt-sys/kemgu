# Çay ocağı için on iki küçük program

[On bölümdeki](README.md) fikirleri şimdi kendi girdilerinle dene.
Bağlantıyı izleyip kaynağı aç. Dosyaları yerinde bırak, ortak
[girdi modülü](../../ornekler/kilavuz/giris.kem) aynı dizinde durmalı.
Depo kökünde önce `make build/kemgu build/kdl_runtime.o` çalıştır.
İlk örnek için `build/kemgu --llvm ornekler/kilavuz/tepsi.kem > build/tepsi.ll`,
ardından `clang build/tepsi.ll build/kdl_runtime.o -pthread -lm -o build/tepsi`
komutunu kullan. `build/tepsi 17` ekrana 4 yazar. Öteki örneklerde
dosya adını ve girdiyi değiştir.

## Beklentiler

Her program tek bir argüman alır. Boş girdi ve satır sonu kabul edilmez. Boşlukları korumak için
kabuğun tek tırnaklarını kullan. Örneğin tabela programına `' izmir '`
ver. Ekrana her seferinde tek satır yazılır. Sağdaki iki sütunda
program hatayı bildirir ve 1 ile çıkar. Başarı kodu sıfırdır.

| Kaynak | Ne bulur? | Girdi | Çıktı | Hatalı girdi | İleti |
|---|---|---|---|---|---|
| [tepsi](../../ornekler/kilavuz/tepsi.kem) | Beşlik tepsi sayısı | `'17'` | `4` | `'-1'` | `geçersiz` |
| [saat](../../ornekler/kilavuz/saat.kem) | Gece yarısından beri geçen dakikanın saat karşılığı | `'485'` | `08:05` | `'1440'` | `geçersiz` |
| [kasa](../../ornekler/kilavuz/kasa.kem) | Altı liralık satış veya iade tutarı | `'-3'` | `-18` | `'3'` | `geçersiz` |
| [pay](../../ornekler/kilavuz/pay.kem) | 120 liranın eşit tam sayı payı | `'8'` | `15` | `'7'` | `kalan var` |
| [fis](../../ornekler/kilavuz/fis.kem) | Teslim fişi numarası | `'0032'` | `F-32` | `'X'` | `geçersiz` |
| [kuyruk](../../ornekler/kilavuz/kuyruk.kem) | Sıradaki son dolu ad | `'Ada, Ece, '` | `Ece` | `',,'` | `geçersiz` |
| [teklif](../../ornekler/kilavuz/teklif.kem) | En ucuz pozitif teklif | `'18,7,11'` | `7` | `'8,0'` | `geçersiz` |
| [mutfak](../../ornekler/kilavuz/mutfak.kem) | Ayrı görevde sekiz bardaklık demlik sayısı | `'17'` | `3` | `'çok'` | `geçersiz` |
| [duyuru](../../ornekler/kilavuz/duyuru.kem) | Bayt sayısıyla birlikte bildirim | `'çay'` | `4:çay` | `'1234567890'` | `geçersiz` |
| [raf](../../ornekler/kilavuz/raf.kem) | Beş gözden boş kalanların sayısı | `'0,4'` | `3` | `'2,2'` | `çift kayıt` |
| [stok](../../ornekler/kilavuz/stok.kem) | Ekleme ve almalar sonunda bardak sayısı | `'++-+'` | `2` | `'-+'` | `stok bitti` |
| [tabela](../../ornekler/kilavuz/tabela.kem) | Türkçe büyük harfli ad | `' izmir '` | `İZMİR` | `'   '` | `geçersiz` |

## Girdinin sınırları

- Miktar bir ile altı ASCII rakamından oluşur. Başta sıfır olabilir.
  Saat için son dakika 1439. Kasada miktar pozitif ve başında satış
  için artı, iade için eksi var. Sıfır numaralı fiş iptal edilir.
- Kuyruk boş adları atlar. Teklif ve raf virgülle ayrılan her alanı
  sayı olarak ister. Raf gözleri 0 ile 4 arasındadır.
- Duyuru tek satırlık 1–9 baytlık metin içindir. Programın yazdığı
  son satır sonu taşıma sırasında çıkarılır. Dokuzuncu bölümdeki
  okuyucu başlığı çıkarınca ilk girdi geri gelmeli.
- Stok sıfırdan başlar, artı ekler, eksi alır. Sonradan gelen bir
  bardak önceki açığı kapatamaz. Tabela kenar boşluklarını kırpar,
  boş ad kabul etmez.

Bir masada 16 bardak istendiğini düşün. Tepsi ve mutfak örneklerinin
farklı sonuç vermesi gerekir. İkisi de yukarı yuvarlar ama taşıdıkları
miktarlar farklıdır.
