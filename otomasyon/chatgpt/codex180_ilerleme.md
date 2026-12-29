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

2. **19.46 · Özet ve akış.** 23 boyda altı işlev. Tabanla 9–12 kırmızı,
   onarımla yeşil. SHA-256 sözcük yazımını yanlış kaynakla değiştirince boş
   mesaj vektörü kırmızı, geri alınca yeşil. Seçici tam takım dedi. Geçenler
   (0 atlama) `calistir_hiz180`, `calistir_ct_bariyer` (38 + 33 nokta, kontrol 10),
   `calistir_kripto_kosum` (8/8 ve KGH1), `calistir_stdlib_check`,
   `calistir_stdlib_ithal`, x86_64 QEMU'da `calistir_dalga37_kripto`
   (43 + 33 + 1000 vektör, 0 sapma), `calistir_dalga36_rastgele` (iki kip).
   Yerel önbellekteki blake3 1.0.11 ile `tests/stdlib/kahin.py eslem tablo kripto`
   her grupta 2004 girdiyle düz ve ASan+tahliye kiplerinde geçti.

3. **19.47 · Matris.** 24 tam eşitlik ve iki panik örneği. Sekizli bloğun
   son sütununda taşma ve hatalı biçim beklenen nedenlerle reddedildi.
   Tabanla okuma sayacı 15 kırmızı (3072), yeni sürüm yeşil (2304).
   513 × 513 işlemde 62,92 → 47,91 ms. Seçici tam takım dedi.
   `calistir_hiz180`, `calistir_stdlib_check`, `calistir_hiz175` geçti, atlama yok.
   `tests/stdlib/kahin.py matris` her iki kipte 2004 girdide geçti.
