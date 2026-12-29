# Dalga 128 · 28 Aralık 2026

Taban 850f61fb, ARM64. Deneyler build/oneri altında, systemd kullanıcı kapsamı
2 GiB, çekirdek dökümü kapalı. Başlangıç 19.37 TSİ. Tam takım ve QEMU yok.

- A1 · P128_01. Tabanı geri koyunca 9 geçişte iki çağrı clang'da kırmızı.
  Kopyada 8 ve 9 geçti. Adaş tipte 8 geçişin ikinci tanısı kalktı.
- A2 · P128_02. Yıldızlı 16/17/34 bağlantı geçti. Karşılıklı iki yıldız sonlandı. Seçili çevrim ayrıca B6 kapsamına alındı.
- A3 · P128_03. 34 işlevli çevrimde eski sessiz dönüş kabul, yeni yol RT005. 33 işlevli çevrim RT003 kaldı.
- A4 · P128_04. 20.000 kat, iki yığın ve iki kipte sekiz sinyal 11 yerine
  sekiz P072. Fazladan 127 kat kabul ve 128 ret. Linux'ta 1 MiB taklidi.
- A · make -j2 test_secili TABAN=850f61fb dönüş 0. Beş hedef seçildi.
  Belge bağları, belge kapısı, kayıt (933) ve seçici geçti. Görev QEMU'yu
  yasakladığından PATH'e QEMU eklenmedi. calistir_bm_x86_belge15 açıkça
  ATLANDI. Üretilen 65 dosya güncel.
