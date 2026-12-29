# Dalga 148 · Okur denemesi

29 Aralık 2026, AArch64, +03. Taban ve görev 68fae3fc. Yerel dal `codex/dalga148`.
Başlangıç 04.17. Konak derleyicileri hazırdı. `make -j2 -o selfhost/konak.kem build/kdl_runtime.o` ile çalışma zamanı nesnesini kurdum. Önce eski ilk ders geçti (2 koşum, 1 ret). Derleme öncesi MemAvailable eşiği 10 GiB.

## A · 04.21

- C145-001…010 için beş derste sekiz çalışan örnek ve iki P046 reddi ekledim. 01, 02, 06, 09 ve 16 için `tools/belge/ornek_denetle.py` 22 koşum ve 4 ret bildirdi. On altıncı dersin iki kutusunu ayrıca beş gerçek çağrıyla sınadım.
- Başta 54 iş bağlantısı var. `calistir_belge_baglari` geçti. Olmayan çapa reddedildi.
- Geçici kopyalarda koltuk çıkarma, metne katılan sayı, olumsuzlama, alan değeri, kesit boyu, bayt maskesi, argüman sayısı ve açılamayan dosya sonucu değiştirildi. Sekizi de derlendi ve çıktı karşılaştırması sekizini de reddetti. Asılları geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban 68fae3fc` önizlemesi `calistir_bm_x86_belge15` seçti. QEMU yasağı nedeniyle `test_secili` yerine ilgili konak kapıları kullanıldı. Kitap kapısının üretim önkoşulu son yenilemeye kaldı.
