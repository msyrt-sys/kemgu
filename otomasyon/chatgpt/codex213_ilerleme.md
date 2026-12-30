# Dalga 213 · yerel koşum

30 Aralık 2026, başlangıç 04.35 TSİ. Taban h0/k118-onar (68fde2000),
görev 895e7495d. Paralel ek geçerli. Tam, geniş, dayanıklılık yok.
Seçici önce yalnız listelenir. Kendi kapıları ve ortak denetimler seri.

- [x] 1 · 04.41. 207 sayacı ve 210 newc yöntemi. Yerel 6.8.0-139
  bzImage kopyası build/d213 içinde. 16 MiB iki yön, 16 yankı ve
  1000 kısa bağ. VirtIO PC önce 53,5669 / 10,4882, E1000 önce
  53,5377 / 10,3394, Linux VirtIO 4,0991 / 9,2618 komut/bayt.
  Üçü aynı SHA-256. Harita öncesi seçici test_tumu dedi, çalıştırılmadı.
- [x] 2 · 04.43. E1000 zaten DD bitene kadar tarayıp bir RDT yazıyor.
  VirtIO yeni tamamlanmaları aynı kredi içinde topluyor. 512 KiB
  QEMU turunda 784 RX, sıfır düşme, NO_NOTIFY ile 66 yerine 0 RX zili.
  Üretim gövdesi modelde geçti. Erken bitiş, eksik bariyer, koşulsuz
  zil ve fazla kredi bozmaları sırasıyla 31, 32, 33, 34 döndü.
  Linux E1000 ek denemesinde eth0 için SIOCSIFADDR başarısız.

- [x] 3 · Codex kotası bitti. Kalanı Claude tamamladı: sınama kopyası çekirdek
  adını taşıdığı için reddediliyordu, adı değişti. 1.000.000 eşlik, kayıplı
  tel, 16 MiB ölçümü ve kapı tamam. Sonuçlar
  [bulgularda](../../docs/drivers/codex213_bulgular.md).
