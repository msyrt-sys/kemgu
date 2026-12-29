# Dalga 159 · H1.3 ve H1.4

Taban `518438db0`, ARM64 Linux, 29 Aralık 2026. Tohumun ürettiği IR
hazır ikilinin IR dosyasıyla aynı (`cmp`). Son paralel koşum eki gereği
tam takım ve QEMU yok. Her bölümde önce
`python3 -B tools/kapi/kapi_secici.py --taban 518438db0` ile seçime bakıldı.
`test_tumu` seçildiğinde `make test_secili` de aynı takımı çalıştıracağından
yalnız bölüm kapıları koşuldu.

1. [Ölçüm](../../docs/drivers/codex159_olcum.tsv) · 80 ayrı ret, 80 düzeltme
   ile başarılı `--llvm`. İlk ileti 16 evet, 19 kısmen, 45 hayır.
   53 sözcükleyici veya ayrıştırıcı önerisi hedeflendi. 11 örnekte yalnız
   tip tanısı var. Tabloda satır sonu `\n`, dökümde kod, satır ve bayt
   sütunu iki noktayla ayrılır. Seçici ölçüm dosyası için tam takım seçti.
