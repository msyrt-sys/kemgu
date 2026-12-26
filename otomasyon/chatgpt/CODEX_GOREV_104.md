# CODEX GÖREVİ 104 — ARM64 masaüstü tek kod tabanında: ayarlar, ağ ve eski kodun kalkması

**1.0 ölçütü: H7 (ARM64) ve H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex104_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `origin/codex/dalga103`. İlk iş `git merge origin/h4/varsayilan` (derleyici ve tohum yenilendi; çakışan üretilen dosyayı üreticiyle yenile, elle birleştirme). Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 3 QEMU (ARM konukları KVM ile). Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`,
`tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C104-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex104_*`,
`test/kapi_haritasi.d/104-*.tsv`, `belgeler/` altındaki kullanım kılavuzları, `otomasyon/chatgpt/**`, üretilen haritalar.

## Durum
Dalga 103 ölçtü: 74 kullanıcı programı iki mimaride derleniyor, 64'ünün çıktısı aynı. `masaustu.elf` ARM64'te EL0 süreci olarak altı uygulama, on pencere ve yüz turu geçti. Eski RAMFB masaüstü yalnız ayarlar kalıcı olmadığı için duruyor (`sis_masa_ayar_yaz` -95). Ağ çağrıları (73, 75, 77–79, 82–84, 86–88) ELF süreçlerinde -95.

## A. Ayarlar ve kilit
1. 105–112 arasında donanıma bağlı olmayan çağrılar (masaüstü ayarı oku/yaz, kilit, ekran ayarı) iki mimaride aynı ortak koddan çalışır. ARM64 ayar bölümünü kurulu diskten okur; yazma sırasında güç kesilmesi x86'daki kuralla (eski ya da yeni ayar, asla yarım) sınanır.
   Donanım gerektirenler (GOP kip değiştirme, x86 güç) gerekçeli hata döner ve kılavuzda yazar.
2. Ayar yazılır, konuk kapatılır, yeniden açılır: tema, saat dilimi, klavye düzeni ve pencere yerleri geri gelir. İki mimaride aynı senaryo betiği.
## B. Eski masaüstünün kalkması
3. Dalga 100 ve 102'nin bütün masaüstü senaryoları (`masa100.py`, `masa102.py`) ARM64'te `masaustu.elf` ile geçer. Sonra ARM64'e özgü RAMFB uygulama işleyicileri silinir; silinen satır sayısı ve kalan mimariye özgü satır sayısı yazılır. Geçmeyen senaryo varsa eski kod kalır ve engel en küçük örnekle yazılır.
4. ARM64 açılışında masaüstü x86'daki gibi kendiliğinden gelir; seri kabuk yolu ayrıca çalışır. Kılavuzdaki komutlar iki mimaride aynıdır (`calistir_kurulum_komutlari`, kılavuz oturumu).
## C. Ağ
5. ELF süreçleri için soket çağrıları iki mimaride ortak dağıtıcıdan: `cozumle`, `ping`, `nc`, `indir`, `sunucu` ARM64'te x86 betiğiyle geçer. Süreç ölünce soketleri ve portları iade edilir (100 aç-öldür turu, açık soket sayısı başa döner). Yalnız QEMU kullanıcı ağı ve konuklar arası soket; dış ağa çıkış YOK.
6. Dalga 103'ün on farklı programı tek tek kapanır: grafik ya da tuş isteyenler girdisi betikten verilerek karşılaştırılır. Tablo 74/74 olur ya da kalan her satırın nedeni ölçümle yazılır.
## D. Süreç yönetiminin ortaklaşması
7. x86 ve ARM64 iş tablosu, zamanlayıcı seçimi ve sahiplik kaydı tek dosyadan; mimaride yalnız bağlam değiştirme ve sayfa tablosu kalır. Bir turda en çok bir alt sistem taşı, her taşımadan sonra iki mimarinin süreç kapıları yeşil. Kısmen kalırsa kalan ayrı satırların listesi yazılır.
8. Süreç açma süresi, süreç başına çerçeve sayısı ve ilk pencere süresi iki mimaride yan yana ölçülür (en az 20 örnek, ortanca ve en kötü).
## E. Teslim
9. Kısa kapılar `test_tumu`ya (toplam artış en çok 4 dakika), uzunlar `test_surucu_genis`e. Yeni kapının `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı ve kapı haritası kaydı olur (`calistir_kapi_butcesi`, `calistir_kapi_kayit`). QEMU'suz makinede kapı "ATLANDI" der, düşmez. Her onarımın sabotajı tek betikte.
   ARM çekirdek kapıları (`calistir_kem_os_arm`, `calistir_bm_arm_gorev_bellek`, `calistir_bm_arm_es101`, `calistir_arm_masa_eslik`, dalga 103 kapıları) ve x86 kabuk/masaüstü kapıları yeşil.
10. `docs/drivers/codex104_ilerleme.md`, `docs/drivers/codex104_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. ARM64 konuğunda `kemgu --check` ve `--llvm` gerçek süreç olarak, 1 MiB'a kadar kaynakla. 2. İki mimaride 2 saatlik karışık masaüstü + ağ yükü, bellek eğimi. 3. ARM64'te yazdırılabilir çekirdek panik ekranı x86 ile aynı biçimde.
