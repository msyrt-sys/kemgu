# Dalga 238 · yerel ilerleme

Başlangıç 30.12.2026 14.30 TSİ. Görev 0df95e220, sürücü tabanı 10cf87887.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok. Yeni yollar
için seçicinin ilk önerisi test_tumu olduğundan otomatik yürütme yerine bölüm
kapılarını kullandım. Tek QEMU, make -j1 veya -j2, sinirli.sh. Ağdan kurulum yok.

- [x] 14.38 · 1. Ölçüm. Taban qtest 6/6 ve dogrula.sh 14/14. KEMGU ve yerel
  Linux 6.8.0-139-generic için 4 × 6 × 3 pencere, her açılışta yeni 4 MiB imaj.
  İlk sayaç denemesinde sıfırlama eksikliği 12 yerine 24 işaretle reddedildi.
  AHCI örneğinin NVMe sonuç yazısı yalnız ölçüm kopyasında ayrıldı.
  Microvm için mevcut kanal 0 kalibrasyonu kullanıldı.
- [x] 14.41 · 2. Hazırlama. 14 mevcut test ve yeni sınır testi yeşil.
  Üç TCG tekrarı. 4 KiB AHCI okuma 11.565 → 10.326, 64 KiB NVMe yazma
  84.577 → 79.023 bekleme dışı komut. DBC ofseti ve NLB bozmaları rc 2 ve 1.
  Eski modelin 8 KiB sınırı PRP bozmasını görmedi. 64 KiB sınamasında kısa
  tahsis panik verdi, son girdiyi yazmama rc 4 verdi.
