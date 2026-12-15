# CODEX GÖREVİ 46 — Masaüstü hedefi 9. adım: uzun oturum belleği ve gerçek donanım için tanı altyapısı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Windows/WSL2 koşucusu zamanlamaya duyarlı kapılarda aralıklı kırmızı verdiği için (C41-003) onaylayıcı tam takım YALNIZ Spark'ta: `make test_tumu_olcum`, D7c2 (D-926: yapı alanları varsayılan gizli).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de günlük kullanılabilir masaüstü. Aday makine Lenovo ThinkCentre M900 Tiny (Q170, i5-6500T, Intel I219-LM,
Intel HDA, M.2 SATA, xHCI, DisplayPort). Fiziksel makinede ilk açılışlarda seri port olmayacak; sorunları ancak ekrandan,
diskten ve ağdan okuyabileceğiz. Bu dalga iki iş yapar: (1) Dalga 45'te ölçülen uzun oturum bellek büyümesini (C45-002)
kökünden düzeltir, (2) fiziksel makinede hata ayıklamayı mümkün kılan kalıcı günlük ve tanı araçlarını kurar.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP üzerindeki günlükler konakta imaj okunarak, ağ günlükleri 127.0.0.1 üzerinde dinleyen yerel
bir alıcıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex46_bulgular.md`'ye **C46-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını
YÜKSELTME.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex46_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-45 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex46_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum` (yalnız Spark; koşucu kullanma);
  sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga46_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga46`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## Ö. ThinkCentre M900 Tiny hazırlığı — ÖNCE BU (makine alındı, birkaç gün içinde gelecek)

Makine: Lenovo ThinkCentre M900 Tiny, makine tipi 10FL — Intel Q170, i5-6500T (vPro), 8 GB DDR4, 256 GB M.2 SATA SSD,
Intel I219-LM, Intel HDA (Realtek codec), xHCI (ön 2 + arka 4 USB 3.0), 2× DisplayPort + VGA, HDMI yok, PS/2 yok.
Açılış USB bellekten olacak; iç SSD'deki Windows'a dokunulmayacak.

Ö1. **Gerçek donanım düzeltmelerini main'e taşı.** Yerel `donanim/tani` dalında (bu depoda, `git log origin/main..donanim/tani`)
    HP x360 dizüstünde gerçek donanımda bulunmuş ve QEMU'nun göstermediği düzeltmeler var: xHCI BAR boyunun PCI ölçümüyle
    alınması (sabit 16 KB değil), BIOS→OS USB devri (USBLEGSUP), HCRST sonrası port taramasından önce bağlantı bekleme,
    eş zamanlı uçta wMaxPacketSize=0'ın geçerli sayılması, bileşik aygıtın fazla/desteklenmeyen uçlarının atlanması,
    0x21'in yalnız HID arayüzünde HID tanımlayıcısı sayılması, Stop Endpoint sonrası Intel "Stopped" (26/27) olayı ve başka
    yuvanın aktarım olayının atlanması, GPT yedek başlığının diskin sonunda olma şartının kaldırılması, COM1 yoksa seri
    portun yoklanmaması (D-866). Bunları temiz commit'lerle taşı. "TANI (yerel)" commit'lerini (renk çubukları, günlüğün
    doğrudan ekrana basılması, `/tani.txt`) TAŞIMA; onların kalıcı karşılığı B bölümü. Her düzeltme için QEMU'da üretilebilen
    bir regresyon şekli kur (QEMU seçenekleriyle ya da kayıt modeli birim testiyle); üretilemeyenleri belgele.
Ö2. **M900 Tiny kimlik tablosu:** I219-LM 8086:156F, xHCI 8086:A12F, SATA AHCI (Sunrise Point; RAID kipinde de sınıf
    koduyla bul), HDA 8086:A170, MEI 8086:A13A, AMT SOL (KT) 8086:A13D, HD Graphics 530 8086:1912. Donanım raporu makineyi
    tanır, eşlenen/eşlenmeyen her aygıtı ve neden eşlenmediğini yazar.
Ö3. **I219 (PCH) ağ kartı yolu:** 82574'ten farkları (PHY erişimi MDIC üzerinden, ULP çıkışı, ME/AMT etkinken yazılım/
    donanım semaforu EXTCNF_CTRL.SWFLAG ve FWSM, PHY sıfırlama sırası) Intel belgelerine göre uygulanır; her adımda
    kayıt değerleri kalıcı günlüğe yazılır, başarısızlıkta zarif düşülür (ağ yok, masaüstü açılır). QEMU e1000e regresyonu
    bozulmaz; I219'a özgü yollar kayıt modeli birim testiyle.
Ö4. **AMT Serial-over-LAN konsolu:** PCI seri denetleyici (sınıf 0x0700/16550 uyumlu; KT 8086:A13D) için genel PCI 16550
    sürücüsü. QEMU'da `-device pci-serial` ile doğrulanır; çekirdek günlüğü ve kabuk bu porttan da akar (COM1 yoksa bile).
Ö5. **HDA codec:** codec satıcı/aygıt kimliği ve widget ağacı özeti günlüğe yazılır; Realtek ALC ailesi için hoparlör/
    kulaklık pin seçimi genel yoldan; codec tanınmazsa ses zarif düşer.
Ö6. **USB açılış imajı ve kılavuz:** `make` hedefiyle USB belleğe yazılacak imaj (`build/` altında; günlük için ayrı bölüm)
    ve `belgeler/M900_Tiny_Ilk_Acilis.md`: BIOS ayarları (F1; Secure Boot kapalı, USB önyükleme açık, CSM kapalı),
    imajın belleğe yazılması (kullanıcı yapar, komut örneği `lsblk` doğrulamasıyla), ilk açılışta beklenen ekranlar,
    günlüklerin başka bilgisayarda okunması, MEBx (Ctrl+P) ile AMT etkinleştirme ve SOL'un dinlenmesi, sorun giderme.
Ö7. **Ağdan açılış (UEFI PXE / HTTP boot):** M900 her açılışta KEMGU'nun son sürümünü kablo üzerinden geliştirme
    makinesinden çekebilsin; USB'ye yeniden yazmak gerekmesin. Yerel bir TFTP/HTTP + DHCP sunucu yapılandırması
    (`tools/` altında, kullanıcı yetkisiyle çalışır, root gerektirmeyen portlar ya da açık kurulum adımı belgede) ve
    QEMU'da OVMF ağ önyüklemesiyle uçtan uca doğrulama (QEMU kullanıcı ağı, yalnız 127.0.0.1). Kılavuza BIOS'ta ağ
    önyüklemesinin açılması eklenir.
Ö8. **AMT ile uzaktan çalışma kılavuzu:** MEBx'te AMT'nin etkinleştirilmesi, geliştirme makinesinden güç açma/kapama/
    yeniden başlatma ve SOL konsolunun dinlenmesi için açık kaynak araçlarla (ör. amtterm / meshcmd benzeri) betik
    taslağı `tools/amt/` altında; ağ adresi ve parola kullanıcı tarafından girilir, depoya yazılmaz. Gerçek AMT'ye
    bağlanma bu dalgada YAPILMAZ (aygıt yok); betikler sahte bir yerel sunucuya karşı birim testle doğrulanır.
    Ö bölümü bittiğinde bir ARA TAM TAKIM koş (`## Ara tam takım Ö`).

