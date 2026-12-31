# CODEX GÖREVİ 181 — 174 ve 176 incelemesinin bulguları: çekirdek açılışı ve ağ

**1.0 ölçütü: H5** (kararlı çekirdek). Kısa onarım dalgası: 117 numaralı paket bunu bekliyor.

**Neden:** Bağımsız iki inceleme (`~/kemgu_benim/hiz_os/gemini33.md` ağ, `gemini34.md` disk/çok çekirdek; yalnız okunur) dalga 174 ve 176'nın değişikliklerinde somut izler yazdı. Bulgular doğrulanmış sayılmaz.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga181` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `runtime/mimari/**`, `runtime/kem_ag_arm.kem`, `runtime/kem_virtio_*.kem`, `drivers/ag`, `drivers/blok`, `drivers/nvme`, `drivers/ahci`, `drivers/fs`, `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/181-*.mk`, `docs/drivers/codex181*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/181-*.tsv`, üretilen haritalar. Dalga 179 aynı anda ekran, süreç başlatma, dilim geçişi ve boş çekirdek uykusunu değiştiriyor: o işlevlere dokunma, yamayı dar tut.

Her bulgu için: (1) ÖNCE kusuru gösteren sınama (yapay gecikme, dolu kuyruk, sahte aygıt modeli ya da QEMU) kırmızı olsun; gösteremediğini "gösterilemedi, neden" diye yaz ve kodu değiştirme, (2) en dar onarım, (3) sınama yeşil, onarım geri alınca kırmızı, (4) 174/176'nın hız sayaçları (`calistir_hiz174`, `calistir_hiz176`) kötüleşmesin.

Sıra:
1. K-1: `smp_baslat` zaman aşımı INIT anından değil o çekirdeğin SIPI anından sayılsın. Zaman aşımına uğrayan çekirdeğin geç uyanıp ortak sayfada koşması da ele alınsın.
2. Y1: gönderim kuyruğu doluyken `tcp_cikar` durumu ilerletmesin; geçici doluluk `POLLERR` olmasın (e1000e 32 tanımlayıcı, VirtIO).
3. Y2: bağlantı sıfırlama ve zaman aşımı hata kodu okuyana ulaşsın; kapanışta EOF takılmasın.
4. K-2 ve iki rapordaki kalan bütün maddeler ("Eskiden de olan" ve "Emin değilim" dahil), önem sırasıyla.

Kapanış: `calistir_onarim181` (3 dakikadan kısa), `docs/drivers/codex181_bulgular.md` (madde başına doğru/yanlış/gösterilemedi, kanıt), `otomasyon/chatgpt/codex181_ilerleme.md`, envanter `docs/drivers/codex181_belgeler.tsv`. Yeşil: `calistir_onarim181 calistir_hiz174 calistir_hiz176 calistir_arm_smp calistir_kem_os_arm calistir_kem_os_arm_ag calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen parçaların kapıları (`git fetch` yapma).
