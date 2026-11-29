# CODEX GÖREVİ 20 — ARM: gerçek çekirdekte kilit/TLB kanıtları · ARM dosya sistemi ve ABI v2 · Spark için E1 hazırlığı

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5; yeniden oku). Aşağıdaki
**izin genişletmesi** bunun tek istisnasıdır. Ayrıca şunlar geçerlidir:
- Dalga 6'nın gerçek QEMU kâhin kuralı (`CODEX_GOREV_6.md` §0).
- Dalga 18'in test altyapısı kuralları: `test/calisma_dizini.sh`, `test/kapi_butce.tsv`, `test/kapi_haritasi.tsv`
  (`python3 tools/kapi/kapi_haritasi.py --yaz`).
- Dalga 19'un ARM yürütücüsü kuralları: `tools/qemu_arm.py`, `KEMGU_ARM_HIZ=auto|tcg|kvm`.

Soru sorma, durma. 60 dakika ilerleme olmazsa takılmayı kaydet ve sonraki bölüme geç.

## ⏱ Çalışma biçimi — bu dalga da uzundur
- **On sekiz bölüm var, hepsi zorunlu ve sırayla yapılır.**
  - Bölüm 1-5: KVM'de gerçek çekirdek kanıtları.
  - Bölüm 6-11: ARM depolama, dosya sistemi ve ABI v2.
  - Bölüm 12-14: Spark için E1 hazırlığı.
  - Bölüm 15-18: kalanlar, regresyon ve belgeler.
  - **30 saat ve üstü normaldir.**
- Bir bölüm bitince durma; rapor yazıp bekleme, onay isteme, sonraki bölüme geç.
- Her bölümün sonunda üç şey yap:
  1. O bölümün kapılarını ve sabotajlarını koş.
  2. Ayrı commit at: `SURUCU(codex): Dalga 20 bölüm N — ...` ya da `ALTYAPI(codex): Dalga 20 bölüm N — ...`.
  3. `codex20_ilerleme.md`'ye kısa not yaz: yapılan, ölçümler, sabotaj sonuçları, süre.
- Gerçekten takılırsan (60 dk ilerleme yok): `codex20_bulgular.md`'ye yaz, yapılabilen kısmı kapılı bırak, geç.
- Her 5 bölümde bir (5, 10, 15) ara regresyon koş: `make -j10 --output-sync=target test_tumu`. Kırmızı varsa
  sonraki bölüme geçmeden kökünü bul.
- **Her sabotajı gerçekten uygula ve çıktısını yaz.** Uygulamadığın sabotajı AÇIKÇA yaz; "benzer bir sabotaj"
  ile değiştirme. Sabotaj sessiz kalırsa önce korpusu ve kâhini şüpheli say: dalga 17-19'da korunan şekli
  korpus üretmiyordu ya da ölçüm yanlış yerdeydi.
- Draft PR'ı yalnız on sekiz bölüm bittikten (ya da her biri için takılma notu yazıldıktan) sonra aç.
- PR açıldıktan sonra son commit'i değiştirip zorla gönderme; ek değişiklik yeni commit olur.

---

## 0. Hedef

**(A) KVM'de gerçek çekirdek kanıtları (Bölüm 1-5).**
- **Neden KVM:** konuğun EL1 TLB'si ve çekirdekleri gerçek donanımdır. Bu yüzden TCG'nin göremediği iki sınıf
  burada ölçülebilir: zayıf sıralama ve TLB tutarlılığı.
- **Neyi kanıtlamaz:** KVM, D-490'ın önbellek bakımı sorusunu kanıtlamaz. FEAT_S2FWB ikinci aşamada bellek
  niteliklerini eşitler (dalga 19 Bölüm 7 ölçtü).
