# Dalga 128 · 28 Aralık 2026

Taban 850f61fb, ARM64. Deneyler build/oneri altında, systemd kullanıcı kapsamı
2 GiB, çekirdek dökümü kapalı. Başlangıç 19.37 TSİ. Tam takım ve QEMU yok.

- A1 · P128_01. Tabanı geri koyunca 9 geçişte iki çağrı clang'da kırmızı.
  Kopyada 8 ve 9 geçti. Adaş tipte 8 geçişin ikinci tanısı kalktı.
- A2 · P128_02. Yıldızlı 16/17/34 bağlantı geçti. Karşılıklı iki yıldız sonlandı. Seçili çevrim ayrıca B6 kapsamına alındı.
- A3 · P128_03. 34 işlevli çevrimde eski sessiz dönüş kabul, yeni yol RT005. 33 işlevli çevrim RT003 kaldı.
