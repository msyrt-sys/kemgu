# CODEX GÖREVİ 199 — TCP hattını doldur: çok paketli kuyruk, segment boşaltma, adil Linux kıyası

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 196 paket başına komutu 4–5 kat azalttı ama 4 MiB hâlâ 229 ms (kesit başına 75 µs). İki kök neden görünüyor: (1) `av_tx_kayit` aynı anda yalnız TEK grup (en çok dört paket, sekiz tanımlayıcı) uçuşa izin veriyor; aygıt iade etmeden yeni yazı bekliyor. (2) Her 1460 baytlık kesit ayrı çerçeve; Linux virtio'da 64 KiB'lik tek segment (TSO) ve aygıt sağlaması kullanır. Üstelik Linux ölçümü konak geri döngüsüyle yapıldı, yani ağ kartı ve QEMU yolu yoktu. Hedef: ADİL kıyasta (Linux konuğu, aynı QEMU, aynı sunucu) 32 KiB ve 4 MiB'de Linux'un en çok 1,5 katı; ayrıca 4 MiB bugünkünün en çok beşte biri.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex196_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, dosya, dizin, süreç başlatma ve önbellek dosyaları ile `drivers/fs/**`, `drivers/blok/**` (dalga 197 orada), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, gerçek aygıtlar. TLS, SSH, anahtar ve kimlik koduna dokunma. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Yalnız QEMU içi sanal ağ ve 127.0.0.1; gerçek ağ, tarama, indirme yok. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda bir QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga199` dalının ilk commit'i (taban `codex/dalga196`).
**KAPSAM:** `drivers/ag/**` (yukarıdaki dışında), `runtime/mimari/**` içinde yalnız ağ ve soket dosyaları, `tests/ag199/**`, `tests/ag196/**`, `tests/drivers/ag/**`, `tests/drivers/mk/199-*.mk`, `docs/drivers/codex199*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/199-*.tsv`, üretilen haritalar.

1. Adil kıyas: Linux konuğu. Makinedeki `/boot/vmlinuz*` okunabiliyorsa onu ve statik C ile kurulan küçük bir initramfs'i aynı QEMU komutuyla başlat (yetki yükseltme yok, indirme yok). Okunamıyorsa: aynı aygıta en yalın virtio göndericisiyle QEMU kullanıcı ağının tavanını ölç ve kıyası ona yap; hangisi olduğunu açık yaz.
2. Zaman çizgisi: 4 MiB'de sürenin payları (tıkanıklık penceresi, aygıt iadesi beklemesi, konuk işlemi, konak). Ölçmeden değiştirme.
3. Gönderim kuyruğu: aygıtın bildirdiği boyda (en az 256) kuyruk, birden çok bağın birden çok grubu aynı anda uçuşta; iade toplu ve bağ başına sayaçla. Bellek kuralı 196'daki gibi KESİN: aygıtın okuyabileceği halka aralığı son iade görülmeden yazılamaz, serbest bırakılamaz, başka bağa verilemez. Zaman aşımı ve aygıt sıfırlaması dâhil.
4. Segment boşaltma: aygıt sunuyorsa TSO4 ve sağlama yardımı pazarlığı; sunmuyorsa bugünkü yol bit bit aynı. Alışta birleştirilmiş çerçeve ve toplu kesme.
5. Alış yolu: aynı ölçümler ters yönde (sunucudan 32 KiB ve 4 MiB); kopya en çok bir.
6. E1000 ve I219 yolunda (x86_64) kuyrukta birden çok paket ve toplu kuyruk göstergesi; gerçek donanım kayıtlarının anlamı değişmez, yalnız modelle ve QEMU ile sınanır.
7. Doğruluk: 196'nın bütün senaryoları; kuyruk dolu, halka sarması uçuştayken kapanış, RST ve yeniden iletim uçuştayken, TSO ile kayıp. Her kural için bozma.

Kapanış: `calistir_ag199` (90 sn'den kısa; komut, paket ve bildirim sayısı tavanları, senaryolar, bozmalar), `docs/drivers/codex199_bulgular.md`, `otomasyon/chatgpt/codex199_ilerleme.md`, envanter `docs/drivers/codex199_belgeler.tsv`. Yeşil: `calistir_ag199 calistir_ag196 calistir_hiz176 calistir_onarim181 calistir_hizos186 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_arm_http111 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve x86 TCP ile I219 kapıları (tek tek) (`git fetch` yapma).