- **Bu dalgada yapılacaklar:**
  - Eski C MCS örneğinin yük altındaki askısının kökünü bul ve onar.
  - Çekirdek kilitlerinin aşırı abonelikte (vCPU > ana makine CPU'su) ilerlediğini kanıtla.
  - Yerel ve yayınlı TLB geçersizlemesinin farkını **canlı** göster.
  - Tam OS'nin EL2 girişini onar.

**(B) ARM depolama, dosya sistemi ve ABI v2 (Bölüm 6-11).**
- **Bugünkü fark:** x86'da GPT/MBR, FAT32, VFS, süreç başına fd tablosu ve ABI v2 (40-56) var. ARM'de ise yalnız
  virtio-blk üstünde `minifs` var; dosya çağrıları yol tabanlıdır (17/18).
- **Bu dalgada yapılacaklar:**
  - Mimariden bağımsız blok/FAT32/VFS kodunu ARM'e bağla.
  - ARM'e x86 ile **aynı numaralı** ABI v2 dosya çağrılarını ve süreç başına fd tablosunu ekle.
  - Yalıtımı ve çok çekirdekli dosya erişimini kanıtla.

**(C) Spark için E1 hazırlığı (Bölüm 12-14).**
- **Amaç:** D-490'ın fiziksel ölçümü Mehmet'in elinde. Bu dalga onun önündeki yazılım engellerini kaldırır.
- **Bu dalgada yapılacaklar:**
  - Kartın UART'ını, bellek ve PSCI bilgisini root gerektirmeyen kaynaklardan ölç.
  - `smp_queue_arm` için Spark'a göre kurulan bir imaj hedefi yaz (16550 MMIO32 UART).
  - Konaktan doğrulanabilen her şeyi kapıya bağla.
- **Yapma:** fiziksel açılış, `kexec` ve root gerektiren işlem.

**(D) Kalanlar (Bölüm 15-18).**
- FAT32 bağlama sürüm sayacı (D(1b)).
- H13r'nin üç açık koruma kaldırma sabotajı.
- Eski TCG tarifinde kalan altı ağ tarama hedefi.
- Regresyon ve belgeler.

**Kapsam DIŞI:**
- ARM'de ACPI yorumlayıcısı ve ITS/LPI/MSI.
- ARM ekran, klavye, fare ve USB.
- x86 değişiklikleri; istisnası Bölüm 7'deki ortaklaştırma ve paylaşılan sürücüler.
- Derleyici ve E4k.
- Fiziksel makine koşumları.

---

## 1. Bugünkü durum (Claude ölçtü — varsayma, yine de kendin doğrula)

### Makine (2026-11-29)
- DGX Spark, 20 mantıksal CPU (Cortex-X925 + Cortex-A725), QEMU 8.2.2, `/dev/kvm` var.
  KVM yalnız GICv3 öykünür.
- ⚠ **QEMU soket yolu sınırı:** Claude, #288'i 97 karakterlik bir worktree yolunda koştuğunda ~90 QEMU kapısı
  1 saniyede düştü. Sebep: QMP unix soketi `sun_path` (108 bayt) sınırını aşıyordu.
  - Worktree'yi KISA yola aç (`../kemgu-codex20`).
  - Yeni kâhin yazıyorsan soket yolunu uzun bir `build/...` alt dizinine koyma.
- ⚠ **`selfhost/konak.kem` derlemede üretilir** (`.gitignore`'da).
  - Temiz bir worktree'de önce `make` koşmadan `make test_tumu_olcum` koşarsan iki kapı düşer:
    `calistir_codegen_bootstrap` ve `calistir_kem_malloc_kompozisyon`. Sebep: ikisi de bu dosyaya bağımlılık
    tanımlamıyor.
  - Bu kusur Claude'un (Makefile'ın derleyici bölümü); sen `make` ile başla.

### MCS kilit örneği (`test/bare_metal/smp_mcs_arm.c`) — dalga 19'un açık bıraktığı
Ölçümler (Claude, KVM, GICv3, `-smp 2`, boş makine):
- **Serbest yerleşim:** 20 turda **20/20 OK** (`sayac=10000`, çekirdek başına 5000).
- **Sabitlenmiş yerleşim:** iki vCPU tek ana makine CPU'suna sabitlendi
  (`taskset -c 8 make calistir_smp_mcs_test_arm`). 10 turun **6'sında** konuk 20 saniyelik üst sınırda
  hiçbir son satır basmadı (`ARM QEMU hata: Beklenen seri satırı gelmedi`); kalan 4 tur OK.
- **Dalga 19'un ölçümü:** yük altında `SMP MCS FAIL sayac=9875`, çekirdek başına 5000 ve 4874.
  Bir çekirdek **erken bitirmiş**, yani sayaç kaybı değil, döngüden çıkış.
- **Dosyanın yapısı:**
  - Spin'ler sınırlı ve zaman aşımında `break` ediyor (`mcs_kilitle`/`mcs_ac` 0 döndürür).
  - Bekleme `yield` ile yapılıyor. KVM'de `yield` tuzaklanmaz, `WFE` tuzaklanabilir.
  - Çekirdek 1 MMU kapalı, çekirdek 0 MMU açık çalışıyor. Paylaşılan her erişimin çevresinde
    `dc ivac/civac` var.
- **Claude'un hipotezi (DOĞRULANMADI):** kilit tutan vCPU önalınınca bekleyen vCPU zaman dilimini spin'de
  harcıyor. Sınırlı spin zaman aşımına düşüyor ya da tur 20 saniyeye sığmıyor. Bu bir sıralama hatası değil.
  - Eski "bellek niteliği uyuşmazlığı" açıklaması KVM'de zayıf, çünkü konukta FWB=1 ölçüldü.
  - Sınıflandırmayı sen ölçerek yap (Bölüm 2).

### ARM dosya sistemi bugün
- `test/ornekler/kem_os.kem` [6] virtio-blk sektör yaz→oku eşitliği ve [7] `minifs` (`kem_minifs.kem`) var.
- Kullanıcı çağrıları 17/18 (`eski_dosya_yaz/oku`, NUL sonlu ad, 512 bayt). ARM'de süreç başına fd tablosu yok.
- x86 ABI v2 (40-56: `ac/kapat/oku/yaz/konumla/bilgi/dizin_oku/olustur_dizin/sil/sil_dizin/yeniden_adlandir/`
  `calisma_dizini_*/esitle/...`) yalnız x86_64'te (`belgeler/KEMGU_OS_Syscall_ABI.md`).
- FAT32 ve blok katmanı `drivers/fs/*.kem` ve `drivers/blok/*.kem` altında. VFS ise
  `test/ornekler/kem_os_x86_vfs_ortak.kem` içinde; adı x86, ama içeriğinin ne kadarının mimariye bağlı olduğu
  ÖLÇÜLMEDİ (Bölüm 7).

### Spark donanımı (E1) — root gerektirmeyen kaynaklardan
- Aygıt ağacı YOK (`/proc/device-tree` ve `/sys/firmware/devicetree` yok). Kart **ACPI** ile açılıyor.
  `/sys/firmware/acpi/tables/` altında SPCR, DBG2, APIC (MADT), GTDT, PPTT, IORT, MCFG var.
  Tablolar `-r-------- root`, yani okunamıyor.
- **`/proc/cmdline` herkese açık ve şunu içeriyor:**
  `earlycon=uart,mmio32,0x16A00000 console=tty0 console=ttyS0,921600`.
  - UART tabanı **0x16A00000**.
  - **16550 sınıfı, 32 bit yazmaç adımı** (`mmio32` → yazmaç kayması 2).
  - Hız **921600**.
  - Bu, LOOP E1a'nın sorusunun yanıtıdır. Kendin yeniden oku ve kaynağını yaz.
- Depodaki 16550 sürücüsü (`runtime/kdl_runtime_uart_16550.c`) **yalnız x86 port G/Ç**'dir (`#error` ile ARM'i
  reddeder). ARM için MMIO32 bir sürücü yok.
