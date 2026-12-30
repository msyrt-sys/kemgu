# Dalga 253 ilerleme

30 Aralık, TSİ. Taban h0/k120 (973a9b0c1), görev c2a5206bd. Paylaşımlı koşumda tek QEMU, seri make. Seçici tam takıma genişlediğinde yalnız görev kapıları koşulur. Tüm deneylerde geçici ürünler build altında.

- [x] 19.19–19.23 · 1 · İki hedefte 21 boy × 7 pencere aynı girdilerle iki kez ölçüldü. Her boyda ilk kopya işaretini kaldırınca 126/147 ile kırmızı. İlk ARM denemesinde sayaç 0, konuk başlangıcında üretim gibi CPACR_EL1.FPEN açıldı. Seçici test_tumu önerdi, koşulmadı.
- [x] 19.27 · 2 · RAM kopya/taşıma, dolgu ve metin eşitliği. Kuyruk, geri sözcük, dolgu kuyruğu ve NUL dalı bozmaları kopya/geri/dolgu/nul ile kırmızı. calistir_bm_x86_kabuk_tahliye 150 tur, 4 tahliye, öbek artışı 0. Seçim tam takım.
- [x] 19.28 · 3 · Sayfa kopyası 1923→1731, UEFI 523 değişmedi, PD/PT 1811→1061, alan 9895→3403. PT, PDPT, PD, PML4 son girdileri, U/S ve UEFI sayacı için 6 bozma kırmızı. calistir_kem_os_x86 29 kanıt yeşil. Seçim tam takım.
- [x] 19.30 · 4 · RDI bağlı çıktı ile AP 54→50, BSP sarmalı 13→11 komut. LAPIC int 48 ve CPL0 AP deneyi. R10/R11, RBP, R11, x87 ve DF bozmaları ap giris/ap donus/kesme/fp/kesme ile kırmızı. calistir_kem_os_x86 yeşil. Seçim tam takım.
- [x] 19.31 · 5 · 200000 turda 4096 hiza çifti ve her iki örtüşme yönü geçti. İki sayfa sınırı ayrı ayrı bozulunca çıkış 0 ama çıktı boş, kapı kırmızı. Üç bekçi (kopya, taşıma, dolgu), fark ve 199999 tur ayrı ayrı yakalandı. Seçim tam takım.
- [x] 19.33 · 6 · calistir_x86ilkel253 6,41 sn, 12 bütçe ve iki yazmaç bozması. Commit sonrası 1280 canlı harita satırı, kapsam ve taşınabilir tarif denetimi yeşil. Seçim test_tumu, çalıştırılmadı.
- [x] 19.34 · Ek 2 · 1 MiB eşit/son fark/geri 1968679/1968653/360463. Sayfa seçimi, ilk NUL sırası, sıfır maskesi, geri sözcük bozulduğunda dört kırmızı. Kapı 6,83 sn yeşil, seçim tam takım.
- [x] 19.35 · Ek 3 · Aynı üç ölçüm 1445174/1445150/311311. NUL sonrası 1 ve yüksek bit örneği dahil. Dört bozma yine kırmızı, güncel tavanlarla kapı 6,06 sn. Seçim tam takım.
