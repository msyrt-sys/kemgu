# CODEX GÖREVİ 103 — Aynı kullanıcı programı iki mimaride: ARM64 süreç uzayı ve sistem çağrıları

**1.0 ölçütü: H7 (ARM64) ve H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex103_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `origin/codex/dalga102`. İlk iş `git merge origin/entegre/100`. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 3 QEMU (ARM konukları KVM ile). Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`,
`tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C103-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex103_*`,
`test/kapi_haritasi.d/103-*.tsv`, `belgeler/` altındaki kullanım kılavuzları, `otomasyon/chatgpt/**`, üretilen haritalar.

## Durum
Dalga 102 ölçtü: ARM64'te kullanıcı süreci 64 KiB'lik özel alana sıkışık, `test/kullanici/masaustu.kem` 61 numaralı çağrıda duruyor. ARM64 masaüstü ayrı kodla (RAMFB) çalışıyor. İki kod tabanı 1.0'da taşınamaz.

## A. Süreç uzayı
1. ARM64 süreci x86 ile aynı biçimde kurulur: ELF bölümleri gerçek boylarıyla eşlenir (kod RX, veri RW, hiçbir sayfa W ve X birlikte değil), yığın ve yığın altı koruma sayfası, istekle büyüyen kullanıcı yığını (heap), çıkışta bütün çerçevelerin iadesi.
   Aynı ayırma ve sahiplik kodu iki mimaride ortaktır; mimariye özgü olan yalnız sayfa tablosu yazımı ve TLB geçersizleştirmesidir. Yüz aç-kapat turunda boş çerçeve sayısı başa döner. İki süreç birbirinin belleğini okuyamaz.
2. Süreç numarası, iş tablosu, zamanlama ve sinyal yolu x86'dakiyle aynı kaynaktan. Kendi kesmesinde kesilen süreç FP/SIMD durumunu korur (dalga 101 kuralı).
## B. Sistem çağrıları
3. Çağrı dağıtımı ortak dosyada; mimari yalnız kapıyı (SVC / SYSCALL), yazmaç düzenini ve kullanıcı işaretçisi denetimini sağlar. `codex102_bulgular.md`'deki tabloda "yok" görünen bütün çağrılar ARM64'te ya aynı anlamla çalışır ya da donanım gerekçesiyle belirli hata döner (sessizce 0 dönmez).
   Bozuk işaretçi, sayfa sınırını aşan tampon ve büyük boy her çağrıda denenir; çekirdek ayakta kalır.
4. `runtime/kullanici/x86_64/*` içinde mimariye bağlı olmayan her şey ortak dizine taşınır; ARM64 kullanıcı ELF'leri aynı kaynaktan derlenir. Taşınan satır sayısı yazılır.
## C. Programlar
5. `test/kullanici/*.kem` programlarının tamamı ARM64 ELF'i olarak derlenir ve dosya sisteminden çalışır. Her biri için aynı girdi ve aynı beklenen çıktı iki mimaride. Koşamayan program adı ve nedeniyle listelenir.
6. `masaustu.elf` ARM64'te EL0 süreci olarak açılır. Dalga 100 ve 102'nin altı uygulama senaryosu, on pencere ve yüz tur bu programla geçer. Geçince ARM64'e özgü masaüstü kodu (RAMFB uygulama işleyicileri) silinir; silinen satır sayısı yazılır. Geçmezse eski kod kalır, engel en küçük örnekle yazılır.
7. Kabuk: `baslat`, `bekle`, `isler`, `onplan`, `sonlandir`, boru ve yönlendirme ARM64'te gerçek süreçlerle çalışır (betik benzetimi kalkar). Dalga 102'nin ortak oturum betiği bu komutlarla genişler.
## D. Teslim
8. Kısa kapılar `test_tumu`ya (toplam artış en çok 4 dakika), uzunlar `test_surucu_genis`e. Yeni kapının `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı ve kapı haritası kaydı olur (`calistir_kapi_butcesi`, `calistir_kapi_kayit`). QEMU'suz makinede kapı "ATLANDI" der, düşmez.
   Her onarımın sabotajı tek betikte. ARM çekirdek kapıları (`calistir_kem_os_arm`, `calistir_bm_arm_gorev_bellek`, `calistir_bm_arm_es101`, `calistir_arm_masa_eslik`) ve x86 kabuk/masaüstü kapıları yeşil.
9. `docs/drivers/codex103_ilerleme.md`, `docs/drivers/codex103_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–9 bittiyse)
1. ARM64'te konukta KEMGU derleyicisi: `kemgu --check` ve `--llvm` gerçek süreç olarak, 1 MiB'a kadar kaynakla (bugün 512 bayt sınırı var). 2. ARM64'te ağ programları (`ping`, `nc`, `indir`, `sunucu`) x86 betiğiyle. 3. İki mimaride süreç açma süresi ve bellek kullanımı yan yana.