- Bilinmeyenler: RAM tabanı (`/proc/iomem` root olmadan sıfır gösterir), PSCI çağrı yöntemi (FADT, root) ve
  ikincil çekirdeklerin MPIDR değerleri (MADT, root). Root gerektirmeyen bir kaynak bulursan kullan;
  bulamazsan Mehmet'in koşacağı **tek satırlık** okuma komutlarını belgeye yaz (sudo'yu SEN koşma).

### Dalga 19'dan kalan açıklar (`otomasyon/chatgpt/codex19_bulgular.md`)
- **EL2 girişli tam OS:** MMU fazında eşzamanlı istisna aldı. Yalnız duman imajı EL2'de geçiyor. Fiziksel kart
  büyük olasılıkla EL2'de açılır (ölç ya da belgele).
- **Yerel TLBI:** yalnız statik komut denetiminde reddedildi. Eski çeviriyle canlı erişim KVM'de ölçülmedi.
- **D(1b):** `bagla --yazilabilir` sürüm sayacını artırmıyor; önbellek tek `FatSektor` ömrüyle sınırlı.
- **H13r:** "Üç koruma kaldırma sabotajı açık" (`belgeler/KEMGU_OS_Donanim_Yol_Haritasi.md`).
- **Altı ağ hedefi eski TCG tarifinde:** ARP taraması, port taraması, ping taraması, iki keşif kabuğu,
  birleşik pentest kabuğu.

---

## 2. Ön koşul ve çalışma alanı
```bash
cd /home/msyrt/Desktop/kemgu && git fetch origin
git log origin/main --oneline | grep -E "D-817" | head -2   # yoksa 5 dk'da bir, en çok 2 sa; sonra DUR, kaydet
git worktree add ../kemgu-codex20 -b codex/arm-fs-dalga20 origin/main && cd ../kemgu-codex20
make -j10                                                # konak.kem dahil (§1)
make -j10 --output-sync=target test_tumu_olcum          # TABAN: build/zaman_raporu.txt'yi codex20_bulgular.md'ye kopyala
date > otomasyon/chatgpt/codex20_ilerleme.md
```
- Tek dal, tek draft PR.
- ⚠ Claude bu dalga sırasında derleyicide çalışır (ayrık derleme D7c-f, LOOP G maddeleri). **Dalını dalga
  ortasında main ile birleştirme**; Claude entegrasyonda birleştirir.
- Tam takımı her zaman `-j10 --output-sync=target` ile koş.

---

