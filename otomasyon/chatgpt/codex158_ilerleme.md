# Dalga 158 · yerel ilerleme

Taban 2d5dcf25a, başlangıç 29.12.2026 08.09 TSİ. Tekil ölçümler için make -j1, QEMU tek tek. Tam takım, geniş takım ve dayanıklılık takımı başlatılmadı.

1. İlk taramada 469 kayıt çıktı. 127'nin üretilen işlev gövdesi iki tüketici için aynı yordamdan geliyor. Üretilen TSV kapanışta ayrı commit'e giriyor.
2. İlk statik denetimde 17 hata çıktı. Eski kodu sıfır kez gören 16 kalıp ve birden çok gören bir kalıp. Dört dinamik kayıt gerekçeli. Seçici önizlemesi test_tumu döndürdü, paralel koşum kuralı gereği çalıştırılmadı.
