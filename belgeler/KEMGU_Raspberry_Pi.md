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
Çalışma alanları 0x200000 çevresindedir. Önbellekler kapalıdır. MMU yalnız kuyruk deneyi sırasında açılır.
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

## Pi 3B ile dört çekirdekli kuyruk deneyi

1. Depo kökünde aşağıdaki komutları çalıştırın. İlk komut ürün ve deney
   dizinlerini ayrı hazırlar. İkincisi geçici dizinde aynı paketlemeyi,
   nesne dökümünü, tam imaj farkını ve iki QEMU açılışını sınar.

   ```sh
   make -j1 rpi_kuyruk_imajlari
   make -j1 calistir_pi_kuyruk
   ```

2. Yalnız deneye ayrılmış, **önceden FAT32 biçimlendirilmiş** bir SD kartın
   ilk bölümünü kullanın. Kartın mevcut Pi ürün yazılımında `bootcode.bin`,
   `start.elf`, `fixup.dat`, `bcm2710-rpi-3-b.dtb` ve
   `overlays/disable-bt.dtbo` bulunduğunu doğrulayın. Depo bu dosyaları
   dağıtmaz. Önce `urun`, ikinci geçişte `deney` seçin. Aşağıdaki adım
   yalnız kart başında uygulanır. İki dosya değişeceği için önce yedek alın.
   `AYGIT` alanını **bölüm** adıyla, `SD` alanını o bölümün mevcut bağlama
   diziniyle doldurun. Adlar boşken kopya alınmaz.

   ```sh
   AYGIT=''
   SD=''
   KIP=urun
   (
     set -eu
     test -n "$AYGIT" && test -n "$SD" || exit 1
     test "$(findmnt -n -o SOURCE --mountpoint "$SD")" = "$AYGIT"
     test "$(findmnt -n -o FSTYPE --mountpoint "$SD")" = vfat
     for ad in bootcode.bin start.elf fixup.dat bcm2710-rpi-3-b.dtb overlays/disable-bt.dtbo
     do
       test -s "$SD/$ad"
     done
     cp "build/pi87/$KIP/config.txt" "build/pi87/$KIP/kernel8.img" "$SD/"
     sync -f "$SD"
     cmp "build/pi87/$KIP/kernel8.img" "$SD/kernel8.img"
     umount "$SD"
   )
   ```

3. Güç kapalıyken kartı takın. 3,3 V TTL dönüştürücünün RX ucunu GPIO14
   TX'e, TX ucunu GPIO15 RX'e bağlayın. GND ortak, besleme ucu boş kalsın.
   Seri terminali 115200 baud, 8N1, akış denetimsiz, Enter = CR ve kayıt
   açık olarak başlatın. Güç verin. Üründe deney satırı bulunmaz.
   Deneyde `DENEY BARIYERSIZ` görünmelidir. `CPU 4` ve `pi> ` bekleyin.
   İstemde sırasıyla `donanim rapor`, `kuyruk`, `kuyruk` girin.

   ```text
   pi> kuyruk
   KUYRUK tur=32 kayip=0 yinelenen=0 sira=0 us=378362 toplam=657280 eksik_cpu=0
   pi>
   ```

4. Örnek süre QEMU'dan gelir ve değişir. Her tur 40 iş alır.
   Beklenen toplam `32 × sum(i*i for i in range(40))` değeridir.
   Sıra, kilit altındaki alım sırasıdır. En az bir çekirdeği boş geçen
   turların çekirdek eksikleri ayrıca sayılır. Çıktı gelmezse son satırı
   ve bekleme süresini kaydedin. Gücü kesip aynı kartta `KIP=deney` ile
   tekrarlayın. Sonunda ürünü geri yükleyin.

| Tarih, kart, sürüm | İmaj | Tur | Kayıp | Yinelenen | Sıra | µs | Toplam | Eksik CPU | Seri kayıt |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| | Ürün | | | | | | | | |
| | Deney | | | | | | | | |

Deneyde yalnız kuyruktaki `dc civac`, `dc ivac` ve hemen arkalarındaki
`dsb sy` komutları NOP olur. Kilit ve uyandırma bariyerleri kalır.
QEMU TCG sonucundan zayıf bellek sıralaması hakkında hüküm çıkmaz.
Pi'de tüm çekirdekler kuyruk sırasında aynı önbelleksiz Normal bellek
eşlemesini kullanır. İki imajın kartta da geçmesi, önbellek bakımı
gereksizdir anlamına gelmez. Bu durumda sabotaj ayırt edilmemiştir.
