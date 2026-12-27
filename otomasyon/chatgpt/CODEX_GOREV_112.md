# CODEX GÖREVİ 112 — Gerçek programlarda hız ve bellek: neden bul, kazancı kanıtla; kalan sabırsız kapılar

**1.0 ölçütü: H0 (başarım), H4 (bellek), H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`; numara uymuyorsa belgedeki karşılığını yaz). Ölçüte bağlanamayan fikir `codex112_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga112` dalının ilk commit'i (`entegre/113`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ** (yük 45–60, 20 çekirdek): aynı anda en çok 3 QEMU, `make` en çok -j3. Dalga 109 `kc109`da çalışıyor; o ağaca dokunma. Tam takım KOŞMA. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C112-xxx** kaydı olur.

**KAPSAM:** `tools/derleme/**`, `test/dilsinama/**`, `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `test/kapi_haritasi.d/112-*.tsv`, `tests/drivers/mk/112-*.mk`, `docs/drivers/codex112_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Gerçek programlar neden C'den yavaş? (ana teslim)
Dalga 110 altı programda (`tools/derleme/dilsinama110_program.py`) CPU'da 2,4–4,5 kat, bellekte 1,6–6,4 kat ölçtü. Süreler 2–20 ms idi: başlangıç maliyeti ve gürültü oranı bozuyor. Amaç oranı değil NEDENİ bulmak.
1. Girdileri C sürümü en az 1 sn sürecek kadar büyüt (en çok 256 MB dosya, `build/` altında). Aynı çekirdeğe sabitle (`taskset`), aynı `-O2`, en az 5 dönüşümlü koşu, ortanca ve yayılım. Boş `main` maliyetini ayrı ölç. `perf` kapalı; ayarını değiştirme.
2. Her program için sürenin nereye gittiğini ayır: ayırma/bırakma, metin kopyalama, UTF-8 işi, sınır denetimi, dizi büyümesi, dosya okuma, satır içine alınmayan çağrı. Yöntem: sayaçlı runtime KOPYASI (`build/` altında, `-D` ya da sarmalayıcı ile), IR ve makine kodu okuma, tek etkeni değiştiren küçük deneyler. Tahmin yazma; her pay ölçülmüş olsun, açıklanamayan kalanı da yaz.
3. En büyük beş neden için KAZANCI kanıtla: üretilen IR'ın ya da runtime'ın `build/` içindeki kopyasını elle değiştir, aynı programı yeniden ölç, çıktının aynı kaldığını göster. Derleyiciye, `stdlib/`ye ve runtime'a yama YAPMA; Claude uygulayacak. Her öneri: değişecek yer (dosya:satır), önce/sonra süre ve bellek, güvenlik sonucu (sınır denetimi ve panik davranışı KORUNUR), risk.
4. Karşılaştırma dürüst olsun: C sürümü aynı işi (sınır, hata, UTF-8 doğrulama) yapmıyorsa bunu yaz ve eşit iş yapan ikinci bir C sürümüyle de ölç. KEMGU programının kendisi gereksiz kopya yapıyorsa (ör. her satırda `metin_kes`) programı düzelt ve iki sonucu ayrı ver.
5. Beş ek küçük iş: 1 GB'a kadar akışla dosya okuma, 10 milyon elemanlı dizi toplama, metin birleştirme, sözlük ekleme/arama, sıralama. Aynı yöntem.
6. Kapı: en çok 40 sn, süre EŞİĞİ OLMADAN; yalnız çıktı eşitliğini ve ayırma sayısı gibi kararlı sayaçları denetler. Ölçüm betiği ayrı, elle koşulur.
## B. C111-001
7. x86_64'te kabuktan ön planda açılan masaüstü kapandıktan sonra kalan 131.040 bayt: bir kerelik önbellek mi, her açılışta büyüyen sızıntı mı? 1, 10, 50 açılışla ölç; sahibini adresle bul. Büyüyorsa onar, büyümüyorsa kanıtıyla kapat. ARM64 ikizi.
## C. Kalan sabırsız kapılar
8. `docs/drivers/codex111_sureler.tsv`deki kalan duvar saati beklemeleri: yük altında payı 3 katın altında olabilecekleri ortak ilerleme yardımcısına geçir. Öncelik son takımda düşenler: `calistir_hizmet111` (sunucu 30 sn boş bağlantıyı kapatır), `calistir_girdi98` (`olcek-generic-llvm` süre eşiği; duvar saati yerine CPU süresi ya da talimat benzeri kararlı ölçü), `calistir_x86_surucu_seri`. Süreyi uzatmak onarım değildir; gerçek takılma en geç 60 sn'de kırmızı kalmalı.
9. Her geçirilen kapı yük altında 3 kez yeşil, eski sabotajı hâlâ kırmızı.
## D. Teslim
10. Kısa kapılar `test_tumu`ya (toplam en çok 60 sn); `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv`, kapı haritası; `calistir_uretilenler calistir_kapi_kayit calistir_belge_baglari calistir_paylasim_denetimi calistir_editor_gramer lint` yeşil. Windows'ta satır sonu `\r\n` olabilir.
11. `docs/drivers/codex112_ilerleme.md`, `docs/drivers/codex112_bulgular.md` (A'nın sonucu en üstte, tek tablo: neden, pay, kanıtlanmış kazanç, değişecek yer); taslak PR.
## E. Ek havuz (vakit kalırsa)
12. A'nın bulgularından programcıya kalan öğütleri `belgeler/kitap/`a kısa bir "hızlı program yazmak" bölümü olarak ekle; her öğüt ölçümle desteklenir, örnekleri kitap kapısında koşar.
