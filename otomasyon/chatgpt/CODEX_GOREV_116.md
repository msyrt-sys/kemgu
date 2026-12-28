# CODEX GÖREVİ 116 — İnceleme programları kalıcı sınama oluyor, ARM64 kabuğu x86 ile eşitleniyor, koşulmayan kapılar ölçülüyor

**1.0 ölçütü: H3 (garantiler), H5 (günlük kullanım), H1 (kapı güvenilirliği)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex116_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga116` dalının ilk commit'i (`entegre/113` + dalga 114). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge entegre/113` (yerel dal; derleyici onarımı D-1276+ oraya girecek) ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `MemAvailable` 8 GB altındaysa yeni QEMU ya da derleme BAŞLATMA, bekle (28.12 gecesi bellek tükendi, bütün işler öldü). Aynı anda en çok 2 QEMU, `make` en çok -j3. Tam takım KOŞMA. Üretilen programı `SINIR=2G ~/sinirli.sh` ile koştur. Dalga 115 `kc115`te masaüstü ve ARM64 dilim bekleyişi (`ael_dilimler`, G241) üzerinde çalışıyor: o işlevin bekleme döngüsüne dokunma.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C116-xxx** kaydı olur.

**KAPSAM:** `test/inceleme/**` (yeni), `test/inceleme_harness.sh`, `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `tools/kosucu/**`, `test/kapi_haritasi.d/116-*.tsv`, `tests/drivers/mk/116-*.mk`, `docs/drivers/codex116_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Bağımsız inceleme programları kalıcı sınama olsun (H3)
Yedi inceleme turunun ~350 programı ve raporları `/home/msyrt/gemini_programlar/` altında (salt oku; kökteki dosyalar 2. tur, `3`…`7` alt klasörleri sonraki turlar; `RAPOR.md`ler beklenen sonucu ve kökü anlatır). Bugün depoda yoklar: aynı kaçak geri gelirse hiçbir kapı görmez.
1. `test/inceleme/<tur>/` altına al, aynı adlı modülleri çakıştırma. Her programın beklenenini `test/inceleme/beklenen.tsv`ye yaz: `ret <kodlar ve satırlar>` ya da `kabul <çıkış kodu, stdout özeti>`. Beklenen, programın yorumundan ve rapordan çıkar; derleyicinin bugünkü çıktısından KOPYALANMAZ. Bugünkü derleyici farklıysa satır `acik` sınıfına girer ve C116 kaydı olur (LOOP'ta karşılığı varsa numarası: `grep -n "G2[6-9][0-9]\|G3[0-9][0-9]" LOOP.md | cut -c1-200`).
2. Kapı `calistir_inceleme`: ret programında tanı kodu ve satırı; kabul programında ASan altında koşu ve çıkış kodu; `kanal`/`görev` içerenlerde TSan (`setarch -R`). `acik` satır düzelirse kapı KIRMIZI olur ("artık geçiyor, satırı taşı"). Süre en çok 90 sn, -j uyumlu. Modüllü programlarda tanılar kaynaktan ve yalnız arayüzden (`--arayuz`, `--arayuz-dizini`) aynı olmalı.
3. Güvenlik eşliği: `ret` listesindeki her G006/L002 programı için tek satırlık geçerli ikiz (kopya ya da birleştirme eklenmiş) üret; ikiz kabul edilip doğru koşmalı. İkizi olmayan ret, "her şeyi reddet" sabotajını göremez.
4. Sabotaj: beklenen satırını boz, programı sil, kapının derleyicisini eski ikiliyle değiştir (`/home/msyrt/Desktop/kg99/build/codegen`, salt oku): üçü de kırmızı.
## B. ARM64 kabuğu x86 ile eşitlensin (H5)
5. G200: ebeveyni biten süreç yarım kalıyor. A, B'yi başlatır; B, 300 ms sonra dosya yazacak C'yi başlatıp çıkar; `ael_kapat` C'yi de öldürüyor. Öksüzü kabuk döngüsü koştursun, `ael_kapat` yalnız ebeveyn bağını koparsın. 1 ve 4 vCPU; tutamaç, bellek ve pid sızıntısı 0; x86 ile aynı test.
6. G242: ön plandaki ELF seri konsoldan Ctrl+C ile kesilsin (`baslat sunucu http /ev/VERI`), soket ve bellek geri gelsin. x86'daki çıkış kodu ve satır biçimi ile aynı.
7. İki mimaride aynı komut listesi (en az 120 komut: dosya, boru, betik, süreç, ağ, hata yolu) koşturulup çıktı farkı çıkarılsın; gerekçesiz her fark onarılır ya da kayda geçer. Kalıcı kapı `calistir_kabuk_eslik116`.
## C. Hiç koşulmayan kapılar (H1; G190, G191)
8. Geniş takımın 280 `dalgaNN-*` hedefi ile kökteki 31 `calistir_*` kapısını bugünkü ağaçta TEK TEK koştur (-j1 ya da -j2, duraklatılıp sürdürülebilir betik; sonuç `docs/drivers/codex116_genis.tsv`: hedef, rc, süre, tepe bellek, son satır). Kırmızıları ayır: ürün kusuru / bayat beklenti / ortam. Bayat beklentiyi yalnız ürün davranışının doğru olduğunu gösterdikten sonra düzelt; ürün kusurunu kapsamındaysa onar.
9. Yinelenen kapıları bul: aynı imajı, aynı iddiayı başka adla sınayanlar. Silme; tek liste halinde öner (hangi iddia nerede zaten var, kanıtıyla).
10. `tools/kapi/kapi_secici.py`nin geniş takım kapılarını da seçebilmesi: bu dalgada bulunan her ürün kusuru için, kusuru getiren dosya değişince o kapının seçildiğini göster.
## D. Teslim
11. Dokunduğun her kapı artı `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi lint` yeşil; `tools/kosucu/bellek.tsv` güncel.
12. `docs/drivers/codex116_ilerleme.md`, `docs/drivers/codex116_bulgular.md` (en üstte: kaç program, kaç `acik`, kaç geniş kapı kırmızı ve nedenleri); taslak PR.
