# CODEX GÖREVİ 203 — Yoklama yerine kesme: süreçler arası gidiş dönüş ve sistem çağrısı yolu

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 200 ölçtü: ARM64 KVM'de tek baytlık boru gidiş dönüşü 14 343 ns (Linux 4 266), UDP çifti 9 059 ns (Linux 2 300). Sürenin %65–71'i her çekirdek turunda PL011'i yoklamaya gidiyor (`av_kesme` → `arm_seri_topla`, boş FIFO'da bile aygıt okuması). Yoklama kalkarsa kuramsal sınır yaklaşık 5 000 ve 2 800 ns. Hedef: boru ve çift Linux'un en çok 1,3 katı; öteki satırlarda gerileme yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex200_bulgular.md`, `tests/cekirdek200/`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Süreç yalıtımı, sayfa izinleri ve kullanıcı adresi denetimleri değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e ve gerçek aygıta bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga203` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `runtime/mimari/**`, `drivers/uart/**`, `boot/` (yalnız kesme kurulumu gerekirse), `tests/cekirdek200/**`, `tests/cekirdek203/**`, `tests/qemu/**` (yalnız sayaç ve yeni ölçüm), `tests/drivers/mk/203-*.mk`, `docs/drivers/codex203*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/203-*.tsv`, `test/altin/` (yalnız araçla), üretilen haritalar.

1. ARM64: PL011 alış kesmesi (RX ve zaman aşımı) çekirdeğin GIC yolundan gelsin; kesmede FIFO bugünkü halkaya boşalsın. Olağan sistem çağrısı, görev geçişi ve boş turda aygıt okuması SIFIR olsun. DTB'de kesme numarası yoksa ya da kurulum doğrulanamazsa bugünkü yoklama yolu aynen kalsın.
2. Davranış aynı: Ctrl+C her durumda (hesap yapan ELF, bekleyen boru, ham kip, dolu halka) bugünküne eşit ya da kısa sürede; dolu halkada geri basınç ve `sure` kuralı; hiçbir bayt kaybolmaz ya da çiftlenmez. Halka hem kesmede hem görevde kullanılacağı için yazan ve okuyan sahipliğini açıkça yaz; çok çekirdekte de sına.
3. x86: 16550 yolu ve USB klavye ile zamanlayıcı turunda aynı soruyu sor, aygıt okumalarını say; yoklama varsa aynı yöntem.
4. Kalan süre: yoklama gittikten sonra boru, çift, görev geçişi ve boş çağrı için komut haritasını yeniden çıkar, en pahalı üç kalemi azalt (gereksiz tablo taraması, iki kez doğrulama, FD vekili). Bekleyen süreci doğrudan uyandır ve öncelik kuralı izin veriyorsa ona geç. Adillik bozulmaz.
5. Boşta: olay yokken çekirdek bekleme komutunda uyur, saniyedeki uyanma sayısını yaz (önce/sonra).
6. Ölçüm: dalga 200 aracı, aynı Linux kıyası, en az 11 dönüşümlü tur, ortanca. Kazandırmayan değişiklik geri alınır.
7. Üretim koduna kural başına bozma: kesme onayı düşer, uyandırma kaybolur, halka sahipliği bozulur, geri dönüş yolu seçilmez. Uyandırma kaybını yakalayan yinelemeli sınama şart.

Kapanış: `calistir_kesme203` (60 sn'den kısa; aygıt okuması sıfır sayacı, komut tavanları, giriş senaryoları, bozmalar), `docs/drivers/codex203_bulgular.md`, `otomasyon/chatgpt/codex203_ilerleme.md`, envanter `docs/drivers/codex203_belgeler.tsv`. Yeşil: `calistir_kesme203 calistir_cekirdek200 calistir_ag199 calistir_ag196 calistir_hizos186 calistir_onbellek197 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_arm_smp105 calistir_ag105 calistir_arm_http111 calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`calistir_arm_smp105` ve `calistir_ag105` tabanda kırmızıysa neden aynı mı diye bak, onarma) (`git fetch` yapma).
