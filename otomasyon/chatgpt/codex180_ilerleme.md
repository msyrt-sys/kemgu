# Dalga 180 ilerlemesi

Taban `93a415e7c`, yerel ARM64, 29 Aralık 2026, başlangıç 19.27 (TSİ).
Paylaşımlı koşum eki gereği en çok iki yapım işi kullanıldı. Seçicinin ön denetimi
`python3 -B tools/kapi/kapi_secici.py --taban 93a415e7c` ile yapıldı.
`stdlib/` eşlenmediği için seçimin `test_tumu` olduğu bölümlerde
`make test_secili` başlatılmadı. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. **19.33 · Eşlem ve tablo.** 23 örnek. Tabanla aynı çıktıda 1–6 ve 8 numaralı
   sayaç sınırları kırmızı, onarımla yeşil. Yok araması 65,72 → 42,81 ns,
   128 çakışan kovada güncelleme 148,11 → 84,53 ns. Tek kovada güncelleme
   yavaşladı. Seçici tam takım dedi. Geçen kapılar (0 atlama) `calistir_hiz180`,
   `calistir_hiz175` (17 modül), `calistir_hiz172` (22 iş), `calistir_stdlib_check`,
   `calistir_stdlib_ithal` (30/30), `calistir_chatgpt_kopru` (322).
