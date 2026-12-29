# CODEX GÖREVİ 193 — Dosya önbelleği: ikinci okuma diske gitmesin

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 186 ölçtü: aynı 1 MiB'ı yeniden okumak KEMGU-OS'ta 27 ms, Linux'ta 0,14 ms (yaklaşık 200 kat); 4 KiB 235 µs'ye karşı 0,77 µs (300 kat); 16 adlık dizin 60 kat. Çekirdekte dosya içeriği ve ad önbelleği yok, her okuma dosya sistemini ve aygıtı baştan dolaşıyor. Hedef: sıcak okuma ve dizin Linux'un en çok 3 katı süre.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**` (dalga 192 orada), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, gerçek aygıtlar. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda bir QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga193` dalının ilk commit'i (taban `codex/dalga186`).
**KAPSAM:** `drivers/fs/**`, `drivers/blok/**`, `runtime/mimari/**`, `runtime/kem_virtio_blk.kem`, yeni `runtime/kem_dosya_onbellek.kem`, `tests/onbellek193/**`, `tests/drivers/hizos186/**` (yalnız yeni ölçü), `tests/drivers/mk/193-*.mk`, `docs/drivers/codex193*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/193-*.tsv`, üretilen haritalar. (Dalga 192 de `drivers/fs`te uygulama yollarını değiştiriyor: yalnız önbelleğe bağlanan satırlara dokun.)

1. Tasarım (`docs/drivers/codex193_tasarim.md`, kısa): anahtar (dosya sistemi, dosya kimliği, sayfa), sabit boyutlu havuz (açılışta bir kez ayrılır; RAM'e göre alt/üst sınır; sonradan büyümez), yer açma sırası, ad ve "yok" önbelleği, tek kilit ya da bölünmüş kilit gerekçesi. ARM64 ve x86_64 ORTAK kod.
2. Yazma politikası: bugünkü kalıcılık sözü DEĞİŞMEZ. Yazma önce bugünkü sırayla aygıta gider (write-through, aynı flush noktaları), sonra önbellek güncellenir. Aygıt hatasında önbellek yeni veriyi göstermez.
3. Tutarlılık: yazma, kısaltma, silme, ad değiştirme, aynı kimliğin yeniden kullanılması, çıkar-tak aygıt, bağlama/ayırma, iki süreç ve iki işlemci. Her kural için sınama ve kuralı kaldıran bozma (kırmızı).
4. Okuma yolu: isabette dosya sistemi dolaşılmaz, veri kullanıcının sayfasına en çok bir kez kopyalanır; ardışık okumada önden okuma (sınırlı).
5. Bellek: havuz dolu, küçük RAM (64 MiB) ve masaüstü + ağ açıkken çekirdek tahsisi başarısız olmaz; önbellek kapalıyken eski davranış.
6. Ölçüm: 186'nın Linux tablosu aynı araçla önce/sonra (`OLCULEMEDI` yerine komut ve aygıt isteği sayısı da ver); açılış ve uygulama başlatma süresi; soğuk okuma gerilemesin.

Kapanış: `calistir_onbellek193` (90 sn'den kısa; isabet sayısı, istek sayısı, tutarlılık bozmaları), `docs/drivers/codex193_bulgular.md`, `otomasyon/chatgpt/codex193_ilerleme.md`, envanter `docs/drivers/codex193_belgeler.tsv`. Yeşil: `calistir_onbellek193 calistir_hizos186 calistir_hizos173 calistir_kem_os_arm calistir_arm_smp calistir_kesinti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve dosya sistemi kapıları (elektrik kesintisi sınaması dahil; adı farklıysa bul) (`git fetch` yapma).
