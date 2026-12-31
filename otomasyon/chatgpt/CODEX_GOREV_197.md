# CODEX GÖREVİ 197 — Dosya önbelleği x86_64'te, uygulama başlatma ve soğuk yol

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 193 ARM64'te sıcak okumayı Linux'tan hızlı yaptı (1 MiB: 28,6 ms → 0,086 ms; Linux 0,145). Üç eksik kaldı: (1) x86_64 çekirdeği ortak önbelleği kullanmıyor, oysa gerçek donanım hedefimiz x86_64; (2) uygulama başlatma ortancası %17 UZADI; (3) her yazma önbelleğin tamamını geçersiz kılıyor, bu yüzden yazan bir program varken önbellek işe yaramıyor. Ayrıca soğuk dizin listeleme Linux'un 10 katı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex193_tasarim.md` ve `codex193_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `drivers/ag/**` ve ağ/soket dosyaları (dalga 196 orada), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, gerçek aygıtlar. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan indirme yok. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda bir QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga197` dalının ilk commit'i (taban `codex/dalga193`).
**KAPSAM:** `runtime/kem_dosya_onbellek.kem`, `runtime/mimari/**` içinde yalnız dosya, dizin ve süreç başlatma dosyaları, `drivers/fs/**`, `drivers/blok/**`, `tests/onbellek197/**`, `tests/onbellek193/**`, `tests/drivers/mk/197-*.mk`, `docs/drivers/codex197*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/197-*.tsv`, üretilen haritalar.

1. Uygulama başlatma: önce ölç (193 öncesi ve sonrası, aşama aşama: dosya bilgisi, okuma, kopya, eşleme, ilk yönerge). %17'nin nedenini bul ve gider; hedef 193 öncesinden en az %20 hızlı. Aynı uygulamanın ikinci açılışı diske hiç gitmesin.
2. x86_64: ortak önbelleği aynı tasarım ve aynı tutarlılık kurallarıyla bağla; havuzun yeri ve boyu x86_64 bellek haritasından doğrulanarak seçilir (öbekle ve kullanıcı penceresiyle çakışma derleme ya da açılış anında denetlenir, çakışırsa önbellek kapalı kalır). SATA, NVMe ve USB diskte geçersiz kılma sayacı doğru aygıttan gelmeli; emin olunmayan aygıtta önbellek kapalı.
3. İnce geçersiz kılma: bir dosyaya yazma yalnız o dosyanın sayfalarını ve etkilenen dizin kaydını düşürsün. Emin olunmayan her yol (ad değiştirme, silme, biçimleme, bağlama, başarısız yazım) bugünkü gibi hepsini düşürür. Yazma sırası, flush ve elektrik kesintisi dayanıklılığı DEĞİŞMEZ.
4. Soğuk dizin ve ardışık okuma: bitişik kümeleri tek istekte oku, FAT kesimini tekrar okuma; istek sayısı ölçütü.
5. Doğruluk: her geçersiz kılma kuralı için bozma deneyi; iki süreç aynı dosyayı okur ve yazar; bağ çıkar-tak; dolu disk; kesinti sınaması. İki mimaride.
6. Ölçüm: 193 tablosu iki mimaride önce/sonra ve Linux; başlatma ve yazma altında okuma satırları ekle.

Kapanış: `calistir_onbellek197` (90 sn'den kısa; istek ve komut sayısı tavanları, tutarlılık, bozmalar), `docs/drivers/codex197_bulgular.md`, `otomasyon/chatgpt/codex197_ilerleme.md`, envanter `docs/drivers/codex197_belgeler.tsv`. Yeşil: `calistir_onbellek197 calistir_onbellek193 calistir_hizos186 calistir_hiz176 calistir_onarim181 calistir_kem_os_arm calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint`, x86 kabuk ve dosya kapıları (tek tek) (`git fetch` yapma).
