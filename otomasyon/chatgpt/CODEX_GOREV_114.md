# CODEX GÖREVİ 114 — Tam takımın harcadığı işlemci süresini yarıya indir, hiçbir denetimi kaybetmeden

**1.0 ölçütü: H5, H6 (kabul koşuları) ve bütün ölçütlerin kanıtı olan kapılar** (`belgeler/KEMGU_1.0_Hedefi.md`; numara uymuyorsa belgedeki karşılığını yaz). Ölçüte bağlanamayan fikir `codex114_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga114` dalının ilk commit'i (`entegre/114`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ** (yük 45–60, 20 çekirdek): aynı anda en çok 3 QEMU, `make` en çok -j3. Dalga 109 `kc109`da çalışıyor; o ağaca dokunma. Tam takım KOŞMA. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C114-xxx** kaydı olur.

**KAPSAM:** `test/*_harness.sh`, `test/*.py`, `test/*.awk`, `test/olcum/**` (bütçe eşiği YÜKSELTİLMEZ), `Makefile` (yalnız çekirdek derleme ve kapı kuralları), `tools/derleme/**`, `test/dilsinama/**`, `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `test/kapi_haritasi.d/114-*.tsv`, `tests/drivers/mk/114-*.mk`, `docs/drivers/codex114_*`, `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölç (önce)
Darboğaz işlemci: 20 çekirdek paylaşımlı, takım -j10 ile 58 dk, verim %94,6. Beklemeler değil, harcanan CPU önemli. Son takımın kaydı `/home/msyrt/te112_tumu_kopya.log` (en yavaşlar: `bm_x86_boru` 17:49, `kem_os_arm_ag` 15:05, `cekirdek_onbellek` 10:52, `bm_x86_duzenle` 10:47, `kem_os_pc_matris_gpt/mbr` ~10:30, `bm_x86_ekran_fare_bolum_ps2` 9:32, `bm_x86_smp_kilit` 8:55, `bm_x86_uefi_kabuk` 8:00).
1. En pahalı 40 kapının her biri için CPU dökümü: birleşik kaynağı kurma, KEMGU → IR, clang, bağlama, imaj hazırlama, QEMU, denetim. Kapı başına kaç kez çekirdek derleniyor, kaçı başka bir kapının ya da sabotajın aynısı? Tablo `docs/drivers/codex114_dokum.tsv`. Tahmin değil, ölçüm (`wait4` / `/usr/bin/time`).
## B. Azalt (ana teslim)
2. Sabotaj derlemeleri: `tests/qemu/gorev_bellek_kahin.py`deki `kucult` ulaşılmayan çekirdeği atıyor (IR 9 MB → 0,4 MB, clang 40 sn → 2 sn). Aynı yolu çekirdeğin küçük bir parçasını sınayan öteki kâhinlere ortak yardımcı olarak taşı. Tuzaklar orada yazılı: asm'den adla erişilen simgeler korunur, küçültülmüş IR'da LLVM `calloc` üretebilir (`"no-builtin-calloc"`).
3. Aynı girdinin (kaynak + bayrak + derleyici karması) nesnesini paylaş: var olan çekirdek önbelleği (`calistir_cekirdek_onbellek`, `test/cekirdek_onbellek_harness.sh`) hangi kapılarda kullanılmıyor? Karma TÜM girdiyi kapsar; bayat nesne yanlış yeşil verir, o yüzden her yeni kullanım için "bir bayt değişince yeniden derlenir" sabotajı.
4. Yalnız davranış sınayan sabotajlarda `-O0`/`-O1` yeterse kullan; zamanlama, kesme ya da kod boyu sınayanlarda `-O2` kalır (hangisi olduğunu yaz).
5. Aynı imajla art arda açılan QEMU oturumlarını tek açılışta birleştir; oturumlar birbirinin durumundan etkilenmediği gösterilirse. Boşta dönen konuk varsa (HLT/WFI yok) onar.
6. Aynı şeyi iki kez sınayan kapı bulursan SİLME: `codex114_bulgular.md`ye kanıtıyla yaz (hangi satır hangi kapıda zaten denetleniyor), Claude karar verir.
## C. Kanıtla
7. Değiştirdiğin her kapı için: önce/sonra CPU ve duvar süresi; eski sabotajlarının HEPSİ hâlâ kırmızı; yeni yolun kendisine bir sabotaj (yanlış nesne, eksik simge). Bir denetim satırı kaybolmaz: kapının çıktı satırlarını önce/sonra karşılaştır.
8. Hedef: en pahalı 40 kapının toplam CPU'su en az %50 az. Ulaşamazsan nedenini ve kalan payı yaz.
9. x86 ve ARM ikisi; önbelleksiz ilk koşu da (temiz `build/`) kırmızı vermemeli. Windows CI'da QEMU yok; harness'lar orada da çalışır, yol ve satır sonu varsayma.
## D. Teslim
10. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi calistir_editor_gramer lint` yeşil; `tools/kosucu/bellek.tsv` ve süre tahminleri yenilenmiş.
11. `docs/drivers/codex114_ilerleme.md`, `docs/drivers/codex114_bulgular.md` (en üstte tablo: kapı, önce, sonra, ne değişti); taslak PR.
## E. Ek havuz (vakit kalırsa)
12. 41–100. sıradaki kapılar için aynı iş; `build/` büyümesini de azalt.
