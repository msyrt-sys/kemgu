# Dalga 253 ilerleme

30 Aralık, TSİ. Taban h0/k120 (973a9b0c1), görev c2a5206bd. Paylaşımlı koşumda tek QEMU, seri make. Seçici tam takıma genişlediğinde yalnız görev kapıları koşulur. Tüm deneylerde geçici ürünler build altında.

- [x] 19.19–19.23 · 1 · İki hedefte 21 boy × 7 pencere aynı girdilerle iki kez ölçüldü. Her boyda ilk kopya işaretini kaldırınca 126/147 ile kırmızı. İlk ARM denemesinde sayaç 0, konuk başlangıcında üretim gibi CPACR_EL1.FPEN açıldı. Seçici test_tumu önerdi, koşulmadı.
- [x] 19.27 · 2 · RAM kopya/taşıma, dolgu ve metin eşitliği. Kuyruk, geri sözcük, dolgu kuyruğu ve NUL dalı bozmaları kopya/geri/dolgu/nul ile kırmızı. calistir_bm_x86_kabuk_tahliye 150 tur, 4 tahliye, öbek artışı 0. Seçim tam takım.
