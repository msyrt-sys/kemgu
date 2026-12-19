# KEMGU Raspberry Pi seri konsolu

GPIO14 TX, GPIO15 RX ve ortak GND üzerinden 3,3 V TTL bağlantısı kullanın.
Terminali 115200 8N1, akış denetimi kapalı ayarlayın. `pi> ` isteminde
`yardim` komutları listeler. `donanim rapor` kart ailesini, çevrimiçi
çekirdek sayısını ve her RAM bölgesinin başlangıcını ve bayt sayısını
ondalık olarak verir. Enter satırı çalıştırır. BS ve DEL son karakteri
siler. 127 karakteri aşan satır işlenmez.

## SD dosya komutları

`oku /diskler/sd0p1/merhaba.txt` ilk MBR bölümünün FAT32 kökünden okur.
Kısa adlar (8.3, ASCII harf, rakam ve alt çizgi) ve 1–65536 bayt desteklenir.
Gerçek kart salt okunur açılır. Yalnız QEMU test ağacında
`yaz /diskler/sd0p1/merhaba.txt metin` mevcut, yazılabilir, tek sektörlük bir
dosyanın içeriğini aynı uzunlukta bir satırla değiştirir. Yeni dosya oluşturmaz.

## Açılış ve adresler

`boot/rpi/basla.S` X0'ı korur. EL2'den EL1h'ye geçer, BSS'yi sıfırlar ve
her işlemci için 64 KiB yığın ayırır. İmaj `0x80000` adresine bağlıdır.
Çalışma alanları 0x200000 çevresindedir. Önbellekler ve MMU kapalıdır.
Bu, seri bakım kabuğu olan ayrı bir Pi çekirdeğidir. `virt` çekirdeğinin
EL0 süreçleri, tam VFS'si ve ağ hizmetleri bu imaja bağlanmaz.

`runtime/kem_dtb.kem` ortak gezgindir. `runtime/mimari/arm64/rpi/kesif.kem`
önce başlığı, jetonları, dizgi sonlarını ve derinliği denetler. Kök compatible
kartı seçer. PL011 ve SDHCI adresleri üst veri yollarındaki ranges ile çevrilir.
RAM adresi sıfır olabilir. Her bölge ayrı raporlanır. Eksik veya bozuk ağaç
tanıyla durur. İkincil çekirdekler kendi MPIDR kayıtlarını yayımlayıp WFE'de
bekler. BSP'de sanal zamanlayıcının dilimi 10 ms'dir.

| Bileşen | Pi 3 ailesi | Pi 4 düşük çevre kipi |
|---|---|---|
| SoC çevre tabanı | 0x3f000000 | 0xfe000000 |
| PL011 | 0x3f201000 | 0xfe201000 |
| Kesme | BCM2836 yerel ve armctrl | GIC-400, GICv2 PPI 27 |
| SD | Arasan 0x3f300000 | EMMC2 0xfe340000 |
| USB | DWC2 | BCM2711 PCIe ve VL805 |

Pi 4 EMMC2 ayrı saat, pin yönlendirmesi ve DMA adres penceresine sahiptir.
PIO yolu DMA kullanmaz. Bu imaj ürün yazılımının pin ve saat hazırlığına
dayanır. Kart açılışında saat bölücüsü, 4 bit veri yolu, yüksek hız kabulü
ve FAT32 okuma ayrıca ölçülmelidir. QEMU yazma deneyi her çalışmada
yeniden üretilen disk imajında özel bir DTB izniyle açılır.

HDMI çıktısı VideoCore üzerinden ayrılan 640×480×32 alana depodaki
PSF glifleriyle çizilir. ASCII dışındaki dosya baytları seri hatta korunur.
QMP ekran karşılaştırması her pikseli konakta yeniden üretir.

[Donanım kontrol listesi](../docs/drivers/rpi4_sinama.md) ve
[Pi 4 ağ açılışı](../docs/drivers/rpi4_tftp.md) ayrı belgelerdir.

## Kartlar arasındaki sınırlar

Pi 3 SD1 pinleri GPIO48–53 ALT3 olarak seçilir. SDHCI saati yetenek
yazmacından alınır. Alan sıfırsa EMMC veya EMMC2 saati mailbox ile sorulur.
Başlangıçta 400 kHz, ardından kartın yanıtına göre en fazla 25 veya
50 MHz hedeflenir. Bu yol DMA kullanmadığından Pi 4'ün EMMC2 DMA adres
çevirisi doğrulanmış sayılmaz.

`drivers/rpi/pcie.kem` PCIe kökünü, giden pencereyi ve VL805 devrini
sıralayan bir istek üreticisidir. Mailbox 0x00030058 yanıtı doğrulanmadan
mevcut xHCI durum makinesi oluşturulmaz. Gerçek BAR ve DMA taşıyıcısı
kabukta bağlı değildir. Fiziksel kart deneyinden önce firmware sürümü
ve pencere ayarları gözden geçirilmelidir.
