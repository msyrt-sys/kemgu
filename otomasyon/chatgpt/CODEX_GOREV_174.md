# CODEX GÖREVİ 174 — Disk, süreç başlatma ve çerçeve ayırma: kanıtlı hız onarımları

**1.0 ölçütü: H6** (hız, projenin üç kurucu ilkesinden biri).

**Neden:** Gemini'nin kod incelemesi (`~/kemgu_benim/hiz_os/gemini29.md`, yalnız okunur; dil `tahmin` dediği yerde ölçülmemiştir) büyük yavaşlıklar gösterdi. Claude 2, 4 ve 5 numaralı bulguları koddan doğruladı. Bu dalga 1 (süreç kısmı), 3, 4, 5, 6, 15, 16, 17, 18 numaralıları alır. Masaüstü ve ağ bulguları başka dalganındır; onlara dokunma.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga174` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma. Gerçek diske yazma yok; yalnız `build/` altındaki imajlar.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**KAPSAM:** `drivers/nvme`, `drivers/ahci`, `drivers/usb/depo.kem`, `drivers/blok`, `drivers/fs`, `drivers/elf`, `drivers/bellek`, `runtime/kem_virtio_blk.kem`, `runtime/kem_elf.kem`, `runtime/mimari/**` (yalnız blok, dosya okuma, süreç başlatma, çerçeve ayırma, açılış beklemeleri), `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/174-*.mk`, `docs/drivers/codex174*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/174-*.tsv`, üretilen haritalar.

Her madde için sıra: (1) bulgu güncel kodda doğru mu, (2) sayaçla ÖNCE ölç (istek sayısı, okunan sektör, sıfırlanan bayt, konuk komut sayısı, tamamlanma gecikmesi), (3) en dar onarım, (4) SONRA ölç, (5) davranış ve hata yolu kapıları, (6) onarımı geri alınca ölçüm kapısı kırmızı. Kazancı ölçülemeyen değişikliği geri al ve öyle yaz.

1. NVMe/AHCI/USB yoklaması: sabit 1000 µs yerine kısa başlayıp artan bekleme. Zaman aşımı TOPLAM süreyle sayılsın (tur sayısıyla değil); aygıt hiç yanıt vermezse eski toplam süre korunur. Sıfırlama ve hazır bekleme yollarını (şartnamenin en az süreleri) ayrı değerlendir.
2. VirtIO-blk çok sektörlü istek; aygıt sınırlarına uy, uzun isteği böl, kısmi hata doğru raporlansın.
3. FAT okuma: açık dosyada küme imleci; yazma, kısaltma, yeniden adlandırma ve silme imleci geçersiz kılar. Zincirde döngü denetimi korunur.
4. ARM64 NVMe DMA okumasında döngü içi bariyer: hangi sıralamayı koruduğunu yaz, tek bariyerin yeterliliğini gerekçelendir. QEMU zayıf sıralamayı göstermez; bunu açıkça söyle.
5. x86_64 süreç başlatma: 14 MiB peşin sıfırlama. Önce güvenli küçük adım (sıfırlamayı sözcük/`rep stosq` ile yap). İstemli sayfalama büyük iştir: yalnız tasarımını, riskini ve beklenen kazancını yaz.
6. Çerçeve ayırıcı: baştan bit bit tarama yerine ipucu ve sözcük atlama. İki kez verilen ya da kaybolan çerçeveyi arayan model sınaması.
7. Blok önbelleği arama ve sıralı okumada önden getirme: yazma sırası, boşaltma ve kesinti (`kesinti93`) garantileri aynen kalır.
8. Açılış kalibrasyonları ve SMP uyandırma: hangi beklemeler koşut ya da kısa olabilir; doğruluk kaybı ölçülsün.

Güvenlik: sınır denetimi, zaman aşımı, sıfırlama (önceki sürecin verisi yeni sürece görünmemeli) ve yazma sırası gevşetilemez.
Kapanış: `calistir_hiz174` (3 dakikadan kısa, sayaç tabanlı tavanlar), `docs/drivers/codex174_bulgular.md` (madde başına önce/sonra tablosu), `codex174_ilerleme.md`, envanter `docs/drivers/codex174_belgeler.tsv`. Yeşil: `calistir_hiz174 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen sürücülerin bütün kapıları (`git fetch` yapma).
