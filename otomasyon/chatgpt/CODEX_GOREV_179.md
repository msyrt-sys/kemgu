# CODEX GÖREVİ 179 — Masaüstünde yalnız değişeni çizmek ve ucuz süreç başlatma

**1.0 ölçütü: H6** (kullanılabilir masaüstü; hız projenin üç kurucu ilkesinden biri).

**Neden:** Dalga 173 (`docs/drivers/codex173_hiz.md`) ölçtü: kaydırmada değişen pikselin 241 katı, tuşta 58, sürüklemede 24 katı sunuluyor. Program başlatmanın 22,1 milyon komutunun 20,3'ü bellek sıfırlama. 173, 174, 176 ve sözcüklü `memset` (D-1570) bu tabanda birleşik; önce `calistir_hizos173` ile YENİDEN ölç.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga179` dalının ilk commit'i.
**KAPSAM:** `drivers/ekran`, `runtime/kullanici/**`, `runtime/mimari/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/hizos/**`, `tests/drivers/mk/179-*.mk`, `docs/drivers/codex179*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/179-*.tsv`, üretilen haritalar.

Her madde: (1) bulgu güncel kodda doğru mu, (2) sayaçla ÖNCE ölç, (3) en dar onarım, (4) SONRA ölç, (5) davranış aynı, (6) onarımı geri alınca kapı kırmızı. Kazancı ölçülemeyen değişikliği geri al ve öyle yaz.

1. Hasar bölgesi: tuş, imleç, kaydırma ve sürüklemede yalnız değişen dikdörtgenler sunulsun. Kaydırmada var olan pikseller ekran belleğinde taşınsın (yazma birleştirmeli ekran belleğinden OKUMA yavaştır; RAM kopyasından taşı). Hedef: tuş ≤ 4 kat, sürükleme ≤ 6 kat, kaydırma ≤ 20 kat. Görüntü piksel piksel aynı (rastgele olay dizileriyle tam çizimle karşılaştır; en az 2000 olay).
2. Süreç başlatma: her çerçevenin temiz verildiği güvence KORUNUR. Hangi sayfaların boşuna sıfırlandığını (hemen üzerine ELF yazılan, hiç kullanılmayan, iki kez sıfırlanan) ölç ve yalnız onları kaldır. Bir sürecin başka sürecin verisini göremediğini sınayan bozma zorunlu.
3. Konsol çizimi (C173-005): metin yolunda satır birleştirme; seri çıktı ve panik yolu aynı kalır.
4. Gemini 29 (`~/kemgu_benim/hiz_os/gemini29.md`) 20, 22, 23: x86 dilim başı CR0/CR4 yazımı ve çift FPU kaydı, ARM64 boş çekirdeklerde `wfe` ile uyku, sanal kapı zili sayısı. Uyandırma kaybı (kaçan olay) sınaması zorunlu.
5. C170-001 (`docs/drivers/codex170_bulgular.md`): ARM tek vCPU'da işlemci kaydı -22 dönüyor, masa sınaması kırmızı. Onar.

Kapanış: `calistir_hiz179` (3 dakikadan kısa, sayaç tabanlı), `docs/drivers/codex179_bulgular.md` (madde başına önce/sonra), `otomasyon/chatgpt/codex179_ilerleme.md`, envanter `docs/drivers/codex179_belgeler.tsv`. Yeşil: `calistir_hiz179 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen parçaların bütün kapıları (`git fetch` yapma).
