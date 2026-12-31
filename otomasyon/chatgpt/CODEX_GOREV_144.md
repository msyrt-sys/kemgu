# CODEX GÖREVİ 144 — Masaüstü günlerce açık kalsın: çekirdeğin kısa ömürlü tamponları işi bitince geri dönsün

**1.0 ölçütü: H4 (bellek ilkesi) ve H5 (günlük kullanım)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 140 ölçtü (`docs/drivers/codex140_bulgular.md`, "A2 · C111-001"): kabukta ön plan komutu olarak masaüstü açıkken her terminal + indirme işi, çekirdekte kabuk turunun bölgesine ortalama 11.962 bayt ekliyor. Bellek ancak masaüstü kapanınca dönüyor. Günde bin iş yapan bir makinede bu günde 12 MB eder. En çok isteyen yol `bm_bellek_oku → dizi_olustur(n)`, sonra `gc_bos` (`runtime/mimari/x86_64/kem_gc_yurut.kem`, `drivers/ortak/gc.kem`).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/kullanici/**` (dalga 141'de), `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga144` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma. Bütün ağ deneyleri QEMU'nun kendi ağında ve konağın geri döngüsünde.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `runtime/mimari/x86_64/**` ve `runtime/mimari/arm64/**` içinde aygıt isteği, sistem çağrısı ve bekleme yolları; `drivers/ortak/gc.kem`; `drivers/ag/**` ve blok sürücülerinde yalnız tampon yeniden kullanımı; `test/ornekler/kem_os_x86_kabuk.kem` ve ARM eşinde yalnız bölge sınırları; `tests/drivers/tampon144/**`, `tests/drivers/mk/144-tampon.mk`, `test/kapi_haritasi.d/144-tampon.tsv`, `docs/drivers/codex144*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölçüm
1. Dalga 140'ın araçlarıyla (`tests/drivers/omur140/`) ön planda masaüstü açıkken 0, 100 ve 500 iş: iş başına çekirdek baytı, hangi yolun istediği; indirme, dosya kaydetme, terminal açıp kapama ve boşta bekleme ayrı ayrı. İki mimari.
## B. Onarım
2. Kalıcı olmayan her tampon iki yoldan biriyle çözülür: (a) çağıranın verdiği ya da sürücünün bir kez ayırdığı tampon yeniden kullanılır; (b) istek kendi kısa bölgesinde koşar, dışarı çıkan sonuç bölge kapanmadan kopyalanır. Önce (a)'yı dene; `gc_bos` gibi boş diziler ayrılmadan verilir.
3. Tampon paylaşılıyorsa sahibini yaz: aynı anda iki işlemci ya da iç içe istek aynı tamponu kullanamaz. Bunu dört sanal işlemcide eşzamanlı ağ ve disk işiyle, içerik özetini karşılaştırarak göster.
4. Hedef: 500 işte çekirdek canlı baytının eğimi 0, sapması en çok bir blok (65.584 bayt); indirme ve disk hızı düşmez (önce/sonra tablosu).
## C. Teslim
5. `calistir_tampon144` (kısa: iki mimaride 100 iş ve eğim) ile `test_dayaniklilik`e 500 işlik uzunu. En az on sabotaj; biri tamponu iki isteğe birden verir, biri sonucu kopyalamadan bölgeyi kapatır.
6. `codex144_ilerleme.md`, `codex144_bulgular.md` (en üstte üç cümle). `calistir_omur140 calistir_bellek111 calistir_hizmet111 calistir_x86_surucu_seri`, ağ ve disk kapıları iki mimaride, `calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
