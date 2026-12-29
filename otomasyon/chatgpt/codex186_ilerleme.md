# Dalga 186 · yerel ilerleme

Taban `7ce4aa100` (paket 117 üzerine görev). 29 Aralık 2026, TSİ.
Paylaşımlı koşumda tam, geniş ve dayanıklılık takımları çalıştırılmadı.

## 1. Ölçüm

21.45–21.56. KVM açılışı ve dokuz çift ölçüm geçti. İlk tabloda en büyük
farklar oluştur/sil, iki sıcak okuma, listeleme ve TCP aktarımında.
Linux konak. İlk sunucu denemesinde süreli recv tek parça dönmedi.
Tam boyu döngüyle toplayıp bütün baytları denetledim. TCP_NODELAY ile
Linux'ta gecikmeli ACK kaynaklı yaklaşık 40 ms bekleme ayrıldı.

`make -j1 test_secili TABAN=7ce4aa100` altı hedef seçti. ARM şemsiyesi
ve belge kontrollerinden sonra üç konuk kaynağı kök grafında görünmedi.
Birleştirilen girdileri .kem.in şablonlarına taşıdım. Kayıt, üretilenler
(65 güncel) ve seçici tekrar geçti. Beş düşük RAM açılışında üst bellek
alt deneyi atlandı. İlk ölçümde süre kabul eşiği kullanılmadı.
