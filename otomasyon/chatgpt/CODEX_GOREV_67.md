# CODEX GÖREVİ 67 — KEMGU-OS Raspberry Pi port'u (birincil: Pi 3 ailesi / Zero 2 W; ikincil: Pi 4)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). Mevcut ARM64 yolu yalnız
QEMU `virt` kartında çalışıyor: `linker/bare-metal-aarch64.ld` (taban 0x40000000), PL011 0x09000000
(`runtime/kdl_runtime_uart_pl011.c`, `KDL_PL011_BASE` -D ile ezilebilir), GIC `runtime/mimari/arm64/kem_gic_hw.kem`
(GICv2 + GICv3), device tree okuyucu `runtime/kem_dtb.kem` (AH-1: yalnız başlık doğrulama; düğüm gezme YOK).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. **Öncelik
güncellendi (kullanıcı kararı, 19.12):** gerçek kart büyük olasılıkla UCUZ bir 64 bit Pi 3 ailesi kartı olacak — Pi 3B/3B+
veya Pi Zero 2 W (BCM2837/BCM2710A1, 4× Cortex-A53, çevre 0x3F000000; QEMU `raspi3b` ile AYNI aile). Bu yüzden Pi 3 ailesi
BİRİNCİL hedeftir ve raspi3b kâhinleri doğrudan gerçek kartı temsil eder; Pi 4 ikincil (aşağıdaki D bölümü). 32 bit
Pi Zero/Zero W (BCM2835, ARMv6) KAPSAM DIŞI. Uzun vadeli hedef KEMGU'nun
Raspberry Pi 4 Model B'de (BCM2711, 4× Cortex-A72, GIC-400, çevre birimleri 0xFE000000 "low peripheral" kipinde) seri
konsoldan kabuğa açılması; uzun vadede Pi 4, dalga 66 "Gizli Hat" ile şifreli telsiz bağlantısı kuran bir drone yardımcı
bilgisayarı olacak. Spark'taki QEMU 8.2 `raspi4b` İÇERMEZ; en yakını `raspi3b` (BCM2837: çevre 0x3F000000, GIC YOK —
yerel kesme denetleyicisi + bcm2835 armctrl, USB DWC2, SDHCI Arasan). Bu yüzden ortak olan (açılış biçimi, PL011, mailbox,
SDHCI, zamanlayıcı, çerçeve tamponu, spin-table SMP, DTB'den keşif) raspi3b'de KÂHİNLE sınanır; Pi 4'e özgü olan (GIC-400,
EMMC2 adresleri, PCIe + VL805 xHCI) sahte MMIO (`drivers/sim`) ile birim sınanır ve gerçek kartta Claude doğrular.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 67 dakikada ilerlemezse `codex67_bulgular.md`'ye kısa not yazıp geç.
**Kural:** `runtime/kdl_runtime*.c` derleyici çalışma zamanıdır — DOKUNMA; UART tabanı için mevcut `-D`/`--defsym` yolunu ya da
`.kem` sürücüsünü kullan. QEMU `virt` ARM64 kapılarının HİÇBİRİ değişmeden yeşil kalmalı (platform seçimi DTB'den; varsayılan
`virt` davranışı birebir korunur). Ürün yazılımı (start4.elf, fixup4.dat, bcm2711-rpi-4-b.dtb) İNDİRİLMEZ ve depoya konmaz;
belgede hangi dosyaların nereden alınacağı yazılır, Claude kullanıcı izniyle indirir.

