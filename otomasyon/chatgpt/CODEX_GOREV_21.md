# CODEX GÖREVİ 21 — x86 OS'yi günlük kullanıma yaklaştır: gerçek donanım sağlamlığı · USB · ACPI kapatma · kalıcı kullanıcı alanı · ağ · kabuk

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5; yeniden oku). Ayrıca şunlar geçerlidir:
- Dalga 6'nın gerçek QEMU kâhin kuralı (`CODEX_GOREV_6.md` §0): sahte aygıt modelin standardı NASIL anladığını
  yansıtır; kanıt QEMU'nun bağımsız uygulamasından ya da gerçek donanım kaydından gelir.
- Dalga 18'in test altyapısı kuralları: `test/calisma_dizini.sh`, `test/kapi_butce.tsv`, `test/kapi_haritasi.tsv`
  (`python3 tools/kapi/kapi_haritasi.py --yaz`), kapı-yüzey haritası (`python3 tools/kapi/yuzey_haritasi.py --yaz`).
- Dalga 20 ARM tarafında bitti; bu dalga **x86_64 UEFI** tarafındadır.

Soru sorma, durma. 60 dakika ilerleme olmazsa takılmayı kaydet ve sonraki bölüme geç.

## ⏱ Çalışma biçimi — bu dalga UZUNDUR (24-36 saat normal)
- **Yirmi bölüm var, hepsi zorunlu ve sırayla yapılır.**
  - Bölüm 1-6: USB yığınının gerçek donanım sağlamlığı.
  - Bölüm 7-9: ACPI kapatma/yeniden başlatma, erken görünürlük, kalıcı açılış günlüğü.
  - Bölüm 10-14: kalıcı kullanıcı alanı, donanım matrisi, ağ, NVMe/AHCI kök, saat.
  - Bölüm 15-16: kabuk ergonomisi, gerçek donanım deneme imajı ve kılavuzu.
  - Bölüm 17-20: belgeler, sabotaj envanteri, regresyon, teslim.
- Bir bölüm bitince durma; rapor yazıp bekleme, onay isteme, sonraki bölüme geç.
- Her bölümün sonunda üç şey yap:
  1. O bölümün kapılarını ve sabotajlarını koş.
  2. Ayrı commit at: `SURUCU(codex): Dalga 21 bölüm N — ...` ya da `ALTYAPI(codex): Dalga 21 bölüm N — ...`.
  3. `otomasyon/chatgpt/codex21_ilerleme.md`'ye kısa not yaz: yapılan, ölçümler, sabotaj sonuçları, süre.
- Gerçekten takılırsan (60 dk ilerleme yok): `codex21_bulgular.md`'ye yaz, yapılabilen kısmı kapılı bırak, geç.
- Her 5 bölümde bir (5, 10, 15) ara regresyon koş: `make -j10 --output-sync=target test_tumu`. Kırmızı varsa
  sonraki bölüme geçmeden kökünü bul.
- **Her sabotajı gerçekten uygula ve çıktısını yaz.** Uygulamadığın sabotajı AÇIKÇA yaz; "benzer bir sabotaj"
  ile değiştirme. Sabotaj sessiz kalırsa önce korpusu, kâhini ve sabotajın gerçekten uygulandığını (`grep -c`)
  şüpheli say. Sabotajdan sonra ilgili `.o`'yu ve ikiliyi `rm -f` ile sil (CLAUDE.md "ölçüm aracı kontrol listesi").
- Draft PR'ı yalnız yirmi bölüm bittikten (ya da her biri için takılma notu yazıldıktan) sonra aç.
- PR açıldıktan sonra son commit'i değiştirip zorla gönderme; ek değişiklik yeni commit olur.

---

## 0. Hedef

KEMGU-OS 2026-12-02'de **ilk kez gerçek bir bilgisayarda** (HP Pavilion x360 11-u000nt, Intel Braswell, 4 çekirdek,
1366×768, 13 kök portlu Intel xHCI) USB bellekten açılıp kabuğa ulaştı. Buraya gelmek için dokuz kusur onarıldı
(D-879) ve **dokuzunu da QEMU göstermiyordu**. Bu dalganın amacı iki yönlüdür:

**(A) QEMU'nun göremediği sınıfları QEMU'da görünür kıl (Bölüm 1-6, 11).** Gerçek donanımın ürettiği olayları,
zamanlamaları ve aygıt şekillerini test altyapısına enjekte et; her D-879 düzeltmesini ve onun genellemesini
kapıya bağla. Bir sonraki gerçek makine (ASUS masaüstü, ileride başkaları) aynı sınıflarda düşmesin.

**(B) "Günlük kullanılabilir minimal OS" eşiğine yaklaş (Bölüm 7-10, 12-16).** Bugünkü en büyük eksikler (Claude'un
değerlendirmesi, ~%20): kapatma çalışmıyor, kalıcı yazılabilir kullanıcı alanı yok, gerçek makinelerde ağ yok,
kabuk ergonomisi zayıf, gerçek donanımda tanı almak her seferinde elle imaj yamamayı gerektiriyor.

**Kapsam DIŞI (dokunma):**
- **Derleyici**: `src/`, `selfhost/`, `stdlib/` (kullanman serbest, değiştirmen değil). Derleyici kusuru bulursan
  `codex21_bulgular.md`'ye **C21-xxx** olarak yaz, etrafından dolan; Claude onarır.
