# CODEX GÖREVİ 107 — Ağdan açılan makinede hizmetler, x86 masaüstü gecikmesi ve 8 saatlik oturum

**1.0 ölçütü: H5 (gerçek x86), H6 (masaüstü) ve H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex107_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `origin/entegre/105` (main + dalga 105). Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Yalnız QEMU içi ağ.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 3 QEMU. Tam takım KOŞMA; dokunduğun kapıları tek tek koş. Bellek: elle koştuğun her program `~/sinirli.sh <komut>` (8 GB sınır) ile koşar; iki kez denetimsiz bir deney programı makineyi düşürdü.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `runtime/kdl_dizi.inc`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/bellek_bitti`, `test/altin`, `tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Ayrıca `runtime/mimari/*/kem_surec_hw.kem` içindeki süreç ömrü, bekleme ve sinyal yolları şu an başka bir dalda onarılıyor: orada yalnız zorunlu değişikliği yap ve listele.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C107-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex107_*`, `test/kapi_haritasi.d/107-*.tsv`, `belgeler/` altındaki kullanım kılavuzları ve sürüm notları, `otomasyon/chatgpt/**`, üretilen haritalar.

## Durum
Gerçek x86 makine diskine yazılmadan, ağdan (PXE) açılıyor. O açılışta kurulu bir kök dosya sistemi yok, bu yüzden `sunucu` gibi ELF hizmetleri başlamıyor; USB bellekteki `/diskler/usb0p2/BIN/sunucu.elf` elle başlatılınca süreç kimliği dönüyor ama 8080 bağlantıyı reddediyor (nedeni bilinmiyor). 24 saatlik kabul koşusu bunu bekliyor. Masaüstünde x86 tur gecikmesi ortanca 460 ms, ARM64'te 61 ms.

## A. Ağdan açılışta hizmetler (H5) — ana teslim
1. PXE imajının RAM diskinde salt okunur bir sistem kökü bulunur: `/ev/bin` altındaki programlar ve hizmet ayarları diske dokunmadan çalışır. İmaj boyu ve açılış süresi önce/sonra yazılır. İç diske ve USB'ye yazma yok; yazma denemesi sayan kâhinle kanıtlanır.
2. `sunucu http /ram &` PXE ile açılmış makinede (QEMU, e1000e, DHCP) hizmet verir: konaktan 200 istek, bayt bayt eşit yanıt, süreç ölünce dinleyici geri verilir. USB'den başlatılan `sunucu.elf`in bağlantı reddetme nedeni bulunur ve onarılır ya da hata iletisi doğru nedeni söyler.
3. 24 saat koşusunun sürücüsü depoya girer: `tools/yuk/uzun107.py`. Girdi yalnız seri konsol ve HTTP; dakikada bir istek, on dakikada bir iş yükü (süreç aç-kapat, `/ram` dosya işi, betik), yığın/çerçeve/FD kaydı, kesinti ve panik algılama, sonunda Newey–West eğim kararı. Konak adresi ve seri uç parametredir; varsayılanı QEMU'dur. QEMU'da 60 dakika yeşil; yapay sızıntı (iş başına 1 KiB) kırmızı.
## B. x86 masaüstü gecikmesi (H6)
4. 460 ms'nin nereye gittiği ölçülür (olay bekleme, çizim, kopyalama, süreç geçişi, çerçeve tamponu yazımı); tablo. Sonra en büyük iki kalem onarılır. Hedef: aynı betikte ortanca 150 ms altı, %99 300 ms altı. Tutmazsa kalan süre kalem kalem yazılır. Piksel çıktısı birebir aynı kalır.
5. Gerileme kapısı: kısa oturum (en çok 60 sn) gecikmeyi süreyle değil sayaçla sınar (çizilen piksel, süreç geçişi, olay başına çizim sayısı); makine yükünden etkilenmez.
## C. Uzun oturum (H6 ölçütü)
6. `calistir_omur105_8s` iki mimaride, B bittikten sonraki ikiliyle. Ayrı kopyada arka planda koşar, dalga beklemez; teslimde bitmemişse o ana kadarki kayıt ve kalan süre yazılır.
7. Masaüstü oturumu seri girdiyle (`D105_GIRDI=seri`) PXE imajında da koşar; gerçek makinede yalnız adres değiştirilerek sürülebilir. Piksel denetimi yerine ekran karmaları seriye yazılır (`MASAUSTU HAZIR <G>x<Y>` ve bölge karmaları).
## D. Belgeler (H8)
8. KEMGU-OS kullanıcı kılavuzunda ağdan açılan makine bölümü: ne çalışır, ne kalıcı değildir, hizmet nasıl başlatılır. Her komut bir kapıda koşar. Sürüm notlarının x86 bölümü güncellenir.
## E. Teslim
9. Kısa kapılar `test_tumu`ya (toplam artış en çok 3 dakika), uzunlar `test_surucu_genis`e. `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı, kapı haritası kaydı. QEMU'suz makinede kapı "ATLANDI" der, düşmez (`tools/kapi/konak.py yalniz:x86_64`; PATH daraltılarak doğrulanır). Her onarımın sabotajı tek betikte. Üretilen dosyalar üreticiyle yenilenir. Dalga 103, 104 ve 105 kapıları, `calistir_x86_masaustu_pxe`, `calistir_kilavuz` yeşil.
10. `docs/drivers/codex107_ilerleme.md`, `docs/drivers/codex107_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. ARM64 masaüstü ilk pencere süresi (104 ms) ile x86 (464 ms) farkının kalanını kapat. 2. Panik ekranı iki mimaride aynı biçimde.
