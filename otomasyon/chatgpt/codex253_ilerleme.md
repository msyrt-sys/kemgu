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

## Son üretim koduyla kapılar

Komutlar seri `make -j1` ile çalıştı. Sürücü alt yapımındaki kapılarda `-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı. Bölüm sonlarında `python3 -B tools/kapi/kapi_secici.py --taban c2a5206bd` ile yalnız seçim yapıldı. `make test_secili` tam takımı başlatacağı için paralel koşum ekine göre çağrılmadı.

- [x] 19.37 · `calistir_surec242` 99 sn. ARM64 süreç/büyük/çağrı/boru 1407914/1747112/296105/326054, x86_64 395176/643283/107020/317256. Her hedefte 12 sayaç bozması. Kabukta 10000 dizi, 177858 bayt. Sekiz atlama metninin dördü ARM önkoşulunun RAM ≤ 1 GiB için üst bellek atlaması, dördü başarılı bir konuk denemesindeki iç sayaç. İki süreç ölçümü de tamamlandı.
- [x] 19.37 · `calistir_bm_x86_donanim` 38 sn. GPT ve MBR altında PCI, USB, ACPI, MADT, CPU, GOP ve bellek. İki fsck sonucu 0.
- [x] 19.40 · `calistir_bm_x86_kabuk_tahliye` 162 sn. 150 tur, 4 tahliye, 44772 boş çerçeve, kabuk öbeği 2197696 → 2197696 bayt, süreç artışı 0.
- [x] 19.45 · `calistir_chatgpt_kopru` 70 sn. Kart ve 323 test geçti.
- [x] 19.47 · `calistir_bm_x86_disk` 429 sn, make çıkışı 0. GPT ve MBR, 21 güç kesintisi, SATA/NVMe/USB üzerinde ayrı ayrı 64 MiB ve temiz fsck. Bu sonuç kaydedildikten sonra geçici sarmalın son satırı okunurken dosyayı değiştirdiğim için dış kabuk 2 döndü. Sarmalın güncel sürümü `bash -n` ve sonraki kapıdan geçti.
- [x] 19.48 · Son ölçümde iki mimarinin 294 hücresi hem taban hem son tablolarıyla birebir aynı. BSP int 128 dönüşü, FP kurulumu 192→81 ve kayıt boşaltma 131→67, ARM64 sayfa sıfırlama 903→903. `calistir_x86ilkel253` 11,07 sn. 12 derlenen kod bozması, 15 komut tavanı ve iki yazmaç bozması beklendiği gibi reddedildi. Seçici tam takımı önerdi, çalıştırılmadı.

VARSAYIM — Karşılaştırma çekirdeğin NUL sonlandırmalı metin eşitliğidir. Ek turlarda 1 MiB ölçümündeki en yüksek üç komut sayısı seçildi. Ortak öbeğe dokunmadan x86_64 çağrı noktaları değiştirildi. Kök veya belgeler altında yeni belge bulunmadığı için belge envanterine yalnız zorunlu başlık eklendi.

## Kapanış

- [x] 19.48 · `calistir_sabotaj158` 2 sn. 1139 kayıt, 410 çözülemeyen kayıt, 0 hata. Bu dalganın 12 derlenen bozması kendi kapısında çalışır. Geniş takım için süre ve yaş kaydı yok.
- [x] 19.48 · `calistir_kapi_kayit` 3 sn, 1280 canlı satır, 1058 kapı. `calistir_kapi178` 5 sn, 10 sınama ve 4 bozma. `calistir_kapi_kapsam` 1 sn, 631/631. `calistir_tarif_tasinabilir` 221 dosya, 1 sn altında.
- [x] 19.49 · İlk `calistir_uretilenler` ve `lint` yüzey haritasındaki eski kapı sayısını yakaladı. `make -j1 uretilenler_yenile` yalnız bu sayıyı 479→480 değiştirdi. Sonrasında `calistir_uretilenler` 5 sn, 65 güncel dosya. `calistir_belge_baglari` 1 sn, 160 belge. `lint` 8 sn, uyarı yok.

Altı bölüm ve iki ek tur tamamlandı. Görevin 13 kapısı ve köprü geçti. Yeni C253 kusuru yok. Son seçimde MMU ve süreç dosyaları için ek kurallar var, birincil eşleşme yok. Seçicinin tam takım yedeği korundu. Paylaşımlı koşum kuralı gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı. Yalnız yerel commit atıldı.
