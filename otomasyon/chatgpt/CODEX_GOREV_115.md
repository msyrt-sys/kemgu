# CODEX GÖREVİ 115 — Masaüstü uzun oturumda yavaşlıyor mu: kesin karar, nedeni ve onarımı

**1.0 ölçütü: H4 (hız), H6 (dayanıklılık)** (`belgeler/KEMGU_1.0_Hedefi.md`; numara uymuyorsa belgedeki karşılığını yaz). Ölçüte bağlanamayan fikir `codex115_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga115` dalının ilk commit'i (`entegre/113`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ** (yük 45–60, 20 çekirdek): aynı anda en çok 3 QEMU, `make` en çok -j3. Dalga 114 `kc114`te test altyapısını (`test/*_harness.sh`, ortak `tests/qemu` yardımcıları, `Makefile` çekirdek kuralları) değiştiriyor: o ağaca ve o ortak dosyalara dokunma, yeni dosya aç. **BELLEK DAR:** `MemAvailable` 6 GB altındaysa yeni QEMU ya da derleme BAŞLATMA, bekle; konuk en çok 512 MiB; aynı anda en çok 2 QEMU, `make` en çok -j2. Tam takım KOŞMA. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C115-xxx** kaydı olur.

**KAPSAM:** `tools/derleme/**`, `test/dilsinama/**`, `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `test/kapi_haritasi.d/115-*.tsv`, `tests/drivers/mk/115-*.mk`, `docs/drivers/codex115_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Karar (önce): yaşlanan konuk gerçekten yavaşlıyor mu?
Dalga 109'un sekiz saatlik oturumu (ham kayıt `/home/msyrt/masa109_8s.log`, `{"heap"` ile başlayan 480 satır): tur gecikmesi +3,92 ± 0,62 ms/dk, saatlik ortanca 9,74 → 10,69 → 11,90 → 11,28 sn. Yük ortalaması modele eklenince eğim aynı kalıyor (3,81 ± 0,75); yani "yük vardı, ölçülemedi" bir açıklama değil. Ters kanıt: her saatin en hızlı turu 7,4–8,2 sn'de sabit; heap, çerçeve, fd, soket eğimi 0.
1. Eşli deney: aynı imajla iki konuk AYNI anda açık; biri taze, biri aralıksız en az 480 tur koşturulmuş. Turlar dönüşümlü ve rastgele sırayla (taze/yaşlı), en az 60 çift; karar fark ve güven aralığından. Konak yükü iki koldadır, bahane olmaz. Aynı düzeni iki taze konukla da koş (sıfır farkı görmeli) ve yapay +%10 iş ekleyen konukla (farkı görmeli).
2. Konaktan bağımsız ölçü: tur başına konuk komut sayısı (`-icount` ya da QEMU TCG eklentisi) 1., 100., 480. ve 1000. turda. Artan işlevi simge adıyla bul.
3. Konuğun kendi sayaçları: uzayan liste, dolan tablo, parçalanan heap (en uzun boş blok, blok sayısı), büyüyen günlük/geçmiş, zamanlayıcı kuyruğu, temizlenmeyen pencere ya da kopma kaydı. Bellek toplamının sabit olması listenin kısa kaldığını göstermez.
## B. Sonuca göre
4. Yavaşlıyorsa nedeni çekirdek ya da sürücüde onar; sabotajı (onarım geri alınınca eşli deney kırmızı) ve kısa, yüke dayanıklı kalıcı kapı: `calistir_yaslanma115`, en çok 5 dk, komut sayısına dayalı.
5. Yavaşlamıyorsa kanıtı yaz ve sekiz saatlik kapının karar kuralını düzelt: yük varken "ÖLÇÜLEMEDİ" yerine taze konukla eşli tur ya da komut sayısı kullansın. Eşik YÜKSELTİLMEZ.
6. Aynı denetimi ARM64 masaüstünde de yap.
## C. Dalga 109'un açık bıraktıkları
7. Bellek ayırıcıyı GERÇEKTEN tüket (çerçeve ve heap ayrı ayrı): kabuk, 18 pencere, ağ ve dosya yazma her tükenmede açık hata verir, panik yok, bellek geri gelince çalışır. Yarım kalmış nesne ve sızıntı yok; ayırma hatası her çağrı noktasında bir kez zorlanır (n'inci ayırma başarısız).
8. G56: USB klavye çıkınca PS/2'ye geçişte ilk tuş kayboluyor mu? Yük üretmeden, çıkarma anını adım adım kaydırarak (tuş işlem hattının her noktası) belirlenimci sına.
9. G241: ARM64'te BSP, AP'ye verdiği dilimin bitmesini dönerek bekliyor (`ael_dilimler`). Uyuyarak beklesin; iki çekirdekte boş BSP'nin CPU payı önce/sonra, yetim IPI ve kayıp uyanma sabotajıyla.
## D. Teslim
10. Dokunduğun her kapı artı `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi lint` yeşil; `tools/kosucu/bellek.tsv` güncel.
11. `docs/drivers/codex115_ilerleme.md`, `docs/drivers/codex115_bulgular.md` (en üstte A'nın kararı: evet/hayır, fark, güven aralığı, neden); taslak PR.
