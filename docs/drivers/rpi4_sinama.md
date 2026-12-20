# Raspberry Pi 3 ailesi ve Pi 4 doğrulama listesi

## Hangi sonuç hangi karta ait?

Birincil hedef Pi 3B, 3B+ ve Zero 2 W. QEMU 8.2'nin `raspi3b` modeli bu
ailenin açılış yolunu sınar. Zero ve Zero W'nin ARMv6 modelleri kapsam dışı.
Pi 4'te GIC-400 ve VL805 yalnız modelde sınandı. Gerçek kartta USB klavye,
USB bellek, EMMC2, ekran ve seri saat henüz doğrulanmadı.

## Hazırlık

- Pi 4 Model B için en az 2 GB RAM ve 5 V 3 A güç kaynağı, ayrıca microSD,
  HDMI ekran ve 3,3 V USB-TTL dönüştürücü gerekir.
- Güç kesikken GPIO14/TXD (fiziksel pin 8) ile dönüştürücü RX'i, GPIO15/RXD
  (pin 10) ile TX'i ve GND (pin 6) ile ortak toprağı bağlayın. Dönüştürücünün
  besleme ucunu bağlamayın. Seri uç 115200 8N1, akış denetimi kapalı.
- `make rpi_imaj` ile `build/rpi/kernel8.img`, `config.txt` ve
  `dosyalar.txt` üretilir. Bu işlem ürün yazılımı indirmez.
- Kart sahibi, Raspberry Pi'nin resmi `raspberrypi/firmware` deposunun
  `boot/` dizininden aynı sürüme ait dosyaları onaylı bir kopyadan sağlar.
  Kartın kendi DTB'si gerekir. `tests/qemu/rpi_dtb.py` donanımda kullanılmaz.

| Kart | Gerekli dosyalar |
|---|---|
| Pi 3B | bootcode.bin, start.elf, fixup.dat, bcm2710-rpi-3-b.dtb |
| Pi 3B+ | bootcode.bin, start.elf, fixup.dat, bcm2710-rpi-3-b-plus.dtb |
| Zero 2 W | bootcode.bin, start.elf, fixup.dat, bcm2710-rpi-zero-2-w.dtb |
| Pi 4B | start4.elf, fixup4.dat, bcm2711-rpi-4-b.dtb |
| Hepsi | overlays/disable-bt.dtbo, config.txt, kernel8.img |

Önceden hazırlanmış boş bir MBR kartın ilk FAT32 bölümüne dosyaları
tablodaki göreli yollarıyla kopyalayın. `config.txt` içinde `arm_64bit=1`,
`kernel=kernel8.img`, `enable_uart=1`, `uart_2ndstage=1`,
`dtoverlay=disable-bt` ve `init_uart_clock=48000000` bulunmalı.
Mevcut bir işletim sisteminin açılış bölümünü kullanmayın.

Ürün yazılımı kaynağını ve sabit sürüm kimliğini ayrıca doğrulayın.
Kaynak dizininde `sha256sum kernel8.img config.txt` ve tablodaki diğer
dosya yollarıyla bir SHA-256 listesi oluşturun. Listeyi kart dışında tutun.
Yeniden takılan kartın FAT32 kökünde `sha256sum -c /yol/SHA256SUMS`
ile her girdi için OK arayın. Bu karşılaştırma kopyalama bütünlüğünü sınar.

## Beklenen gözlemler

`make -f tests/drivers/Makefile.drivers test-dalga67` fiziksel aygıt kullanmaz.
Örnek QEMU seri açılışı aşağıdadır.

```text
KEMGU EL2 -> EL1 DTB 134217728
PLATFORM Pi 3
CPU 4
VC RAM 1006632960 KART 10494082 UART 3000000 ARM 700000000
BELLEK 0 1006632960
FAT32 /diskler/sd0p1 4bit HS=1 RO
pi>
```

Gerçek kartın DTB adresi, revizyonu, belleği ve saatleri farklı olabilir.
Pi 4'te `PLATFORM Pi 4` beklenir. `donanim rapor` ve `yardim` komutlarını
deneyin. FAT32 bağlıysa `oku /diskler/sd0p1/config.txt` çıktısını kaynakla
karşılaştırın. Kartın seri numarasını kaydetmeyin. Pi 4 klavye ve bellek
deneyleri için gerçek PCIe taşıyıcısı ile xHCI bağlantısı ayrıca gerekir.

## Sorun giderme

| Gözlem | Denetim |
|---|---|
| Hiç çıktı yok | Güç, ortak toprak, TX/RX çapraz bağlantısı, doğru DTB ve PL011 yönlendirmesi |
| Bozuk karakterler | UART saati ve 115200 8N1. QEMU mailbox 3 MHz bildirirken bu imajın bölenleri 48 MHz içindir. |
| DTB yok veya bozuk | X0, doğru kartın DTB dosyası, dosya bütünlüğü ve ilk yükleme adresi |
| UART adresi geçersiz | `soc/ranges`, Pi 4 düşük çevre kipi ve etkin PL011 düğümü |
| CPU 4 görülmüyor | spin-table yöntemi, cpu-release-addr ve ürün yazılımı sürümü |
| HDMI hata | Ekran bağlı mı, mailbox 640×480×32 ve yeterli satır adımı döndürüyor mu |
| SD HATA | Son CMD numarası, kart yönlendirmesi, MBR bölüm türü 0x0b/0x0c, 512 bayt sektör ve FAT32 BPB |

## Ölçümün sınırı

QEMU, test ağacını kendi RAM boyutuyla günceller. 960 MiB kullanılabilir
bellek bu modele özgüdür. Testteki ek UART yalnız seçildiğinde açılır.
Pi 4 EMMC2 denetleyicisinin ayrı güç, pin ve saat koşulları kartta
doğrulanmalıdır. Yüksek hız isteğini reddeden kartta HS=0 beklenir.
