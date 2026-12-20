# Dalga 67 · Raspberry Pi

20 Aralık 00.08, Spark aarch64, QEMU 8.2.2 TCG. Görev dfba7f13.
Kurulum af85c634 ile kök Makefile kaydı ayrı yapıldı (Makefile seçimi zorunlu tam takım).
Kapı kayıt ve seçici denetimi geçti. Bölüm kapısı `make calistir_rpi`,
seçici `make test_secili TABAN=<önceki bölüm sonu>`. Saatler İstanbul.
- **1** · C ve self-host ile Pi 3/4, iki memory düğümünde üç bölge, stdout-path, UART, kesme, SD ve bozuk ağaçlar geçti. ranges iptali UART adresinde kırmızı.
  Seçici af85c634 · 5 hedef, ilk rc=2 (virt E010), sabit uzunluk adresi korununca aynı 5 hedef rc=0.
- **2** · Kök compatible listesi ve PLATFORM satırları iki derleyicide geçti. Eksik DTB için virt döndürülünce rc=2. Seri komut bölüm 6 ile bağlandı.
  Seçici a94c591e · 1 hedef, rc=0 · 00.19
- **3** · 0x80000 giriş, BSS ve EL2 → EL1. QMP iki derleyicide 134217728 adresindeki gerçek ağacı okudu. X0 kaydını sıfırlama kırmızı.
  Seçici 927a3b8d · 1 hedef, rc=0 · 00.20
- **4** · C/self, QMP dört CPU, üç release adresi ve MPIDR kaydı doğrulandı. Üçüncü AP atlanınca CPU 3, rc=2.
  Seçici ca78aa96 · 1 hedef, rc=0 · 00.21
- **5** · make rpi_imaj ve paketle QEMU geçti. Yalnız imaj, config.txt ve dosyalar.txt. arm_64bit=0 mutasyonu reddedildi.
  Seçici 3d3cbf4d · 1 hedef, rc=0 · 00.22
- **6** · GPIO14/15 ALT0, 48 MHz, 115200, yardım ve donanim rapor. İki derleyicide DTB bellek boyu QMP ile aynı, eksik komut ve uzun satır reddedildi. 128 sınırı kırmızı.
  Seçici 1e3f6daa · 3 hedef, rc=0 · 00.26
- **7** · Mailbox ARM RAM, sürüm ve iki saat okundu. C/self QMP 640×480 eşit. Beyazı bir bit değiştirme 2359 piksel farkı verdi. QEMU UART 3 MHz bildiriyor, config.txt kartta 48 MHz ister.
  Seçici e0ae78ca · 5 hedef, rc=0 · 00.30
- **8** · 10 ms CNTV dilimi ve gerçekzamanlı ISR. Yerel yönlendirme sıfırlanınca QMP sayacı 0 kaldı. GICD etkinleştirmesi silinince Pi 4 MMIO sırası kırmızı. İki derleyicide geçti.
  Seçici 736b8ff6 · 1 hedef, rc=0 · 00.27
- **9** · SDHCI 4 bit yüksek hız, MBR, FAT32 kök 8.3, 1300 bayt zincir, bozuk BPB ve salt okunur kapısı geçti. C/self 0 ve 1 yazma, 64 MiB bölüm birebir. CMD24 atlanınca geri okuma kırmızı.
  Seçici 3e59ef02 · 3 hedef, rc=0 · 00.34
- **10** · C/self Pi 4 MMIO modeli, bağlantı süre aşımı, yanlış VID, eksik mailbox yanıtı ve xhci_adim ilk isteği geçti. 0x30059 mutasyonu rc=1. Fiziksel VL805 doğrulanmadı.
  Seçici 6f2d4983 · 6 hedef, rc=0 · 00.38

## Ara tam takım 10

`bf7fe11d` üzerinde `make -j10 --output-sync=target test_tumu_olcum`
00.38.14'te istendi, kilit 00.52.05'te alındı. 24 dk 51 sn, 266 kapı,
rc=2. Pi geçti. Tek kırmızı `calistir_check_kapisi` oldu (T002).
Kapının tanı için bıraktığı bir geçici dizin disk denetimine de yansıdı.
Bu koşumda bütçe uyarıları vardı. Tavanlar değişmedi. İkinci tam
ölçüm birleştirme sonrası teslimde yapıldı.

- **10b** · Kabuk mimari parçaların yanına taşındı. Birleşik ARM64 tip kontrolü eklendi. Tek başına calistir_check_kapisi 415 geçti, 25 muaf, 0 ret. test-dalga67 geçti.
  Seçici bf7fe11d · 3 hedef, rc=0 · 01.21

## Kapılar ve belgeler

- **11** · dnsmasq --test örnek bloğu kabul etti. BOOT_ORDER içinden ağ seçeneği kaldırılınca rc=1. Hizmet açılmadı.
  Seçici 410e2006 · 2 hedef, rc=0 · 01.24
