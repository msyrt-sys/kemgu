# Dalga 267 · H7 sürücü konak süresi

31 Aralık 2026, İstanbul. Başlangıç 00.03. Dal `codex/dalga267`, görev 88267896b, taban `h0/k121` (0cb08bb52).
Son paralel koşum eki geçerli. Seçimi `python3 -B tools/kapi/kapi_secici.py --taban h0/k121` ile önizledim. Yalnız görev ve kapanış kapılarını çalıştırdım. Tam, geniş ve dayanıklılık takımları çalışmadı. Makine sınırı nedeniyle en çok iki make işçisi, aynı anda tek QEMU kullandım.

- [x] 1. Süre ve işlemci. 00.04’te başlayan `make -k -j1 calistir_surucu_konak` 702.08 sn, 00.15’te başlayan `-j2` 449.10 sn. Her ikisi de 77/77 tarif, çıkış 0. Alt hedefler [taban tablosunda](../../docs/drivers/codex267_once.tsv). En uzun üç seri iş Araç 222, dil kuralı 134 ve Paket 263.
- [x] 2. 00.27–00.29. İlk denemede henüz oluşturulmamış 267 dosyasının erken yüklenmesi make’i durdurdu. Bağlantıyı sonraki adıma taşıdım. İki işçiyle ayrı ayrı Araç 222 59,29 sn, Lig 215 24,88 sn, hedef131-kanit 9,26 sn, Kesirli 132 14,06 sn. Tümü geçti. Dört parçada 1.448 + 1.448 + 1.447 + 1.447 girdi ve sıfır fark, altı grupta 35 bozma, uzun ve ASan kipleri korundu. Bir parça silme, 2.048’i 2.047 yapma ve ASan’ı uzun koşuyla değiştirme kopyada kırmızı. İlk iki seçim harita kaydı öncesi tam takıma genişledi, çalıştırılmadı.
