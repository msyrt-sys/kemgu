# CODEX GÖREVİ 196 — TCP aktarımı: neden Linux'tan 16 kat yavaş, kökünden çöz

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 186: TCP üzerinden 32 KiB ve son onay KEMGU-OS'ta 6,0 ms, Linux'ta 0,37 ms; 186 kazanç elde edemedi. (1 baytlık yankıda KEMGU zaten daha hızlı: 0,32 / 0,93 ms.) Fark, veri başına maliyet ve bekleme düzeninde görünüyor. Hedef: 32 KiB ve 4 MiB aktarımda Linux'un en çok 2 katı süre; paket başına komut sayısı en az 3 kat az.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `drivers/fs/**`, `drivers/blok/**` (dalga 193 orada), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, gerçek aygıtlar. TLS, SSH, anahtar ve kimlik koduna dokunma. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Yalnız QEMU içi sanal ağ ve 127.0.0.1; gerçek ağ, tarama, indirme yok. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda bir QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga196` dalının ilk commit'i (taban `entegre/paket118`).
**KAPSAM:** `drivers/ag/**` (yukarıdaki dışında), `runtime/mimari/**` içinde yalnız ağ ve soket dosyaları, `tests/ag196/**`, `tests/drivers/ag/**`, `tests/drivers/mk/196-*.mk`, `docs/drivers/codex196*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/196-*.tsv`, üretilen haritalar.

1. Zaman çizgisi: 32 KiB aktarımında her paketin gönderim, kesme, işleme, onay ve uyanma anı (konuk sayacı); toplamın ne kadarı işlem, ne kadarı bekleme (geciken onay, pencere dolması, yoklama aralığı, zamanlayıcı tiki). Sağlama, kopya, kuyruk ve sistem çağrısı başına komut.
2. Bekleme kaynakları: olayla uyanma (yoklama yok), pencere güncellemesi, onay kuralı RFC'ye uygun; Nagle ve gecikmeli onay etkileşimi.
3. Veri başına maliyet: sağlama bir kez ve geniş sözcükle; kopya sayısı en çok bir; aynı turda birden çok paket; virtio'da toplu bildirim ve gerekirse aygıtın sağlama yardımı (aygıt sunmuyorsa yazılım yolu aynı sonuç).
4. Halka ve soket belleği paket 117'de tembel ayrılıyor (soket açılınca doğar, kapanınca döner): bu davranış ve bellek sınırları KORUNUR.
5. Doğruluk: kayıp, sıra dışı, yinelenen, bozuk sağlamalı paket, sıfır pencere, yarım kapanış, 32 soket; yavaş alıcı bellek büyütmez. Her onarım için bozma. ARM64 ve x86_64 ortak kod.
6. Ölçüm: 186'nın Linux karşılaştırması önce/sonra; komut ve paket sayısı da.

Kapanış: `calistir_ag196` (90 sn'den kısa; komut ve paket sayısı tavanı, kayıp senaryoları, bozmalar), `docs/drivers/codex196_bulgular.md`, `otomasyon/chatgpt/codex196_ilerleme.md`, envanter `docs/drivers/codex196_belgeler.tsv`. Yeşil: `calistir_ag196 calistir_hiz176 calistir_onarim181 calistir_hizos186 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_arm_http111 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve x86 TCP kapıları (`calistir_bm_x86_tcp_*`, tek tek) (`git fetch` yapma).
