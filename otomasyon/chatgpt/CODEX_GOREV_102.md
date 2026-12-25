# CODEX GÖREVİ 102 — ARM64 masaüstü ve kabuk x86 ile aynı işi yapsın; ortak kod tek yerde

**1.0 ölçütü: H6 (masaüstü) ve H7 (ARM64)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex102_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/h1/paket100` (dalga 93, 100 ve derleyici onarımları içinde). İlk iş `git merge origin/codex/dalga101`. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 3 QEMU (ARM konukları KVM ile). Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`,
`tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C102-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex102_*`, `test/kapi_haritasi.d/102-*.tsv`,
`belgeler/` altındaki kullanım kılavuzları, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Fark tablosu (önce; kod yazmadan)
1. `docs/drivers/codex100_bulgular.md` "ARM64 RAMFB" tablosu başlangıçtır. Kabuk komutu, masaüstü uygulaması, sistem çağrısı ve sürücü için satır satır: x86'da var, ARM64'te var/yok/eksik, neden (ayrı kod mu, sürücü mü, donanım mı), hangi kapı ölçüyor.
   İki mimaride AYNI işi yapan ama ayrı yazılmış kodu ayrıca listele (satır sayısıyla).
## B. Aynı program, iki mimari
2. x86'daki masaüstü kullanıcı programı (`test/kullanici/masaustu.kem`) ARM64'te EL0 süreci olarak açılsın. Eksik sistem çağrıları tamamlanır, mimariye özgü olan yalnız çağrı kapısı, çerçeve tamponu eşlemesi ve girdi kaynağıdır.
   Bu yol tutarsa ARM64'e özgü ikinci masaüstü (`runtime/mimari/arm64/kem_vfs_hw.kem` içindeki uygulama işleyicileri) kaldırılır. Tutmazsa hangi çağrıda durduğunu en küçük örnekle yaz ve 3. maddeyi eldeki kodla yap.
3. Altı uygulamanın dalga 100 senaryoları ARM64'te aynı betikle koşar: uçbirim (geri kaydırma, pano, kesme, yeniden dizme), dosyalar (klasör, kopyala, taşı, sil), düzenleyici (ara-değiştir, geri al/yinele), görüntüleyici (yakınlaştır,
   sonraki/önceki), ayarlar (kalıcı), sistem izleyici (süreç seç ve sonlandır). Her birinin sonunda diskin baytları konaktan doğrulanır.
4. Pencere yöneticisi: klavye ve fare yolu, on pencere, yüz aç-kapat turunda boş çerçeve sayısı başa döner.
## C. Kabuk ve süreçler
5. A'da "yok" ya da "eksik" çıkan kabuk komutları ve süreç işlemleri (sonlandırma, arka plan işi, boru, yönlendirme, iş denetimi) ARM64'te x86 ile aynı çıktıyı verir. Aynı oturum betiği iki mimaride koşar, çıktılar satır satır karşılaştırılır;
   meşru fark (adres, aygıt adı) adıyla listelenir.
6. Çok çekirdek: aynı oturum iki ve dört çekirdekte. EL0 yığınının ve çekirdek görev yığınlarının en derin kullanımı ölçülür (C101'de açık kalan ölçüm); x86'da çift hata ve NMI için ayrı yığın (IST) yoksa ekle ve taşmada panik iletisi göründüğünü sına.
## D. Teslim
7. Kısa kapılar `test_tumu`ya (toplam artış en çok 4 dakika), uzunlar `test_surucu_genis`e. Yeni kapının `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı ve kapı haritası kaydı olur (`calistir_kapi_butcesi`, `calistir_kapi_kayit`).
   Her onarımın sabotajı tek betikte.
8. `docs/drivers/codex102_ilerleme.md`, `docs/drivers/codex102_bulgular.md` (A tablosu dolu hâliyle, silinen yinelenen satır sayısı), altı uygulamanın ARM64 ekran görüntüsü; taslak PR.

## Ek havuz (yalnız 1–8 bittiyse)
1. Raspberry Pi imajında (QEMU `raspi4b`) masaüstünün açılması. 2. ARM64 masaüstünde kaydırma ve açılış süresi, x86 ile yan yana. 3. Aynı oturumun 8 saatlik hâli `test_dayaniklilik`te.