## 3. Okunacaklar
- `LOOP.md` D-813..D-817 (özellikle D-815 ve D-816).
  - D-815: Windows'ta UTF-8 olmayan komut satırı.
  - D-816: `mingw32-make` tarifinde UTF-8 desen. **Makefile tariflerinde ASCII olmayan karakteri yalnız
    `echo` metninde kullan.**
- `otomasyon/chatgpt/codex19_bulgular.md`, `codex19_ilerleme.md`.
- Belgeler:
  - `belgeler/KEMGU_OS_ARM_SMP.md`, `KEMGU_OS_Syscall_ABI.md`, `KEMGU_OS_Mimari.md`
  - `KEMGU_OS_Sabotaj_Envanteri.md`, `KEMGU_Test_Altyapisi.md`, `KEMGU_OS_Donanim_Yol_Haritasi.md`
  - `ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`
- Kaynaklar:
  - `test/bare_metal/smp_mcs_arm.c`, `smp_queue_arm.c`
  - `runtime/mimari/arm64/*.kem` (özellikle `kem_kilit_hw.kem`, `kem_tlb_hw.kem`)
  - `boot/start_aarch64.S`
  - `test/ornekler/kem_os.kem`, `kem_os_x86_vfs_ortak.kem`
  - `drivers/{blok,fs,virtio}/*.kem`, `kem_minifs.kem`
- ARM ARM (DDI 0487):
  - B2: bellek modeli, `WFE/SEV`, olay yazmacı ve özel izleyici temizlenince olay üretimi.
  - D8: TLB bakımı, `TLBI VAE1` / `VAE1IS`, `DSB ISH`.
  - D1: EL2→EL1 geçişi (`HCR_EL2.RW`, `SPSR_EL2`, `ELR_EL2`, `SCTLR_EL1` başlangıç değeri, `CNTHCTL_EL2`,
    `CPTR_EL2`).
- ACPI 6.x: SPCR (arayüz tipi, adres alanı, erişim genişliği), MADT GICC (MPIDR), FADT ARM boot flags (PSCI,
  HVC/SMC).

---

## 4. İzin genişletmesi (yalnız bu dosyalarda)

**Gerçek çekirdek kanıtları (Bölüm 1-5):**
- `test/bare_metal/smp_mcs_arm.c`: Bölüm 2'nin onarımı.
- Yeni `test/bare_metal/*_arm.c` deney dosyaları: Bölüm 3-4 deney imajları için. Mevcut dosyaları değiştirme.
- `runtime/mimari/arm64/kem_kilit_hw.kem` ve `kem_tlb_hw.kem`.
- `boot/start_aarch64.S`: YALNIZ EL2→EL1 geçiş yolu (Bölüm 5). EL1 giriş yolunun davranışı DEĞİŞMEZ.
**ARM dosya sistemi ve ABI v2 (Bölüm 6-11):**
- `drivers/{blok,fs,virtio,ortak}/*.kem`, `tests/drivers/{blok,fs,virtio}/*`.
- `test/ornekler/kem_os*.kem`. `kem_os_x86_vfs_ortak.kem` mimariden bağımsız kısmı ayrı bir dosyaya
  taşınabilir; x86 davranışı birebir kalır.
- `runtime/mimari/arm64/*.kem` (sistem çağrısı dağıtıcısı, süreç kaydı, fd tablosu).
- `runtime/kem_minifs.kem`: yalnız bağlama noktası seçimi gerekiyorsa.
- `test/kullanici/*.kem`.
**E1 hazırlığı (Bölüm 12-14):**
- Yeni `runtime/kdl_runtime_uart_16550_mmio.c`: ARM, MMIO, yazmaç kayması parametreli. Mevcut
  `kdl_runtime_uart_16550.c` ve `kdl_runtime_uart_pl011.c` DEĞİŞMEZ.
- Yeni Makefile hedefi ve `belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`.
**Ortak:**
- Makefile'ın ARM/OS hedefleri, `test/*.sh`, `tests/qemu/*`, `tools/qemu_arm.py`.
- `test/kapi_butce.tsv`, `test/kapi_haritasi.tsv`.
- `belgeler/KEMGU_OS_*.md`, `KEMGU_Test_Altyapisi.md`, `KEMGU_OS_Donanim_Yol_Haritasi.md`.

**YASAK:**
- `src/`, `selfhost/`, `linker/`, `boot/efi/`.
- Mevcut runtime C dosyaları (yukarıdaki yeni dosya hariç) ve `runtime/kem_heap.kem`'in algoritması.
- `runtime/kem_dizi_genis.kem`, `runtime/mimari/x86_64/kem_gc_yurut.kem`.
- Makefile'ın derleyici bölümü (`konak.kem`, `codegen`, `checker_diff`, self-host kapıları).
- `.github/workflows/ci.yml`.
- `sudo`, `kexec`, root ile okuma ya da yazma.

