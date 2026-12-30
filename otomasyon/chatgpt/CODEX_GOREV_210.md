# CODEX GÖREVİ 210 — Süreç başlatma ve bitirme: x86-64 ARM64'e, ikisi birden Linux'un altına

**1.0 ölçütü: H3 (işletim sistemi hızı)**.

**Neden:** Dalga 207'den sonra x86-64'te 20 işin 19'u ARM64'e yetişti; süreç başlatma hâlâ 4,85 kat komut harcıyor. Kabukta her komut bir süreçtir, yani kullanıcının gördüğü gecikme budur. Hedef: x86-64'te en az 4 kat az komut, ARM64'te en az 1,5 kat, ve aynı işte (küçük statik program başlat, bitir, topla) Linux konuğundan hızlı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex207_bulgular.md`, `docs/drivers/codex200_bulgular.md`, `docs/drivers/codex197_bulgular.md`, `docs/drivers/codex186_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `drivers/fs/**` ve dosya yazma yolu (dalga 209 orada). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e ve gerçek aygıta bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı KOŞMA.
**DALGA TABANI:** `codex/dalga210` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** x86-64 ve ARM64 çekirdeğinde süreç kurma, ELF yükleme, sayfa tablosu, çerçeve ayırma, süreç toplama (`runtime/mimari/**`, `boot/**`, `test/ornekler/kem_os*`), `tests/**`, `docs/drivers/codex210*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/210-*.tsv`, üretilen haritalar.

1. Komut haritası: başlat, ilk kullanıcı komutu, bitir, topla adımları; adım başına komut, dokunulan sayfa, kopyalanan ve sıfırlanan bayt, TLB boşaltma. İki mimari yan yana.
2. Onarım: yalnız gereken sayfaların sıfırlanması, ELF'in salt okunur bölümlerinin önbellekten paylaşılması (yazılabilir bölüm asla paylaşılmaz), hazır sayfa tablosu iskeleti, toplu çerçeve ayırma, gereksiz tam TLB boşaltmanın kalkması (PCID varsa ve kural kanıtlıysa).
3. Değişmeyenler: başka sürecin verisi hiçbir sayfada görünmez (sıfırlama ya da tam üzerine yazma kanıtı), yazılabilir sayfa çalıştırılamaz, çalıştırılabilir sayfa yazılamaz, çekirdek sayfaları kullanıcıya kapalıdır, SMP'de TLB sırası. Her biri için sınama.
4. Sızıntı: 2000 başlat ve bitir turunda boş çerçeve sayısı ve çekirdek belleği sabit (iki mimaride).
5. Karşılaştırma: aynı makinede Linux konuğu (dalga 186 yöntemi), üç açılışın ortancası; ARM64 KVM süre, x86-64 TCG komut. x86-64 KVM ölçüm komutunu hazır bırak, Claude koşar.
6. Kural başına bozma: sıfırlanmayan sayfa, paylaşılan yazılabilir bölüm, eksik TLB boşaltma, geri verilmeyen çerçeve.

Kapanış: `calistir_surec210` (60 sn'den kısa), `docs/drivers/codex210_bulgular.md`, `otomasyon/chatgpt/codex210_ilerleme.md`, envanter `docs/drivers/codex210_belgeler.tsv`. Yeşil: `calistir_surec210 calistir_ipc207 calistir_kesme203 calistir_cekirdek200 calistir_onbellek197 calistir_uyg192 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_bm_x86_surec calistir_bm_x86_kabuk_tahliye calistir_hizos173 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