## A. Uzun oturum belleği (C45-002) — Claude'un ölçümü aşağıda, ÖNCE OKU


Ölçüm: çekirdek IR'ında her `kdl_bolge_olustur/serbest/ekle` çağrısı çağıran işlevi kaydeden izle
değiştirildi, `kdl_bolge_ayir` ise o an çalışan kullanıcı işlevine göre bayt saydı (yama:
scratchpad bolge_iz_kancalari.patch; tests/qemu/dalga43_yuk.py kancası). 200-300 sn `dalga43_yuk` (C).

Bulgu:
- Bölge SIZINTISI YOK: canlı bölge sayısı sabit (genel + kabuk×2 + kb_zincir_yurut + kb_komut_tek).
- Büyüyen tek şey `kabuk` işlevinin döngü-turu bölgesi: masaüstü TEK bir kabuk komutu (`ks_komut` →
  `ks_bekle` döngüsü) olarak koştuğu için o tur oturum boyunca bitmiyor, tahliye hiç tetiklenmiyor.
  160 olayda 1 → 35 blok (~2,2 MB). Dosya kabuğu testinde (dalga12) aynı bölge her komuttan sonra 1 bloğa iniyor.
- Süreç başına (ssh / indir) ~37–40 KB bu bölgeye yazılıyor. İşlev dağılımı (olay başına, yaklaşık):
  drivers.blok.onbellek.kopya 5,5–6,5 KB · fat32_sektor.fat_sektor_okuma_plani 3,4–4,5 KB ·
  fat32_imaj.imaj_girdi_kayitlari ~3 KB · ks_elf_plan ~2,3 KB · bm_bellek_oku ~1,9 KB ·
  bayt.bayt_sifir ~2 KB · gc.gc_bos ~1,7 KB · fs.yol.yol_bol ~1,7 KB · dizin_coz ~1,2 KB.
  Yani her süreç başlatmada ELF dosyasının diskten okunması (önbellek sektör kopyaları, FAT okuma planı,
  dizin çözümü, yol parçalama) ve ELF planı, `&değişken` uzun ömürlü durum (`KabukDisk d`,
  `KsKabukSureci p`) üzerinden çağrıldığı için çağıranın bölgesine — yani bitmeyen kabuk turuna — düşüyor.

Öneri (çekirdek/sürücü tarafı, Codex kapsamı):
1. `ks_bekle` içindeki süreç başlatma / ELF yükleme yolunu, sonucu yalnız skaler (pid, hata kodu) ya da
   önceden ayrılmış tampona YERİNDE yazan bir yardımcıya taşı; geçiciler o yardımcının yerel bölgesinde
   kalır ve dönüşte serbest bırakılır (D-775: skaler dönüşlü çağrı ρ_yerel alır).