Derleyici hatası bulursan `codex20_bulgular.md`'ye C20-xxx olarak yaz: küçük tekrar üretimi, C ve self-host
komutu, beklenen/gerçek sonuç; sonra dolan. Muafiyet listelerine satır EKLEME.

---

## 5. Tasarım ilkeleri (önceki dalgalarınkiler geçerli, ek olarak)
1. **KVM kanıtı ile TCG kanıtı ayrı yazılır.** Her kapı iki hızlandırıcıda da yeşil olmalı. KVM'ye özgü bir
   ölçüm (TLB, aşırı abonelik) TCG'de anlamsızsa, kâhin TCG'de bunu açıkça yazıp **o ölçümü** atlar; kapının
   geri kalanı koşar. Sessiz atlama yok.
2. **İlerleme bir kanıttır, zaman aşımı değil.**
   - Kilit testlerinde "bitti" yetmez. Her çekirdeğin ilerlemesi QMP ile ve konuğun kendi sayacıyla bağımsız
     ölçülür.
   - Sınırlı spin'in zaman aşımı **hata** olarak raporlanır, sessiz `break` değil.
3. **Bekleme olay tabanlıdır.** Konuk bekleyişleri `WFE` + açık `SEV` ile yapılabilir. Bu bir tasarım
   seçimidir; seçtiğin biçimin gerekçesini ve KVM'deki tuzaklanma davranışını ölçerek yaz.
4. **Ortaklaştırma davranışı değiştirmez.** x86 VFS/FAT32 kodu ortak dosyaya taşınırken bütün x86 kapıları
   birebir yeşil kalır. Ölç: taşınmadan önce ve sonra aynı kapı listesi, aynı heap ve çerçeve sayıları.
5. **ABI tek tablodur.**
   - ARM'deki v2 çağrıları x86 ile aynı numara, aynı anlam ve aynı hata kodlarıdır.
   - Yalnız argüman yazmaçları mimariye göre değişir; bunu `KEMGU_OS_Syscall_ABI.md`'ye yaz.
   - `tests/qemu/surec_abi.py` iki mimariyi de kapsar.
   - Eski 17/18 çağrıları geriye uyumlu kalır.
6. **E1 için konak doğrulaması dürüsttür.** Gerçek kart olmadan yalnız şunlar kanıtlanabilir: imaj doğru
   adresleri taşıyor (`llvm-objdump`), UART kodu doğru yazmaç adımını kullanıyor (host mock) ve QEMU'daki
   mevcut PL011 yolu bozulmadı. "Spark'ta çalışır" deme.
7. Tek çekirdekte ve TCG GICv2'de mevcut bütün ARM kapıları birebir yeşil kalır.

---

## 6. İş listesi — on sekiz bölüm, HEPSİ zorunlu, sırayla

### Bölüm 1 — Taban
- **Tam takım iki kez:** `KEMGU_ARM_HIZ=kvm` ve `KEMGU_ARM_HIZ=tcg`. Süre tablosu.
- **§1'deki MCS ölçümlerini kendin tekrarla:** serbest × 20 ve `taskset -c N` sabitlenmiş × 20. Askıda kalan
  turda konuğun durumunu **QMP ile** oku:
  - Her CPU'nun PC'si.
  - `mcs_tail`, düğümlerin `locked`/`next` alanları.
  - `sayac`, çekirdek başına iş sayıları.
- ARM dosya çağrıları envanteri: 17/18'i kullanan kullanıcı programları ve kapıları.
- Sabotaj: yok (ölçüm bölümü).

### Bölüm 2 — MCS askısının kökü ve onarımı
- **Sınıflandır (ölçerek):**
  - (a) İlerleme var ama zaman dilimi spin'de harcanıyor (önalınan kilit tutucu).
  - (b) Uyandırma kayboluyor: `locked` yazıldı ama bekleyen görmüyor.
  - (c) Sıralama: aynı anda iki sahip.
  - (d) Başka.
  - Her sınıf için ayırt edici gözlemi yaz.
- **Onar:** sınırlı spin'in zaman aşımı rapor edilsin, sessizce erken bitmesin. Bekleme yöntemini gerekçeli
  seç.
  - Çekirdek 1'in MMU kapalı çalışmasını değiştirmek gerekiyorsa gerekçesini yaz.
  - **D-490 için:** bariyer satırlarının (`dc civac/ivac`, `dsb sy`) yeri ve sayısı belgelenmiş durumda
    (`ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`). Değiştirirsen listeyi güncelle ve sayım komutunu yeniden
    doğrula.
