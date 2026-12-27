
# CODEX GÖREVİ 108 — G6 masaüstü kabulünün provası, ARM64 süreç eşliği ve geniş takımın ölçümü

**1.0 ölçütü: H5 (günlük kullanım), H6 (masaüstü), H7 (ARM64)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex108_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `origin/entegre/107` (main + dalga 105 + ajan işleri + dalga 107). Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Yalnız QEMU içi ağ.

**MAKİNE PAYLAŞIMLI:** `make` en çok -j3, aynı anda en çok 3 QEMU. Tam takım KOŞMA; dokunduğun kapıları tek tek koş. Elle koştuğun her program `~/sinirli.sh <komut>` (8 GB sınır) ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `runtime/kdl_dizi.inc`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/bellek_bitti`, `test/altin`, `test/uretken_acik`, `tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C108-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi,donusum}/**`, `docs/drivers/codex108_*`, `test/kapi_haritasi.d/108-*.tsv`, `belgeler/` altındaki kullanım kılavuzları ve `belgeler/Surum_Notlari_1.0.md` (tek sürüm notu dosyası; büyük harfli eşini AÇMA), `otomasyon/chatgpt/**`, üretilen haritalar.

## A. G6 masaüstü kabulünün provası (H6) — ana teslim
1. Ağdan açılan imajda altı uygulama (terminal, dosyalar, düzenleyici, görüntüleyici, ayarlar, görev yöneticisi) yalnız SERİ girdiyle açılır, birer gerçek iş yapar (komut çalıştır, dosya kopyala, metin yaz ve kaydet, resim aç, tema değiştir, iş durdur) ve kapanır. Her adımda bölge karmaları seriye yazılır; kâhin beklenen karmayı bağımsız PSF/çizim modeliyle, iki çözünürlükte (1024×768, 1920×1080) hesaplar. İç diske ve USB'ye yazma 0.
2. Pencere yöneticisi aynı yolla: taşı, döşe (sol/sağ yarı), odak değiştir, küçült, geri getir; klavye ve fare ayrı ayrı.
3. Tek komutluk sürücü `tools/yuk/masa108.py`: `--seri <uç> --sure <sn>`; 1 ve 2'yi döngüde koşar, dakikalık kayıt (yığın, çerçeve, FD, gecikme), kesinti/panik algılama, sonda Newey–West eğim kararı. Gerçek makinede yalnız uç değişir. QEMU'da 60 dakika yeşil; yapay sızıntı kırmızı. Seri hattın kopup yeniden bağlanması koşuyu düşürmez, kayda geçer (SOL hattı kopabilir).
4. `uzun107.py` için aynı kopma dayanıklılığı.
## B. ARM64 süreç eşliği (H5, H7)
5. LOOP G200: ebeveyni biten süreç ARM64'te yarım kalıyor, x86'da öksüz sürüyor. Öksüzleri kabuk döngüsü koştursun; `ael_kapat` yalnız ebeveyn bağını koparsın. Kanıt: A→B→C zinciri, 1 ve 4 vCPU, önce kırmızı; öksüzün çerçeve, FD ve soketi bitince geri verilir; 200 öksüzde sızıntı 0.
6. Sinyal işleyicisi içindeki soket başına bekleme ve ekran olayı beklemesinin zaman sınırı dıştaki beklemeyle karışıyor mu (D-1130'un ölçülmemiş artığı): deney yaz; kusursa onar, değilse yaz.
7. ARM64'te çocuğa ortam değişkenleri geçer (x86 ile aynı sözleşme); paket sahipliğinin çıkışta bırakılması (D-1131) kendi testini alır.
## C. Geniş takım (H5–H7)
8. LOOP G191: `test_surucu_genis` içindeki 280 `dalgaNN-*` hedefi ile 31 `calistir_*` kapısı bugünkü ağaçta tek tek ölçülür (en çok 3 koşut, kapı başına 15 dk sınır, toplam en çok 5 saat; arka planda koşabilir). Tablo: rc, süre, son satır. Kırmızılar üçe ayrılır: ürün kusuru (onar ya da kaydet), eskimiş beklenti (güncelle), başka kapının tam kopyası (kanıtıyla kaldırma ÖNERİSİ; kaldırma).
## D. x86 ilk pencere
9. İlk pencere süresi x86'da 402 ms, ARM64'te 29 ms (süreç kimliğinden sonra). Kalemlerine ayır, en büyüğünü onar; piksel çıktısı birebir aynı.
## E. Teslim
10. Kısa kapılar `test_tumu`ya (toplam artış en çok 3 dakika), uzunlar `test_dayaniklilik`e. `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı, kapı haritası kaydı. QEMU'suz makinede kapı "ATLANDI" der (`tools/kapi/konak.py yalniz:...`; PATH daraltılarak doğrulanır). Her onarımın sabotajı tek betikte. Yeni belge ve seçenekler `calistir_belge_baglari`ndan geçer. Üretilen dosyalar üreticiyle yenilenir. Dalga 103–107 kapıları ve `calistir_kilavuz` yeşil.
11. `docs/drivers/codex108_ilerleme.md`, `docs/drivers/codex108_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. Dalga 107'nin sürekli ölçümde 160 ms kalan x86 tur ortancasını 150 ms altına indir (QMP payını ayır). 2. `calistir_arm_smp_kilit` 20 sn sınırını konuğun kendi saatine bağla (yüklü konakta yanlış kırmızı, LOOP G76).
