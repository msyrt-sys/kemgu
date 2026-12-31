# CODEX GÖREVİ 207 — x86-64 çekirdek: boru, sistem çağrısı, süreç geçişi ve ağ yolu ARM64 hızına

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 200 ve 203 ARM64 çekirdeğini hızlandırdı: boru gidiş dönüşü 14,4 → 2,2 µs (Linux 4,4), UDP çifti 8,9 → 0,9 µs, sistem çağrısı 48 ns. x86-64'te aynı yollar ölçülmedi; hedef donanım (masaüstü bilgisayar) x86-64. Hedef: x86'da aynı işlerin komut sayısı ARM64'ün 1,3 katını geçmesin, en az 3 kat azalsın.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex200_bulgular.md`, `docs/drivers/codex203_bulgular.md`, `docs/drivers/codex199_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, vektör yazmacı saklama kodu ve kullanıcı ELF derleme bayrakları (dalga 205). Süreç yalıtımı, sayfa izinleri ve kullanıcı adresi denetimleri değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e ve gerçek aygıta bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Bu makine ARM64: x86 yalnız TCG ile koşar, bu yüzden ölçü KOMUT SAYISIDIR; süreyi Claude gerçek x86 makinede alır.
**DALGA TABANI:** `codex/dalga207` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `runtime/mimari/x86_64/**`, `runtime/kem_*.kem` (yalnız iki mimarinin ortak kullandığı FD, boru ve ağ yolu; ARM64 davranışı ve sayıları kötüleşmez), `test/ornekler/kem_os_x86_kabuk.kem`, `boot/start_x86_64.S` (yalnız sistem çağrısı ve kesme girişi, vektör saklama hariç), `drivers/ag/**` (yalnız sıcak yol), `tests/cekirdek207/**`, `tests/qemu/**` (yalnız sayaç ve yeni ölçüm), `tests/drivers/mk/207-*.mk`, `docs/drivers/codex207*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/207-*.tsv`, `test/altin/` (yalnız araçla), üretilen haritalar.

1. Ölçüm: dalga 200 işlerinin x86 karşılığı (boş çağrı, getpid, FD okuma/yazma, boru gidiş dönüşü 1 B / 4 KB / 64 KB, süreç başlatma, geçiş, UDP çifti, TCP 4 MiB, kaydırma, metin çizimi). TCG komut sayacıyla iş başına çekirdek ve kullanıcı komutu. Taban tablosu ilk commit'te.
2. Harita: her işte en pahalı beş yer (işlev adıyla). ARM64'te 199, 200 ve 203'ün yaptığı değişikliklerden hangileri x86'da yok, tek tek yaz.
3. Uygula: genel vekili atlayan kısa yollar, bekleyen süreci doğrudan uyandırma, aygıt yoklamasını olağan çağrıdan çıkarma, çift doğrulama ve tablo taramasını azaltma, kopyada tam sözcük ya da `rep movsb`. Ortak kod iki mimaride tek yerde kalsın.
4. Çok çekirdekte aynı doğruluk: uyandırma kaybı, uç kapanışı, süreç ölümü ve kayıt yeniden kullanımı yinelemeli sınansın (en az 2 ve 4 vCPU).
5. Davranış aynı: hata kodları, Ctrl+C, geri basınç, adillik.
6. Kazandırmayan değişiklik geri alınır; önce/sonra tablosu.
7. Üretim koduna kural başına bozma: uyandırma kaybolur, uç kapanışı bekleyeni bırakmaz, kısa yol sahiplik denetimini atlar, halka sahipliği bozulur.

Kapanış: `calistir_ipc207` (90 sn'den kısa; komut tavanları, yinelemeli sınamalar, bozmalar) ve Claude'un gerçek x86'da koşacağı `tests/cekirdek207/olc207.py --kvm` (tek komut, tablo basar), `docs/drivers/codex207_bulgular.md`, `otomasyon/chatgpt/codex207_ilerleme.md`, envanter `docs/drivers/codex207_belgeler.tsv`. Yeşil: `calistir_ipc207 calistir_kesme203 calistir_cekirdek200 calistir_ag199 calistir_onbellek197 calistir_kem_os_arm calistir_arm_http111 calistir_bm_x86_uefi_kabuk calistir_bm_x86_uefi_smp calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; tabanda kırmızı olanın nedenini yaz, onarma) (`git fetch` yapma).