2. `onbellek_oku` kopya döndürmek yerine çağıranın tamponuna yazsın (dizi_yaz) ya da kayıt içi dilim versin.
3. Kabul kapısı: dalga43 kısa yükünde `kabuk` bölgesinin blok sayısı olaylardan bağımsız sabit kalmalı
   (ör. 100 ssh+indir sonrası ≤ 2 blok büyüme); iki derleyici.

1. Ölçümü tekrarla: `kabuk` döngü bölgesinin blok sayısını ve kullanılan baytını dalga43 kısa yükünde (iki derleyici) olay
   başına kaydeden kalıcı bir kapı kur (QMP ile çekirdek sembollerinden okunur; derleyiciye kanca ekleme).
2. Süreç başlatma / ELF yükleme yolunu yeniden yapılandır (öneri 1-2): geçiciler kalıcı duruma yazılmasın.
3. Diğer kalemler (FAT okuma planı, dizin çözümü, yol parçalama) için de aynı ilke; kapı: 100 ssh+indir sonrası `kabuk`
   bölgesi ≤ 2 blok büyür ve çekirdek canlı yığın eğimi 4 saatlik yükte ≤ 50 KB/saat (iki derleyici).
4. Masaüstü sürecinde kalan eğim varsa aynı ölçümle bul ve düzelt.

## B. Kalıcı tanı kayıtları
5. Açılış günlüğü: çekirdek iletileri ESP'de `/EFI/KEMGU/GUNLUK.TXT` dosyasına halka tampon olarak yazılır (son N açılış,
   açılış sayacı, zaman damgası); günlük yazılamazsa açılış yine sürer. Konakta imajdan okunup doğrulanır.
6. Panik dökümü: panikte ekrana okunaklı bir özet (ileti, kayıtlar, yığın izi denemesi, son 20 günlük satırı) ve ESP'ye
   `/EFI/KEMGU/PANIK.TXT`; bir sonraki açılışta masaüstü "önceki açılış hatayla bitti" bildirimi gösterir.
7. Donanım raporu (`/ev/donanim.txt`) açılışta ESP'ye de kopyalanır; PCI kimlikleri, eşlenen/eşlenmeyen sürücüler, ACPI
   tablo listesi, bellek haritası özeti.

## C. Canlı tanı kanalları
8. Ağ günlüğü: UDP ile yerel ağa günlük akışı (hedef adres ayarlardan; varsayılan kapalı). QEMU'da 127.0.0.1 alıcısıyla
   doğrulanır; ağ kartı yoksa zarif düşer.
9. USB-seri konsol (FT232/CDC ACM) erken etkinleştirme: aygıt takılıysa çekirdek iletileri oraya da akar.
10. Açılış menüsü (UEFI yükleyicide, 3 sn): normal / güvenli kip (yalnız GOP + PS/2/USB HID + AHCI; ağ, ses, SMP kapalı) /
    ayrıntılı günlük. Seçim kalıcı değildir.
11. Sürücü kara listesi: ayarlardan ya da açılış menüsünden tek tek sürücü devre dışı bırakma (`/EFI/KEMGU/AYAR.TXT`).

## D. Mini PC eşdeğeri uçtan uca
12. M900 Tiny'ye en yakın QEMU yapılandırması (q35, ich9-ahci + M.2 SATA eşdeğeri, e1000e, intel-hda, xHCI, 2 ekran
    çözünürlüğü) ile kurulu imajdan uçtan uca açılış, masaüstü, ağ, ses ve kapanış; iki derleyici.
13. Kurulum aracı: USB bellekten açılıp iç diske (build/ altındaki imaj) KEMGU kurulumu — bölümleme, ESP, dosya sistemi,
    yeniden açılış; mevcut bölümleri silmeden önce açık onay ekranı.
14. Kılavuz: fiziksel makinede ilk açılış, günlüklerin okunması (başka bir bilgisayarda ESP'yi takıp `GUNLUK.TXT`), ağ
    günlüğünün dinlenmesi, güvenli kip.

## E. Teslim
15. ARM64 paritesi: kalıcı günlük ve panik dökümü ARM64 QEMU'da da (uygulanabilen kısımlar).
16. Performans: açılış süresi ölçümü; günlük yazımının açılışa etkisi ≤ %5.
17. İki ardışık yeşil tam takım; `codex46_ilerleme.md`, `codex46_bulgular.md`; draft PR.

## Ek havuz
1. Günlük görüntüleyici uygulaması (masaüstünde ESP günlüklerini ve ağ günlüğü durumunu gösterir).
2. Açılışta bellek testi seçeneği (basit desen yaz-oku) — sonuç günlüğe.
3. Çekirdek iletilerinde düzey (bilgi/uyarı/hata) ve süzgeç.