- **12** · Takımda calistir_rpi. İki derleyicide seri baytlar birebir, SD komut izi ve GPIO doğrulandı. Çoklu PL011, eksik DTB, kapalı UART, yanlış kart denendi. 128 MiB imajın tamamı ve DTB rezervasyon sınırları denetlendi. Boş glif, yanlış PLATFORM, ATAG, baud böleni ve bölüm dışındaki son bayt ayrı ayrı kırmızı. SCB boyu ve VL805 hata yolları denetlendi.
  Seçici 479c75c8 · 3 hedef, rc=0 · 01.25
- **13** · Firmware listesi, yapılandırma, kart gereksinimleri ve adresler denetlendi. start4.elf eksik bırakılınca rc=1.
  Seçici 1f6152a9 · 4 hedef, rc=0 · 01.28

## Ek havuz

- **E0** · İki derleyicide QMP hub 1, HID klavye 2 adresinde. Boş port, ekran ve seri eşitliği geçti. İkinci aygıtı atlama kırmızı. Tuş aktarımı kapsam dışı.
  Seçici 01d738bc · 2 hedef, rc=0 · 01.29
- **E1** · Sahte MMIO C/self, 17 çerçeve, halka devri, RX taşması, kısa DMA ve TX zaman aşımı. FCS boyu bir eksik çıkarılınca kırmızı. PHY ve gerçek ağ doğrulanmadı.
  Seçici 76e98a8a · 2 hedef, rc=0 · 01.29
- **E2** · UART1 GPIO32/33 QMP, UART1–5 sahte MMIO, pin komşuları, bölücüler, TX dolu/RX boş ve geçersiz seçim C/self geçti. Hatalı ALT kırmızı.
  Seçici f803d11e · 3 hedef, ilk süreç SIGTERM ile kesildi (143). Aynı tabanla tekrar rc=0 · 01.33

## Teslim hazırlığı

- **14a** · İlk lint eski kapsamdan dolayı Makefile ve görev dosyasını reddetti. 67. dalga için kayıt yapıldı. 14 yasak örnek ve görev dosyasının yanlış commit ile karşılaştırılması reddedildi. Makefile yalnız bu görevde kabul edildi. Lint tekrar geçti.
  Seçici d1909f6a · 2 hedef, rc=0 · 01.34

## Son tam takım

`git fetch origin main` ve `git merge origin/main` çalıştı. 568e5250
zaten dalın atasıydı. Rebase yapılmadı. Geçici dizinler temizlendi.
`f7ebfc5b` üzerinde `make -j10 --output-sync=target test_tumu_olcum`
01.34.46'da istendi, kilit 01.35.46'da alındı. Bitiş 01.56.22.
265 kapı, 20 dk 36 sn, rc=0. Tip kontrolü, virt ve Pi geçti.
Geçici dizin sayısı önce ve sonra 0. Rapor 3 süre bütçesi uyarısı
verdi. Tavanlar değiştirilmedi. Tam takım toplam iki kez koşuldu.

Bütçe uyarıları `calistir_kem_os_arm_ag`, `calistir_bm_x86_boru` ve
`calistir_cekirdek_onbellek` hedeflerine ait. Geçmiş medyana göre
`calistir_runtime_link_test` ve `calistir_dizi_sinir_test` daha yavaştı.
Ara raporda olup son ölçümde ayrı satırı olmayan tek hedef
`calistir_uart_merhaba_bare_metal` ayrıca çalıştırıldı, rc=0.
Pi kapısı iki derleyiciyle geçti. Tip kontrolünde 415 geçti,
25 mevcut muafiyet vardı ve ret yoktu.

### Sonuç

- 1–14 ve E0–E2 işlendi. Yeni takım kapısı `calistir_rpi`.
  C ve self-host için ayrı ayrı 7 QEMU açılışı, 6 PCIe ve 7 GENET
  sınaması, ayrıca DTB, GIC ve seri birim denetimleri var.
  21 işlev ve belge mutasyonuna ek olarak yanlış görev commit'i
  deneyi de kırmızı oldu. Kapsam sınaması 14 yasak örneği reddetti.
- `make rpi_imaj`, `make -f tests/drivers/Makefile.drivers test-dalga67`,
  aynı alt Makefile ile `lint`, kapı kaydı, bütçe, yüzey, paylaşım
  ve seçici denetimleri geçti. `git diff --check origin/main` temiz.
  Kapsam içindeki 44 yoldan biri Claude'un değiştirilmemiş görev dosyası.
- Firmware indirilmedi. Fiziksel kart deneyi ve donanımda doğrulanması
  gerekenler [bulgular](codex67_bulgular.md) içinde.
- **14** · Birleştirme sonrası son ölçüm ve kapsam sonuçları kaydedildi. Kapsam mutasyonu 14a altında. Taslak PR için dal codex/dalga67.
  Seçici f7ebfc5b · 2 hedef, rc=0 · 02.00

Toplam yerel çalışma süresi yaklaşık 1 saat 52 dakika (00.08–02.00, kilit beklemeleri dahil).