- **Kapı:** serbest × 100 ve sabitlenmiş × 100, KVM ve TCG'de, hepsi `sayac=10000` ve çekirdek başına 5000.
- **Sabotaj:**
  - Edinme bariyerini kaldır (`dmb ish` acquire) → KVM'de 100 turda en az bir sayım hatası ya da iki sahip.
    Sessiz kalırsa yaz (TCG modellemez; KVM'de de görülmeyebilir).
  - Zaman aşımı raporunu kaldır → askı yeniden sessiz erken bitişe döner, kâhin yakalar.

### Bölüm 3 — Çekirdek kilitlerinin aşırı abonelikte ilerlemesi
- **Kurulum:** `calistir_arm_smp_kilit`'in bilet kilidi, 8 vCPU'yu 2 ana makine CPU'suna sabitleyerek koşar
  (`taskset -c 8,9`).
- **Ölçümler:**
  - Her çekirdeğin ilerlemesi, toplam süre ve en uzun bekleme (CNTVCT).
  - QMP'nin bağımsız sayımı.
- **Onar:** bilet kilidi aşırı abonelikte takılıyorsa ya da süre ölçülemeyecek kadar uzuyorsa düzelt
  (`WFE`/`SEV`, `ICC` önceliği). FIFO sırası korunur.
- **Kapı:** sabitlenmiş KVM 8 vCPU × 20 tur: hepsi tamam, kayıp sıfır, süre bütçede (ölçülerek seçilen sınır).
- **Sabotaj:** bilet kilidinin bırakma `STLR`'sini sıradan `STR` yap → kayıp ya da sıra hatası. Sessizse yaz.

### Bölüm 4 — Canlı TLB tutarlılığı deneyi (KVM)
- **Deney imajı:** çekirdek A bir sayfayı eşler, çekirdek B onu okuyup TLB'ye alır. Ardından A eşlemeyi
  değiştirir (aynı VA, farklı çerçeve) ve:
  - **(i) Temiz imaj:** `TLBI VAE1IS` + `DSB ISH` yapar. B yeni çerçeveyi görmeli.
  - **(ii) Sabotajlı imaj:** yalnız yerel `TLBI VAE1` yapar. B'nin eski çerçeveden okuyup okumadığı sayılır.
- **Koşum:** 1000 tur, temiz ve sabotajlı, KVM'de.
- **Sonucu yorumlama:**
  - Sabotajlı imajda eski okuma ≥ 1 gözlenirse: bu, **TLB yayınının gerekli olduğunun gerçek donanım
    kanıtıdır**. Kapıya bağla: temiz imaj 0 eski okuma, sabotajlı imaj ≥ 1, ikisi aynı ELF tarifiyle.
  - Hiç gözlenmezse: **kapı EKLEME** (D-490: kanıtlamayan kapı eklenmez). Sonucu ve olası sebebi (TLB boyutu,
    zamanlama, KVM'nin TLBI'yı tuzaklaması) `codex20_bulgular.md`'ye yaz.
- TCG'de bu deney anlamsızdır; açıkça yaz.

### Bölüm 5 — EL2 girişli tam OS
- **Yeniden üret:** TCG `-M virt,virtualization=on` ile dalga 19'daki MMU fazı istisnasını yeniden üret. ESR,
  FAR ve ELR'yi kaydet.
- **Onar:** EL2→EL1 geçişini düzelt. Muhtemel eksikler:
  - `HCR_EL2.RW`
  - `CNTHCTL_EL2`/`CNTVOFF_EL2`
  - `CPTR_EL2` (FP)
  - `SCTLR_EL1`'in bilinen başlangıç değeri
  - `VTTBR`
  - Kök **ölçülerek** bulunur.
- **Kapı:** `calistir_kem_os_arm` EL2 girişiyle (TCG v2 ve v3) bütün fazlar. EL1 girişi birebir yeşil.
- **Sabotaj:** geçişten `HCR_EL2.RW`'yi kaldır → kırmızı.

### Bölüm 6 — ARM blok katmanı
- **Bağla:** `drivers/blok` (bölüm tablosu GPT/MBR) ARM'e, virtio-blk (virtio-mmio) üstünde.
- **Kapı:** host'ta `sgdisk`/`mkfs.fat` (yoksa kendi biçimleyicin) ile hazırlanan GPT ve MBR diskleri. Konuk
  bölümleri listeler; host aynı listeyi bağımsız çıkarır.
- **Sabotaj:** GPT başlık CRC denetimini kaldır → bozuk başlıklı disk kabul edilir, kâhin yakalar.

### Bölüm 7 — VFS ortaklaştırma
- **Ölç:** `kem_os_x86_vfs_ortak.kem`'in mimariye bağlı kısmını ölç (x86'ya özgü çağrı ve sabitler).
- **Taşı:** mimariden bağımsız kısmı yeni bir ortak dosyaya taşı. x86 onu kullanmaya devam eder.
- **Kapı:**
  - Bütün x86 dosya sistemi kapıları birebir yeşil.
  - Taşınmadan önce ve sonra kapı listesi, heap ve çerçeve sayıları aynı (ölç, yaz).