- `LOOP.md` Sırada maddeleri (Claude'un), `DECISIONS_LOG.md` (D-numarası Claude merge anında verir).
- `donanim/tani` dalı (Claude'un yerel tanı dalı; main'e girmeyecek).
- ARM tarafı (paylaşılan `drivers/` değişikliklerinde ARM kapıları yeşil kalmalı, o kadar).
- Wi-Fi, GPU/hızlandırma, ses, Bluetooth, uyku/askıya alma (S3), IPv6/TLS.
- Fiziksel makine koşumları ve root gerektiren her işlem (Mehmet'in işi). Sudo koşma.

---

## 1. Bugünkü durum (Claude ölçtü — varsayma, yine de kendin doğrula)

### Makine
- DGX Spark (ARM64, 20 CPU), QEMU 8.2.2. **x86 konukları burada TCG ile koşar (KVM yok) → yavaştır.** Yeni
  x86 QEMU kapılarının süresini ölç, `test/kapi_butce.tsv`'ye yaz; tek kapı ~5 dk'yı geçmesin (gerekirse böl).
- ⚠ Worktree'yi KISA yola aç (`../kemgu-codex21`): QMP unix soketi 108 baytlık `sun_path` sınırına takılır
  (97 karakterlik yolda ~90 QEMU kapısı 1 sn'de düştü).
- ⚠ Temiz worktree'de önce `make`, sonra test (`selfhost/konak.kem` derlemede üretilir).
- ⚠ Tam takımdan önce `ls -d build/*.?????? build/kemgu-py.*` artıklarını temizle (disk denetimi sayar).
- QEMU'da mevcut USB aygıtları (ölçüldü): `usb-kbd usb-mouse usb-tablet usb-storage usb-hub usb-ccid usb-audio
  usb-mtp usb-net usb-serial usb-wacom-tablet`; denetleyiciler `qemu-xhci`, `nec-usb-xhci`.

### Gerçek donanım kaydı (KÂHİN)
- `belgeler/donanim/hp_x360_11/acilis_tani9.txt`: laptopun kendi USB belleğine yazdığı tam açılış günlüğü
  (kgun, 133 satır). İçinde UEFI bilgi alanları, bellek/MMIO haritası, 17 ACPI tablosu, FADT, MADT/APIC,
  SMP (4 AP), PS/2, xHCI yetenek yazmaçları, **13 portun PORTSC değerleri** ve
  `XHCI_YABANCI_OLAY 1 son tur=32 yuva=2 uc=1 kod=27` var. Bu satırlar tanı dalından gelir (`[TANI]`, `XHCI_PORT`);
  main'de basılmazlar — ama DEĞERLERİ gerçektir ve fikstür olarak kullanılabilir.
- Laptop ayrıntıları: xHCI BAR0 = 0x91400000, ölçülen boy 65536; `hcs1=0x0D000820` (32 yuva, 8 kesme,
  13 port), `hcc1=0x200077C1` (AC64=1, PPC=0, CSZ=0, xECP=0x8000), `dboff=0x3000`, `rtsoff=0x2000`;
  USBLEGSUP `bios=1`, devir 1 ms. Port 2 full-speed (hiz 1), port 3 ve 5 high-speed (hiz 3); biri hub.
  Hub arkasında bileşik aygıt(lar) var (aynı yönde çoklu uç + izokron uç). Açılış usb ~1,44 sn (TSC ~1,6 GHz).
- Kalan uyarı: `KABUK HATA ACPI S5 ACPI korunan harita disinda` (kapatma muhtemelen çalışmıyor; Bölüm 7).
- ASUS masaüstü (aynı imaj): "KEMGU EFI DEVIR" basıldıktan sonra siyah ekran, hiçbir çekirdek çıktısı yok.
  Kök BİLİNMİYOR (VARSAYIM: çekirdeğin ilk adımlarında istisna; ekrana basılamadan duruyor). Bölüm 8 bunu
  bir sonraki denemede görünür kılmak içindir.

### D-879 — main'e giren dokuz düzeltme (her birini kodda bul ve oku)
1. COM1 yoksa seri port yoklanmaz (karalama yazmacı) — `runtime/mimari/x86_64/kem_uart.kem`.
2. xHCI BAR boyu PCI boy ölçümüyle — `xhci_bar_boy_olc` (`test/ornekler/kem_os_x86_kabuk.kem`).
3. USBLEGSUP BIOS→OS devri — `xhci_bios_devir` (aynı dosya); seri satır `XHCI_DEVIR ...`.
4. HCRST sonrası **koşullu 500 ms**: kabuk sıfırlamadan önce bağlı portları kaydeder (`kh_onceki_bagli`);
   `bd_xsur` (`test/ornekler/kem_os_x86_blok_ortak.kem`) ilk port okumasında bunlardan biri hâlâ bağlı değilse
   500 ms bekler. QEMU bağlantıyı hemen bildirdiği için beklemez (`calistir_bm_x86_acilis_suresi`, eşik 650 ms;
   koşulsuz sürüm 815 ms ile kırmızıydı).
   Sürücünün İÇİNE konmadı: kayıtlı QEMU izi (`tests/drivers/usb/xhci_qemu_model_test.kem`) istek dizisini birebir
   karşılaştırır ve fazladan `Bekle` isteği izi kırıyordu.
5. İzokron uçta wMaxPacketSize=0 kabul — `drivers/usb/tanim.kem`.
6. Genel (ECM-dışı) aygıtta yalnız ilk giriş + ilk çıkış ucu kurulur, gerisi atlanır — `uclari_kur`
   (`drivers/usb/xhci_cekirdek.kem`).
7. Tip 0x21 yalnız sınıf 3 (HID) arayüzünde HID tanımlayıcısı — `tanim.kem` (QEMU `usb-ccid` ile bulundu).
8. Stop Endpoint sonrası "Stopped"(26)/"Stopped - Length Invalid"(27) aktarım olayı ve başka yuvanın aktarım olayı
   atlanır + `XhciDurum.yabanci/yabanci_son` sayılır — `xhci_adim` evre 901. **Regresyon testi YOK** (Bölüm 1).
9. GPT AlternateLBA diskin içinde olmalı, sonunda olması gerekmez — `drivers/disk/bolum_kimlik.kem`.
   QEMU'da imaj dosyası `truncate -s 2G` ile büyütülerek birebir üretilir.

### Diğer ölçülmüş gerçekler
- `boot/efi/stub.c` (120 satır): ELF LOAD segmentleri `AllocateAddress` ile 1 GiB altına; GOP bilgisi + harita
  sayfası; `ExitBootServices` 8 kez yeniden denenir; başarısızlıkta COM1'e yazar ve HLT.
- `uefi_acpi_izin` (`runtime/mimari/x86_64/kem_acpi_uefi.kem:5`): ACPI okumasına yalnız UEFI harita tipi 9/10
  (ACPI Reclaim/NVS) içinde ve **boy ≤ 65536** iken izin verir. Laptop DSDT'sinin boyu ve bulunduğu bölgenin tipi
  ÖLÇÜLMEDİ (günlükte DSDT satırı yok) — iki aday kök de makul.
- Kök seçimi: önyükleme aygıt yolundan (`ACILIS_BOLUMU /diskler/usb0p1`). ESP **salt okunur** (`yazma_izni`).
  Aynı diskteki veri bölümü (`usb0p2`, FAT32, etiket KEMGU8) **otomatik yazılabilir bağlanmaz**.
- Laptopta kök bulunamayan turda kabuk dahili diskin FAT32'sini (Windows ESP'si olabilir) salt okunur kök yaptı.
  **Güvenlik kuralı:** önyükleme diski dışındaki disklere kullanıcı açıkça istemeden ASLA yazılmaz.
- Ağ: `drivers/ag/e1000.kem` e1000 (82540EM), **e1000e (82574L) ve igb (82576) zaten destekleniyor**
  (`drivers/ag/arayuz.kem`), ayrıca virtio-net-pci ve USB CDC-ECM (`drivers/usb/cdc_ecm.kem`). Laptopta kablolu ağ yok.
- **Mevcut donanım matrisleri (YENİDEN YAZMA, GENİŞLET):** `tests/qemu/ag_pc_matris.py` (NIC × açılış diski ×
  RAM: e1000/e1000e/igb/virtio-net-pci/usb-net/hub × usb/nvme/sata × 256M-1G), `tests/qemu/donanim_kahin.py`
  (82574L kimliği, NIC kesmesi, SMP AP kayıtları), `tests/qemu/bm_uefi.py` (usb/nvme/ahci önyükleme). NVMe ve
  AHCI'den açılış zaten kapılı.
- QEMU kâhinleri: `tests/qemu/*.py` (142 dosya; `uefi_kabuk_kahin.py`, `usb_harness.py`, `usb_hub_kahin.py`,
  `bm_uefi.py`, `uefi_imaj.py` ...). Gerçek donanım imajı: `make kem_os_usb.img` → `build/kem_os_usb.img`.

---

## 2. Ön koşul ve çalışma alanı
```bash
cd /home/msyrt/Desktop/kemgu && git fetch origin
git log origin/main --oneline | grep -E "D-879" | head -2   # yoksa 5 dk'da bir, en çok 2 sa bekle; sonra DUR, kaydet
git worktree add ../kemgu-codex21 -b codex/x86-gunluk-dalga21 origin/main && cd ../kemgu-codex21
make -j10
make -j10 --output-sync=target test_tumu_olcum          # TABAN: build/zaman_raporu.txt'yi codex21_bulgular.md'ye kopyala
date > otomasyon/chatgpt/codex21_ilerleme.md
```
- Tek dal, tek draft PR.
- ⚠ Claude bu dalga sırasında **derleyicide** çalışır (LOOP G maddeleri). **Dalını dalga ortasında main ile
  birleştirme**; Claude entegrasyonda birleştirir.
- Tam takımı her zaman `-j10 --output-sync=target` ile koş.
- ⚠ Windows CI: Makefile tariflerinde ASCII olmayan karakteri yalnız `echo` metninde kullan (D-816); harness'ta
  derleyici çıktısını `read` ile okurken `\r`'yi soy (Windows CRLF).

---

## 3. Okunacaklar
- `DECISIONS_LOG.md` D-879 (gerçek donanım), `LOOP.md` Günlük'ün son 30 satırı.
- `CLAUDE.md` "ÖLÇÜM ARACI KONTROL LİSTESİ" — bu depoda kusurdan çok ölçüm aracı yanıldı.
- `otomasyon/chatgpt/codex20_bulgular.md`, `codex19_bulgular.md`.
- Belgeler: `belgeler/KEMGU_OS_Mimari.md`, `KEMGU_OS_Donanim_Yol_Haritasi.md`, `KEMGU_OS_Sabotaj_Envanteri.md`,
  `KEMGU_Test_Altyapisi.md`, `KEMGU_OS_Ag.md`, `KEMGU_OS_Syscall_ABI.md`, `BARE_METAL_DESTEK.md`.
- Kaynaklar: `drivers/usb/xhci_cekirdek.kem`, `xhci_kayit.kem`, `xhci_trb.kem`, `tanim.kem`, `hub.kem`,
  `drivers/disk/bolum_kimlik.kem`, `drivers/fs/bagla.kem`, `runtime/mimari/x86_64/kem_acpi_uefi.kem`,
  `kem_rtc_hw.kem`, `kem_uart.kem`, `boot/efi/stub.c`, `test/ornekler/kem_os_x86_kabuk.kem`,
  `kem_os_x86_blok_ortak.kem`, `tests/drivers/usb/sahte_xhci.kem`, `xhci_qemu_fikstur.kem`.

---

## 4. Bölümler

### Bölüm 1 — Sahte xHCI'ye olay enjeksiyonu + D-879/8 regresyon testi
- `tests/drivers/usb/sahte_xhci.kem` kayıtlı izi birebir oynatır. İze **gerçek donanımın ürettiği ama QEMU'nun
  üretmediği** olayları ekleyebilen bir enjeksiyon katmanı yaz (iz kaydını DEĞİŞTİRMEDEN: oynatma anında,
  belirli bir istekten sonra ek olay halkası girdisi).
- Olay şekilleri kâhin günlüğünden: `tur=32 yuva=2 uc=1 kod=27` (Stop Endpoint öncesi), başka yuvanın aktarım
  olayı (kod 1), Port Status Change (tur 34) aktarım sırasında.
- **Kapılar:** her enjeksiyonla `xhci_adim` beklenen olaya ulaşır, `s.yabanci` doğru sayılır, ERDP doğru ilerler
  (sonraki olay okunabilir).
- **Sabotaj:** D-879/8 atlama dalını kaldır → enjeksiyonlu test KIRMIZI ("xhci olay kimligi"). Enjeksiyonsuz
  test YEŞİL kalmalı (atlama dalı mevcut izi etkilememeli — bunu da göster).

### Bölüm 2 — xHCI olay dağıtıcısını spesifikasyona bağla
- xHCI 1.2 §6.4.2 olay türlerinin tamamı için (Transfer 32, Command Completion 33, Port Status Change 34,
  Bandwidth Request 35, Doorbell 36, Host Controller 37, Device Notification 38, MFINDEX Wrap 39) tablo yaz:
  hangisi işlenir, hangisi sayılıp atlanır, hangisi **gürültülü** hata (ayrıntılı mesaj) üretir. Gerekçeyi
  spesifikasyon bölümüyle belgele (`belgeler/KEMGU_OS_USB_Olaylari.md`, yeni).
- Host Controller Event (37) kod 21 "Event Ring Full" gibi ölümcül durumlar sessizce atlanmamalı.
- **Kapılar:** Bölüm 1 enjeksiyonuyla her tür için en az bir vaka.
- **Sabotaj:** 37'yi "atla" sınıfına taşı → kapı KIRMIZI.

### Bölüm 3 — Port bağlantı zamanlaması: sabit 500 ms yerine ölçülen bekleme
- D-879/4'ün 500 ms'si (koşullu: BIOS'un bağlı gördüğü port sıfırlamadan sonra hâlâ bağlı değilse) kaba bir
  yamadır: sıfırlamadan önce bağlı olmayan geç takılan aygıtı hiç beklemez, bağlı olanı da gereğinden uzun bekler.
  Yerine: HC çalıştıktan sonra her kök portu yokla; CCS=1 olan
  portta USB 2.0 §7.1.7.3 debounce (≥100 ms sabit CCS) sonra reset; USB3 portunda PLS U0 ya da Polling'den çıkışı
  bekle; tüm portlar için **üst sınır** (1 sn) aş → gürültülü değil, yalnız boş port say.
- Sürücünün kayıtlı izini kırmamak için bekleme yine `bd_xsur`/kabuk katmanında ya da izi güncelleyerek (izin
  güncellenmesi ayrı commit, gerekçeli) yapılmalı. Hangisini seçtiğini ve neden seçtiğini yaz.
- Sahte modele **geç bağlanan port** enjeksiyonu ekle (CCS ilk okumada 0, 150 ms sonra 1).
- **Kapılar:** geç bağlanan port bulunur; `calistir_bm_x86_acilis_suresi` (eşik 650 ms) yeşil kalır; açılış
  süresi önce/sonra (en az 5 tur medyan).
- **Sabotaj:** debounce beklemesini kaldır → geç bağlanan port kaçırılır, kırmızı.

### Bölüm 4 — Çok uçlu ve çok arayüzlü USB aygıtları
- D-879/6 bileşik aygıtın fazla uçlarını **atlıyor**. Bunu gerçek desteğe çevir: aygıt başına uç başına halka
  (en az 6 uç), arayüz başına sınıf sürücüsü bağlama. Özellikle: bileşik aygıttaki HID klavye arayüzü (klavye +
  medya tuşları) ve bileşik aygıttaki depo arayüzü (BOT) çalışmalı.
- ECM yolunun mevcut davranışı ve `xhci_qemu_model_test` kayıtlı izleri korunur (gerekirse izi gerekçeli güncelle).
- **Kapılar:** saf mantık testleri (uç → DCI → halka eşlemesi, iki IN uçlu yapılandırma) + QEMU'da hub arkasında
  `usb-ccid` (bulk IN + intr IN) ve `usb-audio` (izokron) varken klavye ve depo çalışır.
- **Sabotaj:** ikinci IN ucunun halkasını birinciyle aynı yap → kırmızı.

### Bölüm 5 — USB aygıt matrisi kapısı (`calistir_x86_usb_matris`)
- QEMU x86 UEFI kabuk, kombinasyon tablosu (en az 10 hücre): tek hub, iki seviye hub; `usb-kbd usb-mouse
  usb-tablet usb-ccid usb-audio usb-mtp usb-net usb-serial usb-wacom-tablet usb-storage` karışımları;
  `qemu-xhci` ve `nec-usb-xhci`; depo kök portta / hub arkasında.
- Her hücrede ölç: KABUK_HAZIR, depo bölümleri bulundu (`ACILIS_BOLUMU`), USB klavyeyle `sendkey` ile bir komut
  çalışır, `XHCI_YABANCI_OLAY`/hata satırları beklenenle eşleşir.
- Süre bütçesi: TCG'de yavaş; hücreleri paralel koş ya da kapıyı ikiye böl. `kapi_butce.tsv`.
- **Sabotaj:** D-879/7'yi geri al → `usb-ccid` hücresi kırmızı. D-879/6'yı (ya da Bölüm 4'ün halka eşlemesini)
  boz → bileşik hücre kırmızı.
- **ARA REGRESYON** (tam takım).

### Bölüm 6 — USB çıkar/tak sağlamlığı
- QMP `device_del`/`device_add` ile: boşta USB depo sök/tak; dosya okurken sök; hub'ı sök; klavyeyi sök.
- Beklenen: çökme yok, gürültülü ve anlaşılır hata, yeniden takınca aygıt yeniden bulunur, bağlı bölüm güvenle
  ayrılır (FAT32 kirli bayrak korunur).
- **Kapı:** `calistir_x86_usb_cikar_tak` (en az 6 senaryo).
- **Sabotaj:** aygıt ayrılma olayını yok say → okuma askıda kalır, kapı zaman aşımıyla kırmızı (kapının kendisine
  `timeout` koy — asılan kapı sessiz kapı kadar kötüdür).

### Bölüm 7 — ACPI kapatma ve yeniden başlatma (laptopun S5 uyarısı)
- **Bugün QEMU'da kapatma ÇALIŞIYOR** (`tests/qemu/kapat_kahin.py`, `dalga12_kahin.py`: seri `ACPI_S5 <dsdt> 0 0`
  ve QMP kapanma olayı). Laptopta ise `ACPI_S5` satırı yerine `KABUK HATA ACPI S5 ACPI korunan harita disinda`
  çıktı. Yani iş "kapatmayı yaz" değil, **gerçek firmware'in DSDT'sini okuyabilmek** ve geri dönüş yollarıdır.
- Önce **ölç**: `uefi_acpi_izin` neden reddediyor olabilir? (a) DSDT > 64 KB, (b) DSDT UEFI haritasında tip 9/10
  dışında (ör. Reserved=0 ya da BootServicesData), (c) DSDT 4 GB üstünde (XDsdt). Açılışta DSDT adres/boy/harita
  tipini `ACPI_DSDT <adr> <boy> <tip>` satırıyla bas — bir sonraki gerçek donanım turu kökü söylesin.
- Kural genişlet: makul boy üst sınırı (ör. 4 MB), tip 0/9/10 ve **firmware'in bildirdiği tablo** adresleri;
  her genişletmenin gerekçesi (ACPI 6.5 §5.2, UEFI 2.10 §7.2) yazılı olsun. ACPI dışı bölgeler hâlâ reddedilir.
- S5 uyku tipini (`\_S5_` paketi) çözen yol, PM1a/PM1b_CNT yazımı; geri dönüş: FADT reset register, 8042 sıfırlama,
  üçlü hata. `kapat` ve `yenidenbaslat` komutları.
- **Kapılar:** sentetik UEFI haritası + DSDT ile saf mantık testleri (64 KB'tan büyük DSDT kabul, ACPI dışı adres
  red); QEMU'da büyük DSDT (ölçülebilir bir yolla: `-acpitable` ile büyük SSDT ya da OVMF değişkeni; bulamazsan
  sentetik testle yetin ve yaz) ile `kapat`; mevcut `kapat_kahin.py` yeşil kalır; `yenidenbaslat` → ikinci açılış.
- **Sabotaj:** boy sınırını 65536'ya geri koy → büyük DSDT testi kırmızı. PM1 yazımını kaldır → `kapat` kapısı
  zaman aşımıyla kırmızı.

### Bölüm 8 — Erken görünürlük (ASUS siyah ekranı için)
- Çekirdeğin İLK adımlarında (ayna/heap/kgun kurulmadan) çalışan bir **istisna ekranı**: IDT'yi en başta kur;
  herhangi bir istisnada GOP çerçeve tamponuna doğrudan (heap'siz) vektör, hata kodu, RIP, CR2 ve açılış adım
  numarasını büyük yazıyla çiz, sonra HLT. Erken açılış adım sayacını her adımda güncelle.
- `boot/efi/stub.c`: `ExitBootServices`'ten hemen önce ConOut'a son adımı yaz; GOP çerçeve tamponunun adresini,
  boyunu ve piksel biçimini ekrana bas (BGR/RGB/BitMask desteğini ölç: biçim 2 BitMask ise renkler yanlış olmasın).
  Çerçeve tamponu 4 GB üstündeyse ne olduğunu ölç (OVMF/QEMU ile mümkünse).
- Önyükleme ayar dosyası: ESP'de `KEMGU/AYAR.TXT` (ör. `tani=1`). `tani=1` iken açılış günlüğü kabuk beklenmeden
  satır satır ekrana basılır (D-879 turlarında elle yamalanan `[TANI]` ekranının ürünleşmiş hâli).
- **Kapılar:** QEMU'da `AYAR.TXT` içindeki test anahtarıyla (`tani_istisna=N`) N. adımda kasıtlı #UD → QMP
  `screendump`ta istisna ekranı (beklenen renk bölgesi + piksel denetimi; OCR gerekmez) ve seri çıktıda aynı bilgi.
  `tani=1` ile ekranda açılış satırları kabuktan önce görünür.
- **Sabotaj:** IDT kurulumunu adım sayacından sonraya taşı → erken istisna ekranı boş, kırmızı.

### Bölüm 9 — Kalıcı açılış günlüğü
- Önyükleme diskinde ESP dışında bir FAT32 veri bölümü varsa açılış günlüğünü (kgun) `/kayit/acilis.txt`'ye yaz;
  önceki 4 kaydı döndür (`acilis.1.txt` .. `acilis.4.txt`). Kabuk kapanırken ve panikte (mümkünse) güncelle.
- **Güvenlik:** yalnız önyükleme diski; dahili disklere ASLA. Bunu saf mantık testiyle kilitle (aday disk listesi →
  yalnız önyükleme diski seçilir).
- **Kapılar:** QEMU'da iki açılış; imaj dosyasından Python FAT okuyucusuyla `acilis.txt` ve `acilis.1.txt` okunur,
  içerik doğrulanır; `fsck.vfat -n` temiz. İmaj 2 GB'a büyütülmüşken de (D-879/9) çalışır.
- **Sabotaj:** "yalnız önyükleme diski" denetimini kaldır → güvenlik testi kırmızı.

### Bölüm 10 — Kalıcı yazılabilir kullanıcı alanı
- Önyükleme diskinin veri bölümü `/ev` olarak **yazılabilir** bağlanır; ESP salt okunur kalır; diğer diskler salt
  okunur (kullanıcı `bagla yaz <ad>` ile açıkça açabilir). Bağlarken FAT32 kirli bayrağı/onarım (`fat32_onar.kem`)
  denetlenir; kirliyse kullanıcı uyarılır, otomatik onarım yalnız güvenli sınıflar için.
- Kabuk açılışta `cd /ev` (ya da kök `/ev`); `pwd`, `ls`, `duzenle`, `cp/mv/sil` burada kalıcıdır.
- **Kapılar:** QEMU'da açılış 1: `/ev/not.txt` yaz (sendkey ile `duzenle` ya da `echo > `); kapat; açılış 2: dosya
  orada ve içerik aynı. Kirli bayraklı imajla açılış uyarı verir, veri kaybı olmaz.
- **Sabotaj:** veri bölümünü salt okunur bağla → açılış-2 kapısı kırmızı.
- **ARA REGRESYON** (tam takım).

### Bölüm 11 — x86 donanım matrisini GENİŞLET (`ag_pc_matris.py` / `donanim_kahin.py` üstüne)
- Önce mevcut matrislerin hücrelerini tablo hâlinde çıkar; bunları tekrarlama. Eksik eksenleri ekle (en az 10 yeni
  hücre): `-m 6G` (4 GB üstü RAM, parçalı harita), `-smp 8`, makine `pc` (i440fx + OVMF), en az üç GOP
  çözünürlüğü (OVMF'te ayarlanabilen yolla), `-serial none` (COM1 yok — D-879/1), i8042'siz makine (QEMU'nun izin
  verdiği yolla; mümkün değilse kanıtla ve yaz).
- Her hücre: KABUK_HAZIR, doğru çekirdek sayısı, doğru çözünürlük, klavye girişi.
- 4 GB üstü RAM ve bellek haritası parçalı hücrelerinde çekirdeğin sabit adreslerinin (stub `AllocateAddress`)
  çakışmadığını ölç; çakışma olasılığını belgede yaz (ASUS hipotezi).
- **Sabotaj:** COM1 algılamasını boz → `-serial none` hücresi zaman aşımı/kırmızı (D-879/1'in gerekçesi kanıtlanır).

### Bölüm 12 — Gerçek USB Ethernet adaptörleri ve bağlantı dayanıklılığı
- Laptop gibi kablolu portu olmayan makinelerde ağın en kısa yolu USB Ethernet adaptörüdür. Yaygın adaptörlerin
  bir kısmı (ör. RTL8153 ailesi) CDC-ECM'i **ilk olmayan yapılandırmada** sunar. Bugün sürücü hangi yapılandırmayı
  seçiyor? Ölç. Aygıtın tüm yapılandırma tanımlayıcılarını oku, ECM arayüzü olanı seç (SET_CONFIGURATION ile),
  yoksa gürültülü "desteklenmeyen USB ağ aygıtı" de. QEMU `usb-net` RNDIS + ECM yapılandırmaları sunar: sıranın
  önemsiz olduğunu kanıtla.
- Bağlantı dayanıklılığı: QMP `set_link` ile bağlantı kopar/gelir (e1000e, igb, usb-net); DHCP yeniden alınır,
  ping ve devam eden TCP indirmesi ya temiz hata verir ya da sürer (askı yok, kapıya `timeout`).
- Gerçek ağı taramak YASAK; konaktan dışarı paket çıkmadığını ölç (pcap).
- **Kapılar:** `calistir_x86_ag_dayaniklilik` (yapılandırma seçimi + bağlantı kopması senaryoları).
- **Sabotaj:** yapılandırma seçimini "ilk yapılandırma"ya sabitle → ECM'i ikinci sunan hücre kırmızı.
- RTL8153/AX88179 gibi gerçek adaptörlerin farkları belgede **doğrulanmamış** olarak listelensin.

### Bölüm 13 — Çok diskli makinede kök seçimi ve dahili disk güvenliği
- NVMe/AHCI önyükleme zaten kapılı. Bu bölüm laptoptaki gerçek durumu kapılar: önyükleme USB'den, makinede
  ayrıca dahili diskler var (biri başka bir işletim sisteminin FAT32 ESP'si). Kök YALNIZ önyükleme aygıt yolundan
  seçilir; aygıt yolu çözülemezse "tek FAT32" sezgisi dahili diske DÜŞMEMELİ (laptopta düştü: kök dahili diskin
  FAT32'si oldu). Dahili disklere hiçbir koşulda otomatik yazılmaz; `/ev` yalnız önyükleme diskinde.
- **Kapılar:** USB önyükleme + NVMe'de yabancı FAT32 ESP + SATA'da veri; aygıt yolu bozuk/eksik hücre (OVMF'te
  önyükleme sırası/aygıt yolu değiştirilerek); her hücrede kök ve `/ev` doğru, yabancı disklerin SHA256'sı değişmez.
- **Sabotaj:** aygıt yolu eşleşmesini "ilk FAT32 bölümü" ile değiştir → iki-disk hücresi kırmızı.

### Bölüm 14 — Saat ve dosya zaman damgaları
- Laptoptan Spark'a dönen `tani.txt`'nin FAT tarihi **2016-05-12** göründü. Kök BİLİNMİYOR: laptop saati mi
  yanlış, yoksa FAT damgası RTC'den mi okunmuyor? Ölç: FAT yazıcısı damgayı nereden alıyor?
- RTC: BCD/ikili, 12/24 saat, FADT yüzyıl yazmacı, güncelleme sırasında okuma (`kem_rtc_hw.kem`) — her biçim için
  saf mantık testi; QEMU `-rtc base=2031-06-15T10:20:30` ile `saat` doğru; yazılan dosyanın FAT damgası (imajdan
  Python ile okunur) RTC'ye ±2 sn eşit.
- **Sabotaj:** BCD çözümünü atla → `-rtc base` kapısı kırmızı.

### Bölüm 15 — Kabuk ergonomisi
- Önce ölç: bugün komut geçmişi ve Tab tamamlama YOK (kaynakta bulunamadı); Ctrl+C yalnız bazı komutlarda
  (`sunucu`) belgelenmiş. Var olanı yeniden yazma.
- Komut geçmişi (yukarı/aşağı ok, oturum içi en az 64 komut; `/ev/.gecmis`'e kalıcı), Tab ile komut ve yol
  tamamlama, Ctrl+C ile ön plandaki kullanıcı sürecini sonlandırma, `yardim <komut>` ayrıntılı yardım.
- PS/2 ve USB klavyede aynı davranış (Türkçe Q düzeni korunur: `belgeler/KEMGU_OS_Klavye_Duzeni.md`).
- **Kapılar:** QMP `sendkey` ile senaryolar (geçmişten komut çağırma, yol tamamlama, sonsuz döngüdeki süreci Ctrl+C).
- **Sabotaj:** Ctrl+C işleyicisini kaldır → sonsuz döngü senaryosu zaman aşımıyla kırmızı.
- **ARA REGRESYON** (tam takım).

### Bölüm 16 — Gerçek donanım deneme imajı ve kılavuzu
- `make kem_os_usb_tani.img`: `AYAR.TXT`'de `tani=1` hazır imaj (Bölüm 8-9 özellikleri açık).
- `belgeler/KEMGU_OS_Gercek_Donanim_Kilavuzu.md`: Spark'ta imajı USB'ye yazma (`lsblk`, `udisksctl unmount`,
  `sudo dd ... conv=fsync`, `cmp`, `udisksctl power-off` — komutları Mehmet koşar), BIOS ayarları (Secure Boot
  kapalı, USB önyükleme), ekranda neye bakılacağı, `/kayit/acilis.txt`'nin Spark'ta okunması, ASUS siyah ekranı
  için kontrol listesi (Bölüm 8 ekranı ve stub satırları).
- **Kapı:** imaj hedefi QEMU'da açılır, `tani=1` etkin (ekranda erken satırlar), `/kayit/acilis.txt` yazılır.

### Bölüm 17 — Uyumluluk tablosu ve yol haritası
- `belgeler/KEMGU_OS_Donanim_Yol_Haritasi.md`: gerçek makineler tablosu (HP x360 11 ✓ kabuk / ASUS ✗ siyah ekran,
  sebep bilinmiyor), D-879 sınıfları ve her birini artık hangi kapının ölçtüğü, açık sorular.
- `BARE_METAL_DESTEK.md`: desteklenen aygıt sınıfları (USB sınıfları, ağ kartları, disk denetleyicileri).

### Bölüm 18 — Sabotaj envanteri ve kapı haritası
- `belgeler/KEMGU_OS_Sabotaj_Envanteri.md`: bu dalganın tüm sabotajları (uygulanan/uygulanamayan AÇIKÇA).
- `python3 tools/kapi/kapi_haritasi.py --yaz` ve `yuzey_haritasi.py --yaz`; `calistir_kapi_yuzey`,
  `calistir_kapi_butcesi` yeşil. Yeni `.kem` dosyalarının hepsi bir kapıca okunmalı.

### Bölüm 19 — Regresyon
- `-j10` tam takım üç kez (aralıklı kırmızıları yakala), `-j20` stres bir kez; hepsi rc=0. Aralıklı kırmızı varsa
  kökünü bul ya da `codex21_bulgular.md`'ye ölçümleriyle yaz.
- Taban ve son süre tablosu; yeni x86 QEMU kapıları ayrı satırlarda.

### Bölüm 20 — Belgeler ve teslim
- `KEMGU_OS_Mimari.md`, `KEMGU_Test_Altyapisi.md`, `KEMGU_OS_Ag.md` (USB Ethernet, bağlantı kopması), yeni `KEMGU_OS_USB_Olaylari.md`.
- `codex21_ilerleme.md` ve `codex21_bulgular.md` tamam.

---

## 5. Kapılar (her bölümden sonra)
- O bölümün yeni kapıları ve sabotajları (çıktılarıyla).
- x86: `calistir_bm_x86_uefi_kabuk`, `calistir_bm_x86_uefi`, USB/depo kâhinleri, `make kem_os_usb.img`
  (FSCK satırları temiz), `bash otomasyon/chatgpt/dogrula.sh tests/drivers/usb/*_test.kem
  tests/drivers/disk/*_test.kem` ve `make calistir_chatgpt_kopru`.
- Paylaşılan `drivers/` değişikliğinde: `calistir_kem_os_arm`, `calistir_qemu_cekirdek`.
- `calistir_kapi_secici`, `calistir_kapi_butcesi`, `calistir_kapi_yuzey`.

## 6. Bitirince
- **Draft PR:** dal `codex/x86-gunluk-dalga21`. Gövde `codex21_ilerleme.md`: yirmi bölümün her biri için
  yapılanlar, kapılar ve sabotaj sonuçları (uygulanmayan sabotaj AÇIKÇA), süre.
- **`codex21_bulgular.md` içeriği:**
  - Taban ve son süre tabloları (yeni x86 QEMU kapıları ayrı).
  - Olay türü tablosu (Bölüm 2) ve enjeksiyon vakaları.
  - Port zamanlaması önce/sonra açılış süreleri.
  - ACPI: DSDT kök hipotezleri ve hangisinin sentetik testte nasıl ayırt edildiği.
  - Donanım matrisi sonuç tablosu (hücre başına süre ve sonuç).
  - USB Ethernet yapılandırma seçimi ve bağlantı kopması ölçümleri; gerçek adaptör farkları (doğrulanmamış).
  - FAT zaman damgası kökü.
  - Derleyici bulguları (C21-xxx).
  - Kalanlar ve VARSAYIM'lar (her VARSAYIM'ı nasıl doğrulanacağıyla birlikte).
- Auto-merge AÇMA, merge ETME; PR açıldıktan sonra commit'leri yeniden yazma.

## 7. Bu dalganın DIŞINDA
- Claude'un işi: derleyici (`src/`, `selfhost/`), E4k (bölge tahliyesi), LOOP G maddeleri, `DECISIONS_LOG.md`,
  D-numaraları, gerçek donanım tanı dalı (`donanim/tani`).
- Mehmet'in işi: imajı USB'ye yazma, gerçek makinede açma, fotoğraf/günlük getirme; sudo/root gerektiren her şey.
- Wi-Fi, GPU, ses, Bluetooth, S3 uyku, IPv6/TLS, ARM'e özgü işler.
