# Dalga 222 · H8 araçları

Başlangıç 30.12.2026 09.23 TSİ. Taban 644a6c0e1, görev 8a799cd6b.
Paralel koşum eki uyarınca yalnız bölüm ve kapanış kapıları. Tam takım ve geniş takımlar entegrasyona ait.

- [x] 1 · 09.26 · Etkin belge önceliği, artımlı düzenleme kuyruğu, tamamlama sağlayıcısı ve sürüm önbelleği. 10.000 satırda en az 25,159 → 15,002 ms açılış, 12,383 → 7,849 ms beş tuş, 1,636 → 0,066 ms yineleme. İlk tamamlama 1,873 → 2,117 ms. Üç ayrı bozma (öncelik, kuyruk, önbellek) rc=1. calistir_arac222, calistir_lsp168 (0 B/adım), lsp153 ve lsp160 Node sınamaları (11/11) geçti. VSIX en son üretilecek.
- [x] 2 · 09.29 · 5.718 izlenen kaynak, 2.236 biçim değişikliği. 3.432 başarılı LLVM çıktısı bayt bayt eşit (1.434 değişen), 2.286 ret iki kez rc=1. İkinci biçimde fark yok. build/ altındaki kopyalar, tek işçi, yaklaşık 100 sn. Üç birim sınaması geçti. Yorum, boş satır, girinti, ikinci tur ve LLVM sabiti bozmalarının beşi de reddedildi.
