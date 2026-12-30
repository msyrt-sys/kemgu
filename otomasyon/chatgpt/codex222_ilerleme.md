# Dalga 222 · H8 araçları

Başlangıç 30.12.2026 09.23 TSİ. Taban 644a6c0e1, görev 8a799cd6b.
Paralel koşum eki uyarınca yalnız bölüm ve kapanış kapıları. Tam takım ve geniş takımlar entegrasyona ait.

- [x] 1 · 09.26 · Etkin belge önceliği, artımlı düzenleme kuyruğu, tamamlama sağlayıcısı ve sürüm önbelleği. 10.000 satırda en az 25,159 → 15,002 ms açılış, 12,383 → 7,849 ms beş tuş, 1,636 → 0,066 ms yineleme. İlk tamamlama 1,873 → 2,117 ms. Üç ayrı bozma (öncelik, kuyruk, önbellek) rc=1. calistir_arac222, calistir_lsp168 (0 B/adım), lsp153 ve lsp160 Node sınamaları (11/11) geçti. VSIX en son üretilecek.
- [x] 2 · 09.29 · 5.718 izlenen kaynak, 2.236 biçim değişikliği. 3.432 başarılı LLVM çıktısı bayt bayt eşit (1.434 değişen), 2.286 ret iki kez rc=1. İkinci biçimde fark yok. build/ altındaki kopyalar, tek işçi, yaklaşık 100 sn. Üç birim sınaması geçti. Yorum, boş satır, girinti, ikinci tur ve LLVM sabiti bozmalarının beşi de reddedildi.
- [x] 3 · 09.30 · KEMGU belirteç tablosundan keşif ve KEMGU çağrı gövdesi, bekle ile ilk fark. Konak derleme, süreç başına saat ve zaman aşımı sağlıyor. dene_test.py 3/3. Beş koşumda yorum, ham dizge, iç modül ve yanlış önek dışarıda. Son baytı eksiltme (3, 195, -1) ve tam32 256 iki hata verdi. Boş liste, parametre ve geçersiz dönüş ayrı ayrı reddedildi.
- [x] 4 · 09.32 · Yerel proje, ekle, derle, dene. Üç paketli örneğin yaprağında 42 → 43 hem program çıktısını değiştirdi hem sınamayı düşürdü. Bozuk kaynak, eksik klasör, adres, yinelenen alan, ad uyuşmazlığı, dolaylı döngü reddedildi. Döngülü ekleme bildirimi değiştirmedi. paket_test.py ve dene_test.py 6/6.
- [x] 5 · 09.34 · Derleyici tablosu ile --token, TextMate ve parçalar 46/46. Renk, sözcük sınırı, eksik parça ve boş gövde bozmaları reddedildi. Gerçek sunucunun 17 eksiği C222-001. Mevcut gramer tam olduğu için korunuyor. kapi.py ve soz.py geçti.
- [x] 6 · 09.34 · belgeler/araclar.txt tek sayfa. kilavuz.py 11/11 komut, çalıştırılan örnek 42, dene_sayi geçti. hesap::yok() bozması derleme adımında reddedildi. Okur dizini izin dışında olduğu için bağımsız düz metin kılavuz.
