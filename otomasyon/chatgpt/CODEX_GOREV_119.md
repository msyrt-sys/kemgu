# CODEX GÖREVİ 119 — Hızlandırmadan sonra bayatlayan üç kapı, standart kütüphanede toplu dosya okuma, yük altında yanılmayan derleme ölçümü

**1.0 ölçütü: H1 (kapılar), H3 (standart kütüphane), H5 (günlük kullanım)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex119_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga119` dalının ilk commit'i (`entegre/113`, yenilenmiş tohum içinde). Teslimden önce `git merge entegre/113` ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `MemAvailable` 8 GB altındaysa derleme ya da QEMU BAŞLATMA, bekle. En çok 1 QEMU, `make` en çok -j3. Tam takım KOŞMA.
**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C119-xxx** kaydı olur.
**KAPSAM:** `tools/derleme/**`, `tools/belge/**`, `test/olcum/**`, `tests/drivers/**`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `docs/drivers/codex119_*`, `test/kapi_haritasi.d/119-*.tsv`, `tests/drivers/mk/119-*.mk`, `otomasyon/chatgpt/**`, üretilen haritalar; **bu dalgada izinle** `stdlib/dosya.kem` ve onu sınayan `test/stdlib/**`.

## A. ÖNCE BU: paketi bekleten üç kırmızı (ayrı ayrı commit; bitince `docs/drivers/codex119_ilerleme.md`ye "A bitti" yaz)
1. `calistir_std113`: `tools/derleme/sayi113.py` önerilen kısa sayı yolunu çalışma zamanı kopyasına ekliyordu; o yol D-1270 ile `runtime/kdl_runtime.c`ye girdi, bu yüzden `kisa` iki kez tanımlanıyor. Kapı artık eklemesin: ürün işlevini, eski yavaş yolu taşıyan bir deney kopyasıyla karşılaştırsın. 10.018 diferansiyel örnek ve sabotaj korunur.
2. `calistir_olcum112`: `depo` sayaçları hızlandırmalarla değişti. Yeni değerleri ölç, **her değişen sayacı hangi değişikliğin (D-1270, D-1271, D-1272) düşürdüğünü** göster, `olay112.tsv`yi güncelle. Açıklanamayan artış varsa tabloyu güncelleme, bulgu yaz.
3. `calistir_kitap` / `test_tani_sikligi` (LOOP G302): kitaptaki 15 tanı kodunun korpusta "ilk 20"de olması isteniyor, korpus her büyüdüğünde sınırdaki kod düşüyor. Ölçütü korpus büyümesinden etkilenmeyecek hâle getir (kitabın amacı: sık görülen tanılar anlatılsın); kitaptan sık bir kod silinince hâlâ kırmızı olduğunu göster.
## B. Toplu dosya okuma, standart kütüphane (LOOP G330)
4. `stdlib/dosya.kem`: `ikili_oku`, `ikili_yaz`, `kopyala`, `satir_oku` hâlâ bayt bayt ya da NUL'a göre bölerek çalışıyor. `dosya_parca_oku` / `dosya_parca_yaz`a geçir (davranış: `test/cg_korpus/cg_dosya_parca.kem`). İmza, dönüş değeri ve hata yolu değişmez.
5. Diferansiyel sınama: eski ve yeni sürüm 0, 1, 4095, 4096, 4097, 65.536 ve 3 MiB dosyalarda, NUL baytlı, satır sonu olmayan, `\r\n`li, çok uzun satırlı, okunamayan, dolu diskli hâllerde aynı sonuç. Süre ve sistem çağrısı sayısı önce/sonra. KEMGU-OS'ta aynı işlevler dalga 117'nin kullanıcı çalışma zamanıyla (entegre/113'e girince) bağlanır.
6. Bu işlevleri kullanan bütün program ve örnekleri bul (`git grep`), çıktılarının değişmediğini göster.
## C. Derleme ölçümü yük altında yanılmasın
7. `calistir_derleme_olcum` süreyi "iş birimi"ne böler ama yük 30 iken `kabuk --llvm` 4,94'e karşı sınır 3,24 ile kırmızı verdi; aynı ikili boşta yeşildir. `/usr/bin/time` kullanıcı süresi, dönüşümlü taban/yeni koşumu, en az değer ve hızlı/yavaş çekirdek ayrımıyla (`taskset`; bu makinede iki tür çekirdek var) yük 0 ile 40 arasında aynı kararı veren ölçü kur. `perf` kapalı. Gerçek %15 yavaşlamayı (sabotaj) iki yükte de yakalamalı. Yük üreticisi en çok 12 süreç.
## D. Teslim
8. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_stdlib_check lint` ve dokunduğun kapılar yeşil. `docs/drivers/codex119_ilerleme.md`, `docs/drivers/codex119_bulgular.md`; taslak PR.
