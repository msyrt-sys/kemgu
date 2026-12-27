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

## Ek sürücüler

- Pi 3 DWC2 sürücüsü EP0 üzerinden doğrudan aygıtı veya hub ve ilk dolu
  portu tarar. QEMU'da USB klavye 2 adresini alır. Klavyenin tanınması
  tuş okuma veya USB üzerinden seri kabuk desteği anlamına gelmez.
  Gerçek Pi 3B/3B+ üzerindeki LAN9514/LAN7515 ayrıca sınanmalıdır.
- `drivers/rpi/genet.kem` GENET v5 için 16 girişli alım ve gönderim
  halkalarını yönetir. 1 Gbit tam çift yönlü bağlantı önceden kurulmuş
  kabul edilir. Taşıyıcı tanımlayıcı erişimlerinde DMA görünürlüğünden
  sorumludur. PHY anlaşması ve ağ yığını bağlantısı kartta henüz yoktur.
- Varsayılan olarak ek UART kapalıdır. Özel DTB'de `/chosen` altına
  `kemgu,ek-uart = <3 115200 48000000>;` özelliği koymak Pi 4'te
  UART3'ü seçer. Üç hücre port, baud ve Hz cinsinden saattir.
  Kullanılan pinler başka aygıta atanmış olmamalıdır. UART0 konsoluna
  dokunulmaz. `pi_hat_oku` veri yokken -1, `pi_hat_yaz` verici doluyken
  yanlış döner. Bu arayüz yalnız seri bayt taşır.

| Hat | TX ve RX | İşlev | Gereksinim |
|---|---|---|---|
| UART1 | GPIO32/33 | ALT5 | Sabit çekirdek saati ve pinleri yönlendiren özel kart. Standart 40 pin başlıkta yoktur. |
| UART2 | GPIO0/1 | ALT4 | Pi 4, HAT kimlik hattıyla çakışabilir |
| UART3 | GPIO4/5 | ALT4 | Pi 4 |
| UART4 | GPIO8/9 | ALT4 | Pi 4, SPI ile çakışabilir |
| UART5 | GPIO12/13 | ALT4 | Pi 4, PWM ile çakışabilir |

## Pi 4 ile kuyruk deneyi

`make rpi4_sd109` komutu yalnız `build/pi4-urun.img` ve
`build/pi4-deney.img` dosyalarını üretir. Her imajda ilk MBR bölümü
FAT32'dir. Araç kopyaladığı her dosyayı bölümden okuyup karşılaştırır.
Firmware dağıtılmaz. Elindeki uyumlu sürümden `start4.elf`, `fixup4.dat`,
`bcm2711-rpi-4-b.dtb` ve `overlays/disable-bt.dtbo` dosyalarını
`build/pi4-firmware/` altında aynı yollarla sağla. Dizin yoksa iki
imaj da yalnız KEMGU içeriğidir ve fiziksel açılışa hazır değildir.

`make calistir_pi109` aynı içerikleri geçici dizinde üretir. Model
varsa QEMU `raspi4b` üzerinde çekirdeği doğrudan yükler. Her iki
imajda dört vCPU, seri kabuk, yardım ve donanım raporunu sınar.
`smp_queue` ve `kuyruk` aynı işi çalıştırır. Deneyde yalnız önbellek
bakımı ve ona eşlik eden DSB çiftleri NOP olur. Üründe 32 turda
beklenen toplam `32 × (0² + … + 39²) = 657280`. Dört CPU da iş
almalı. Konuk sayıları QMP ile RAM'den ayrıca okunur.

### Fiziksel denetim listesi

- [ ] Yalnız kartta. Seri bağlantıyı yukarıdaki GPIO ve 115200 8N1
  ayarlarıyla, ürün yazılımı ve microSD içeriğini kart listesiyle denetle.
- [ ] Önce ürün imajında aşağıdaki oturumu kaydet. İlk 20 satır tek
  bellek bölgesi ve başarılı SD bağlaması içindir. Açılış tek başına
  20 satır üretmez. Köşeli alanlar kart ve zamana göre değişir.
  Ek bellek bölgesi başına bir BELLEK satırı daha bekle.

```text
KEMGU EL2 -> EL1 DTB [adres]
PLATFORM Pi 4
CPU 4
VC RAM [bayt] KART [revizyon] UART [Hz] ARM [Hz]
BELLEK [taban] [boy]
FAT32 /diskler/sd0p1 4bit HS=[0 veya 1] RO
pi> yardim
yardim | donanim rapor | kuyruk (smp_queue) | oku /diskler/sd0p1/AD | yaz /diskler/sd0p1/AD VERI
pi> donanim rapor
PLATFORM Pi 4
CPU 4
VC RAM [bayt] KART [revizyon] UART [Hz] ARM [Hz]
BELLEK [taban] [boy]
pi> kuyruk
KUYRUK tur=32 kayip=0 yinelenen=0 sira=0 us=[süre] toplam=657280 eksik_cpu=0
pi> smp_queue
KUYRUK tur=32 kayip=0 yinelenen=0 sira=0 us=[süre] toplam=657280 eksik_cpu=0
pi> smp_queue
KUYRUK tur=32 kayip=0 yinelenen=0 sira=0 us=[süre] toplam=657280 eksik_cpu=0
pi>
```

- [ ] Deney imajında ikinci satırın `DENEY BARIYERSIZ` olduğunu
  doğrula. Aynı komutlarla dört sayacı, toplamı ve süreyi kaydet.
  Deneyde hata görülmemesi bariyerlerin gereksizliğini kanıtlamaz.
- [ ] Yalnız kartta. Gerçek önbellek görünürlüğünü, EMMC2 hızını,
  HDMI çıkışını ve güç kesilip yeniden verildikten sonra ürün imajının
  açıldığını ayrıca denetle. QEMU firmware zincirini ölçmez.