**DALGA TABANI:** Bu dal `origin/main` (`568e52508c4f9032941d902ab4ffd0153d62a94b`) üstünde başlar. **Dalga 66 (Gizli Hat) AYNI ANDA ayrı bir Codex
oturumunda çalışıyor** (paralel deneme): onun alanına DOKUNMA — `drivers/kripto/**`, `drivers/ag/tls_*`, `drivers/ag/ssh_*`,
`drivers/ag/gizli*`, `tests/**/gizli*`, `tools/gizli/**`. Kabuk dosyalarında (`test/ornekler/kem_os_*kabuk*.kem`) değişikliği
küçük ve yerel tut (çakışmayı azaltmak için yeni komutları ayrı işlevlere koy). Tam takımlar Spark'ta bir kilitle sıraya girer:
`make ... test_tumu_olcum` diğer takım bitene kadar BEKLEYEBİLİR — bu normaldir, iptal etme. Teslimden (son tam takımdan)
önce `git merge origin/main` yap; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_67/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex67_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex67_bulgular.md`'ye **C67-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex67_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga67` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga67`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Platform keşfi
1. DTB düğüm gezme (AH-2): `/memory` (birden çok bölge), `/chosen` `stdout-path`, `compatible` ile UART (`arm,pl011`,
   `brcm,bcm2835-aux-uart`), kesme denetleyicisi (`arm,gic-400`, `arm,cortex-a15-gic`, `brcm,bcm2836-l1-intc`,
   `brcm,bcm2835-armctrl-ic`), `arm,armv8-timer`, SDHCI (`brcm,bcm2835-sdhci`, `brcm,bcm2711-emmc2`), `ranges` ile
   veri yolu → CPU adres çevirisi (Pi'de 0x7E000000 → 0x3F000000/0xFE000000 — ZORUNLU).
2. Kök `compatible` ile platform kimliği (`raspberrypi,4-model-b`, `raspberrypi,3-model-b`, `linux,dummy-virt`) ve
   `donanim rapor` satırı `PLATFORM ...`. Bozuk/eksik DTB'de açık tanı (panik değil, `virt` varsayımına sessiz düşme YOK).

## B. Açılış
3. `kernel8.img` biçimi: yükleme adresi 0x80000 için ayrı bağlayıcı betiği (`linker/bare-metal-aarch64-rpi.ld`), EL2→EL1
   geçişi (Pi ürün yazılımı EL2'de başlatır), BSS/yığın, X0'daki DTB adresinin korunması.
4. Spin-table SMP: `cpu-release-addr` (DTB'den; Pi'de 0xd8/0xe0/0xe8/0xf0) ile ikincil çekirdekleri uyandırma; 4 çekirdek.
5. `make rpi_imaj` → `build/rpi/` altında `kernel8.img` + `config.txt` (`arm_64bit=1`, `enable_uart=1`, `kernel=`,
   `uart_2ndstage=1`) — ürün yazılımı DOSYALARI YOK, yalnız listesi.

## C. Çevre birimleri (ortak Pi 3/Pi 4)
6. PL011 UART (Pi 4 0xFE201000, saat 48 MHz, 115200; GPIO14/15 alternatif işlev 0 ayarı), kabuk seri konsolda.
7. VideoCore mailbox özellik arayüzü: ARM bellek boyutu, kart sürümü, saat hızları, çerçeve tamponu (HDMI konsolu,
   mevcut `drivers/ekran` ile). Kart seri numarasını günlüğe YAZMA.
8. Kesme: Pi 3 yerel denetleyici + armctrl (raspi3b kâhini), Pi 4 GIC-400 (mevcut GICv2 kodu + DTB adresleri; sahte MMIO
   birim testi). ARM genel zamanlayıcısı ile zaman dilimi.
9. SDHCI: kart başlatma (CMD0/8/55+ACMD41/2/3/7, 4 bit, yüksek hız), blok okuma/yazma, FAT32 açılış bölümünün
   `/diskler/sd0p1` olarak bağlanması (önce salt okunur, sonra yazma kâhini). Pi 4 EMMC2 farkları belgelenir.

**→ 9. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Pi 4'e özgü
10. PCIe kök (`brcm,bcm2711-pcie`) başlatma + VL805 xHCI: mailbox "notify xhci reset" etiketi (0x00030058), sonra
    mevcut xHCI sürücüsü; sahte MMIO ile sıra sınaması. USB klavye/bellek gerçek kartta doğrulanacak.
11. Pi 4 ağ açılışı (TFTP netboot) için belge: EEPROM `BOOT_ORDER`, dnsmasq örnek yapılandırması (`tftp-root`, seri
    numarası dizini) — yalnız BELGE; sistem yapılandırmasına dokunma.

## E. Kapılar ve teslim
12. QEMU `raspi3b` kâhinleri (yeni kapılar `test_tumu`ya kayıtlı + `test/kapi_haritasi.tsv`): seri kabuğa açılış,
    `donanim rapor` PLATFORM/bellek, 4 çekirdek, SD'den FAT32 dosya okuma + yazma, çerçeve tamponu ekran görüntüsü.
    Her biri için sabotaj (ör. `ranges` çevirisini kapat → kırmızı).
13. `docs/drivers/rpi4_sinama.md`: gerekli donanım (Pi 4 2 GB+, 3,3 V USB-TTL seri dönüştürücü GPIO14/15/GND,
    microSD, 5 V 3 A güç), SD kart hazırlama (ürün yazılımı dosya listesi + sağlama toplamı nasıl doğrulanır), beklenen
    seri satırlar, sorun giderme; `belgeler/KEMGU_Raspberry_Pi.md` (mimari, platform soyutlaması).
14. `git merge origin/main` → `## Son tam takım` (yeşil); `codex67_ilerleme.md`, `codex67_bulgular.md`; draft PR.

## Ek havuz
0. Pi 3 ailesinde USB DWC2 (Pi 3B'nin Ethernet'i ve USB portları bu denetleyicinin arkasında: LAN9514/LAN7515) — BİRİNCİL
   hedef için yüksek değerli; en az USB çekirdek başlatma + aygıt numaralandırma, QEMU raspi3b `usb-kbd` kâhiniyle.
1. GENET Ethernet (`brcm,bcm2711-genet-v5`) sürücüsü, sahte MMIO; dalga 66 Gizli Hat'ın Pi'de koşması için.
2. GPIO + UART1/UART2..5 (Pi 4 ek UART'lar) — uçuş denetleyicisi (MAVLink) bağlantısı için seri port seçimi.