- **Sabotaj:** ortak dosyada bir hata kodu eşlemesini boz → x86 kapısı kırmızı.

### Bölüm 8 — ARM'de FAT32 + VFS
- **Bağla:** ortak VFS + FAT32 ARM'e, Bölüm 6'nın bölümleri üstünde.
- `minifs` kapıları ([7] FS RW) birebir yeşil kalır; iki dosya sistemi yan yana yaşar.
- **Kapı:** konuk FAT32'ye yazar, host `mtools` ile aynı baytları okur; host yazar, konuk okur.
- **Sabotaj:** FAT zincirinin `esitle` ile yazılmasını kaldır → host eski içeriği görür, kırmızı.

### Bölüm 9 — ARM ABI v2 ve süreç başına fd tablosu
- **Ekle:** ARM'e 40-54 çağrıları ekle (x86 ile aynı numara, anlam ve hata kodları).
- **Süreç kaydı:** fd tablosu x86 düzeniyle aynı olmalı. Ham bellek ya da kilitli yapı kullan, bölge değil;
  E4k §9.6 kuralı geçerli.
- **Bağımlılıklar:**
  - Eski 17/18 geriye uyumlu kalır.
  - `tests/qemu/surec_abi.py` iki mimariyi kapsar.
- **Kapı:** ARM kullanıcı programı `ac/oku/yaz/konumla/kapat/bilgi/dizin_oku/...` zincirini koşar. Host
  dosyayı bağımsız doğrular.
- **Sabotaj:** ARM'de kullanıcı işaretçisi doğrulamasını bir çağrıdan kaldır → kâhin çekirdek belleğinin
  okunabildiğini yakalar.

### Bölüm 10 — ARM fd yalıtımı ve çok çekirdekte dosya erişimi
- Dalga 19 Bölüm 18'in ARM aynası: süreç B, A'nın fd numarasıyla `EBADF` alır. B çıkınca A kaldığı yerden
  okumaya devam eder.
- **Paylaşılan VFS durumu:**
  - Bugün ARM'de dosya hizmeti yalnız BSP'de (dalga 19). Bu bölüm ya o modeli korur ya da VFS'yi
    kilitler; seçimin gerekçesini ve kilit sırasını yaz.
  - Dört çekirdekte süreçler aynı anda farklı dosyalara yazar. Host bütün dosyaları bağımsız doğrular.
- **Kapı:** `-smp 1/4`, KVM ve TCG.
- **Sabotaj:** iki sürece aynı fd tablosunu ver → kırmızı. Dosya sistemi kilidini kaldır (seçtiysen) → KVM'de
  bozulma ya da sahiplik denetimi.

### Bölüm 11 — ARM kabuk dosya komutları
- `ls cat yaz mkdir rmdir cp mv sil pwd cd` ARM kabuğunda FAT32 üstünde (x86 kabuğuyla aynı çıktı biçimi).
- **Kapı:** tek açılışlı senaryo. Host diski `mtools` ile doğrular.
- **Sabotaj:** `mv`'nin kaynak silmesini atla → host iki dosya görür, kırmızı.

### Bölüm 12 — Spark donanım bilgisi (salt okuma)
- **Ölç:** UART'ı `/proc/cmdline` (`earlycon`) ve `/sys/class/tty/ttyS0/*` gibi root gerektirmeyen kaynaklardan
  yeniden ölç. RAM tabanı, PSCI yöntemi ve MPIDR'lar için root gerektirmeyen kaynak ara.
- Root gereken her bilgi için Mehmet'in koşacağı komutu **tam yaz** (örnek:
  `sudo xxd /sys/firmware/acpi/tables/SPCR`) ve çıktının hangi alanından neyin okunacağını açıkla.
- `ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`'yi güncelle; LOOP E1a'nın yanıtı burada.
- Sabotaj: yok (ölçüm bölümü).

### Bölüm 13 — 16550 MMIO32 UART (ARM)
- **Yeni sürücü:** `runtime/kdl_runtime_uart_16550_mmio.c`. Taban ve yazmaç kayması derleme anında
  (`-DKDL_16550_TABAN=0x16A00000 -DKDL_16550_KAYMA=2`). LSR'nin THRE bitini bekler. Hız ayarı yapılmaz
  (firmware kurulu bırakır); bu varsayımı belgeye yaz.
- **Kapı:** host mock testi (`KEMGU_UART_MOCK` deseni). Yazmaç adresleri taban + (yazmaç << kayma) olmalı.
- **Sabotaj:** kaymayı 0 yap → mock adres denetimi kırmızı.

