# CODEX GÖREVİ 117 — ARM64 masaüstü x86 ile eşitlensin, altı uygulama kendi ekranını kanıtlasın, 64 KiB'lik bellek basamağının sahibi bulunsun

**1.0 ölçütü: H6 (masaüstü), H4 (bellek), H5 (günlük kullanım)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex117_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga117` dalının ilk commit'i (`entegre/113`: dalga 109–115 ve yeni derleyici içinde). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge entegre/113` (yerel dal) ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `MemAvailable` 8 GB altındaysa yeni QEMU ya da derleme BAŞLATMA, bekle. Aynı anda en çok 2 QEMU, `make` en çok -j3. Tam takım KOŞMA. Dalga 116 `kc116`te ARM64 kabuğu ve süreç kapanışı (`ael_kapat`, ön planda Ctrl+C, G200/G242) üzerinde çalışıyor: o işlevlere dokunma.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C117-xxx** kaydı olur.

**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek, mimari ve kullanıcı çalışma zamanı dosyaları (yukarıdaki yasaklar dışında), `test/kapi_haritasi.d/117-*.tsv`, `tests/drivers/mk/117-*.mk`, `tools/kosucu/**`, `docs/drivers/codex117_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Altı uygulama, iki mimari (H6)
Uygulama seti: terminal, dosya yöneticisi, metin düzenleyici, resim görüntüleyici, ayarlar, sistem izleyici.
1. Önce envanter: her uygulama × mimari (x86_64 GOP, ARM64 RAMFB) × girdi (yalnız klavye, yalnız fare) için bugün hangi kapı neyi kanıtlıyor? `docs/drivers/codex117_uygulama.tsv`: uygulama, mimari, girdi, kapı, kâhinin baktığı şey, eksik. Kapı adını yazmak yetmez: kâhinin gerçekten o pencereyi ölçtüğünü o uygulamanın çizimini bozarak göster.
2. Eksikleri kapat: her uygulama açılır, asıl işini yapar (terminalde komut; dosyada kopyala/taşı/sil/geri al; düzenleyicide Türkçe metin yaz/kaydet/yeniden aç; görüntüleyicide resim ve hatalı resim; ayarda değişikliğin yeniden açılışta kalması; izleyicide süreç listesi ve kapatma) ve kapanır; açık fd, soket, süreç, çerçeve başa döner. Beklenen piksel ve metin, üründen değil betiğin kendi kurallarından gelir.
3. Aynı senaryo iki mimaride koşup davranış farkı (metin, dosya içeriği, odak, kısayol) çıkarılsın. Gerekçesiz her fark onarılır ya da C117 kaydı olur. Kalıcı kapı `calistir_masa_eslik117`; tek mimaride 4 dakikayı geçmez, geçerse `test_dayaniklilik`.
4. Pencere yöneticisi iki mimaride: aç/kapat/taşı/döşe/odak/küçült, fare ve klavye kısayolları ayrı ayrı; pencere ekran kenarını aşınca, son pencere kapanınca ve 18 pencere açıkken.
## B. 65.584 baytlık basamak (H4)
Dalga 115'te x86 masaüstünde 443. turda canlı heap 65.584 bayt büyüdü ve orada kaldı (sahibi bilinmiyor). LOOP G243: ARM64 `sunucu http` her ~300 istekte çekirdek yığınını yine 65.584 bayt büyütüyor. İkisi aynı boy.
5. Basamağı kısa sürede yinele (iş tekrarını hızlandır, bekleme sürelerini kıs), ayıran çağrı zincirini bul (deney imajına sayaç; ürün kaydını değiştirme). Bu bölge parçası mı, kim sahipleniyor, sonra yeniden kullanılıyor mu? Karar üçünden biri: sınırlı önbellek (üst sınırı göster, 5.000 turda ikinci basamak yok), parçalanma (serbest blok haritasıyla) ya da sızıntı.
6. Sızıntıysa kapsamındaki dosyada onar; `kem_heap`/`kem_tahliye` içindeyse en küçük yama önerisini `docs/drivers/codex117_oneri.patch`e koy. ARM64 `sunucu http` 5.000 istekte basamak sayısı 0 (ya da kanıtlı üst sınır); aynı ölçüm x86'da. Kapı: `calistir_basamak117`, basamağı geri getiren sabotajla kırmızı.
## C. Toplu dosya okuma KEMGU-OS'ta (H5)
Derleyiciye `dosya_parca_oku(h, hedef: Dizi<dtam8>, en, satır) -> tam32` ve `dosya_parca_yaz(h, veri, baş, boy) -> tam32` eklendi (LOOP'ta D-1271; konak karşılığı `runtime/kdl_runtime.c`, davranış sınaması `test/cg_korpus/cg_dosya_parca.kem`). KEMGU-OS kullanıcı çalışma zamanında karşılığı yok: kullanan konuk program bağlanmaz.
7. İki mimaride kullanıcı çalışma zamanına ekle: aynı dönüş değerleri (-1 dosya sonu, -2 hata), dizi büyümesi, satır kipinde tutamacın kaldığı yer, NUL bayt, aralık denetimi. `cg_dosya_parca.kem`in konuk uyarlaması FAT, `/ram` ve ext4 üzerinde aynı sonucu vermeli; çekirdeğe tek çağrıda giden bayt sayısı parça kadar olsun (bayt başına bir sistem çağrısı YOK).
8. Ölç: 1 MiB dosyada bayt bayt okuma ile parçalı okuma (süre ve sistem çağrısı sayısı, iki mimari). `cat`, `cp` ve `sha256` karşılığı kullanıcı programları kazanıyorsa geçir; çıktıları ve hata yolları (dolu disk, silinen dosya, okunamayan dosya) değişmesin.
## D. Teslim
9. Dokunduğun her kapı artı `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi lint` yeşil; `tools/kosucu/bellek.tsv` güncel. Sürüm notlarında artık doğru olmayan masaüstü ve ARM64 satırlarını düzelt.
10. `docs/drivers/codex117_ilerleme.md`, `docs/drivers/codex117_bulgular.md` (en üstte üç cümle: iki mimaride masaüstü eşit mi, basamağın sahibi kim, toplu okuma kaç kat); taslak PR.
