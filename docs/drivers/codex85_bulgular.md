# Kurulum ve kılavuz bulguları

## Derleyici

Yeniden üretilebilen bir derleyici kusuru görülmedi. C85 kaydı yok.

## Kabul sınırları

- Linux ARM64 tohumundan temiz derleme ölçüldü. Linux x86_64 ve MSYS2
  için yerel koşum bu makinede doğrulanmadı. x86_64 konuğu QEMU'da sınandı.
- H6 için fiziksel doğrulama bekliyor. G6 yönergesi ve seri kayıt
  denetleyicisi hazır. Değişken işlemci ve bellek yüzdelerinin tam
  görüntü karşılaştırması yalnız QMP ile canlı koşumda yapılır.
- Otomatik bağlantı denetimi depo içindeki dosya ve çapaları kapsar.
  Harici sunuculara istek göndermez. Tarihsel örnekler envanterde ayrıdır.

## 1.0 sonrası

Arşivde kalan eski derleyici ve dağıtım yönergeleri yalnız tarihçe
içindir. Harici sitelerin erişilebilirliği yerel kabul kapsamının dışında.

## Önerilen LOOP metni

H8 için kurulum tarifini temiz klonda, kabuk oturumlarını ve program
örneklerini QEMU'da doğrula. Belge envanterini ve kaynak bağlantılarını
aynı değişiklikte denetle. H6 için imzalı q35 açılışındaki 1920×1080
masaüstü turunu fiziksel seri kayıtla ayrıca karşılaştır.