### Bölüm 14 — Spark imaj hedefi
- **Hedef:** `make spark_smp_queue_imaji` (ad senin seçimin). `smp_queue_arm`'ı Bölüm 13'ün UART'ı ve Bölüm 12'nin
  yükleme tabanıyla kurar. Yükleme tabanı bilinmiyorsa ayarlanabilir bir değişken olur ve varsayılanı yoktur;
  verilmezse açık hata.
- **Kapı:**
  - `llvm-objdump` ile imajdaki UART tabanı ve giriş adresi denetimi.
  - Bariyer satırlarının sayısı kontrol listesindeki sayımla aynı.
  - Mevcut PL011 QEMU hedefi birebir yeşil.
- **Belge:** kontrol listesine Spark adımı. Açılış yöntemi Mehmet'in kararıdır; yalnız seçenekleri ve her
  birinin bilinen riskini yaz (UEFI uygulaması, `kexec` ile Linux'un düşmesi).
- **Sabotaj:** UART tabanını PL011'in QEMU adresine bırak → objdump denetimi kırmızı.

### Bölüm 15 — FAT32 bağlama sürüm sayacı (D(1b))
- Bağlama değişikliği (`bagla`, `ayir`, yazılabilirlik değişimi) içerik sürümünü artırır. Dizin önbelleği
  bağlama değişikliğinde geçersizlenir.
- **Kapı:** QMP ile sürüm sayacı; bağlama değiştirildikten sonra eski önbellek kullanılmaz.
- **Sabotaj:** artırmayı kaldır → eski dizin görünümü kullanılır, kırmızı.

### Bölüm 16 — H13r açık sabotajları ve altı ağ hedefi
- **H13r:** yol haritasındaki üç koruma kaldırma sabotajını uygula. Sessiz kalanı önce kâhini düzelterek
  yeniden dene.
- **Altı ağ hedefi:** yürütücüye taşı.
  - **Kısıt:** tarama yalnız QEMU iç ağında kalır. Konaktan dışarı paket çıkmadığını ölç (QEMU ağ arka ucu
  ve pcap).
  - Gerçek ağı taramak YASAK.
- **Kapı:** her hedef `KEMGU_ARM_HIZ=tcg` ve `kvm` ile yeşil.

### Bölüm 17 — Regresyon
- KVM `-j10`, TCG `-j10` (CI taklidi) ve `-j20` stres: hepsi rc=0.
- Taban ve son süre tablosu, ARM kapıları ayrı.

### Bölüm 18 — Belgeler
- `KEMGU_OS_ARM_SMP.md`: MCS kökü, kilit ilerlemesi, TLB deneyi, EL2.
- `KEMGU_OS_Syscall_ABI.md`: ARM v2 ve yazmaç eşlemesi.
- Diğerleri:
  - Yol haritası: H8 ARM ve H14.
  - `ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`: E1 adımları.
  - Sabotaj envanteri ve `KEMGU_Test_Altyapisi.md`.

---

## 7. Kapılar (her bölümden sonra)
- O bölümün yeni kapıları ve sabotajları (çıktılarıyla).
- `calistir_kem_os_arm` (GICv2 TCG, GICv3 TCG, GICv3 KVM), `calistir_qemu_cekirdek`, `calistir_kem_os_arm_ag`.
- x86'ya dokunan bölümlerde (7, 15) ilgili x86 dosya sistemi kapıları; her 5 bölümde tam takım.
- `calistir_kapi_secici` ve `calistir_kapi_butcesi`.

## 8. Bitirince
- **Draft PR:** dal `codex/arm-fs-dalga20`. Gövde `codex20_ilerleme.md`: on sekiz bölümün her biri için
  yapılanlar, kapılar ve sabotaj sonuçları (uygulanmayan sabotaj AÇIKÇA), süre.
- **`codex20_bulgular.md` içeriği:**
  - Taban ve son süre tabloları.
  - MCS sınıflandırması ve önce/sonra.
  - Aşırı abonelik ölçümleri.
  - TLB deneyinin ham sayıları.
  - EL2 kökü.
  - ARM ABI v2 tablosu.
  - Spark bilgisi ve kaynakları (root gerekenler ayrı).
  - D(1b) önce/sonra.
  - Derleyici bulguları (C20-xxx).
  - Kalanlar ve VARSAYIM'lar.
- Auto-merge AÇMA, merge ETME; PR açıldıktan sonra commit'leri yeniden yazma.

## 9. Bu dalganın DIŞINDA
- Claude'un işi: E4k (bölge tahliyesi), derleyici, ayrık derleme (D7), Makefile'ın derleyici bölümü
  (`konak.kem` bağımlılığı).
- Mehmet'in işi: fiziksel Spark açılışı, D-490 ölçümü, root ile ACPI okuma.
- ARM'de ACPI yorumlayıcısı, ekran/klavye/fare/USB, ITS/LPI/MSI, IPv6/TLS, KEMFS.
