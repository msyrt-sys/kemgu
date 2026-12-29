# Dalga 170 · H1.6

Taban 216591b38, codex/dalga170. 29 Aralık, başlangıç 16.49 (TSİ).
Yalnız yerel, -j1 veya -j2, en çok iki QEMU. Paralel koşum eki uyarınca
takımlar entegrasyona bırakıldı. Seçici yalnız listeleme kipinde denetlendi.
İlk envanter dosyası için bile tek seçim yasaklı tam takımdı.

1. Taban ARM açılışı ve SUREC_TEKRAR=1 ile x86 arka + iş denetimi
   geçti. TCG öncelik dilimleri 100/100 ve 40/160. Envanterde 509
   kayıt var. Saat okumaları başlangıç ve raporlamayı da içeriyor.
2. PID ile sonlandırılan hesaplar sürekli. Doğal dönüş ve süre ölçümü
   aynı kaldı. Öncelik işi aynı işlemciye bağlanıyor. 16.58 itibarıyla
   iki hızda arka + iş, V1 (birer tur), ps/top ve ARM103 geçti.
   Normal TCG'de 100/100 ve 40/160 dağılımı korundu.
