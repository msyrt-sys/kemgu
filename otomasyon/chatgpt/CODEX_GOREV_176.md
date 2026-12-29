# CODEX GÖREVİ 176 — Masaüstü ve ağın hızı

**1.0 ölçütü: H6** (kullanılabilir masaüstü; hız projenin üç kurucu ilkesinden biri).

**Neden:** Gemini incelemesi (`~/kemgu_benim/hiz_os/gemini29.md`, yalnız okunur; "tahmin"ler ölçülmemiştir). Bu dalga 2, 7, 8, 9, 10, 11, 12, 13, 21, 23 numaralıları alır. Disk, süreç ve açılış dalga 174'tedir; onlara dokunma. Dalga 173 ölçüm aracı yazıyor (`~/Desktop/kc173`, yalnız okunur; bittiyse `tools/hizos` yöntemini kullan, kopyalama).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `drivers/nvme`, `drivers/ahci`, `drivers/fs`, `drivers/blok`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga176` dalının ilk commit'i.
**KAPSAM:** `drivers/ekran`, `drivers/ag`, `runtime/kem_ag_arm.kem`, `runtime/kem_virtio_net.kem`, `runtime/kullanici/**`, `runtime/mimari/**` (yalnız ekran, ağ, terminal, bekleme çağrıları), `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/177-*.mk`, `docs/drivers/codex176*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/177-*.tsv`, üretilen haritalar.

Her madde: (1) bulgu güncel kodda doğru mu, (2) sayaçla ÖNCE ölç, (3) en dar onarım, (4) SONRA ölç, (5) davranış aynı (eski ve yeni sürüm rastgele ve sınır girdilerde aynı sonucu verir), (6) onarımı geri alınca kapı kırmızı. Kazancı ölçülemeyen değişikliği geri al ve öyle yaz.

1. Terminal: çıktı borusu olay beklemesine eklensin, okuma bütçeli ve büyük parça olsun; girdi bayt bayt yazılmasın. Ölç: tuş → piksel, 1 MiB çıktının süresi ve sistem çağrısı sayısı. Ctrl+C ve süreç bitişi sırası korunur.
2. Çizim: satır başına yapı kopyası, piksel başına yüzey bağlama, görev çubuğu çağrıları, Türkçe harf arama. Ölçü: kare başına kopyalanan bayt, çağrı sayısı, konuk komut sayısı. Ekran görüntüsü piksel piksel aynı.
3. TCP/HTTP: halka tamponda iki parçalı kopya, ara tampon, pencere boyu, tur başına gönderme, onay gecikmesi ile Nagle etkileşimi, başlıkta karesel birleştirme. Pencere büyürken soket başına bellek ve en çok soket sınırı hesaplanır. Kayıp, yeniden gönderme ve sıfır pencere kapıları yeşil kalır.
4. Kötü niyetli ya da bozuk ağ girdisi sınırları gevşetilemez.

Kapanış: `calistir_hiz176` (3 dakikadan kısa, sayaç tabanlı), `docs/drivers/codex176_bulgular.md` (madde başına önce/sonra), `codex176_ilerleme.md`, envanter `docs/drivers/codex176_belgeler.tsv`. Yeşil: `calistir_hiz176 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen parçaların bütün kapıları (`git fetch` yapma).
