# KEMGU-OS gerçek donanım denemesi

## Mini masaüstünde ilk deneme

İlk açılış kontrol listesinde yalnız kendi makinenizin sütununu izleyin.
Önce [ortak USB imajını](M900_Tiny_Ilk_Acilis.md#usb-imajı) hazırlayın.
Mevcut firmware ayarları ile kurtarma bilgilerini saklayın. Yedekli,
boş bir USB kullanın. İlk denemede iç diske kurulum yapmayın.

| Kontrol | Lenovo ThinkCentre M900 Tiny | HP EliteDesk 800 G6 Desktop Mini |
| --- | --- | --- |
| ☐ Ekran ve giriş | DisplayPort veya VGA, USB klavye | DisplayPort ve USB klavye |
| ☐ Firmware | [F1](M900_Tiny_Ilk_Acilis.md#bios), UEFI ve USB açık, CSM kapalı | [Esc → F10](G6_Mini_Ilk_Acilis.md#usb-ile-deneme), UEFI USB açık, Sure Start açık |
| ☐ İsteğe bağlı SOL | [M900 MEBx ve SOL](M900_Tiny_Ilk_Acilis.md#amt-ve-seri-konsol), varsa Ctrl+P | [G6 MEBx ve SOL](G6_Mini_Ilk_Acilis.md#amt-ve-sol), firmware menüsünden |
| ☐ USB açılışı | F12 ile USB'nin UEFI girdisi | Esc → F9 ile USB'nin UEFI girdisi |
| ☐ `donanim rapor` | M900 Tiny (10FL), Q170 ve SATA | EliteDesk 800 G6, Q470 ve NVMe |
| ☐ `RİSK Ses` | 8086:a170 adayı. HDA bağını ve kodek yanıtını kaydedin. | 8086:06c8 adayı. `SES cAVS HDA uyum` görülürse bağı denetleyin. `SES cAVS DSP atlandı` görülürse sessiz devam edin. |
| ☐ `RİSK USB` | 8086:a12f adayı. xHCI ile klavyeyi ve belleği sınayın. | 8086:06ed adayı. Klavye ve belleği ayrı portlarda soğuk açılışta ve yeniden başlatmada karşılaştırın. |
| ☐ `RİSK Ağ` | Sunrise Point I219-LM, deneysel. PCI bağını kaydedin. | Comet Lake I219-LM, deneysel. Bağ yoksa çevrimdışı devam edin. |
| ☐ `RİSK Ekran` | GOP kipini ve kullanılan DP veya VGA çıkışını yazın. | GOP kipini, satır adımını ve kullanılan DP çıkışını yazın. |
| ☐ Güncelleme ve geri dönüş | [M900 yuva denetimi](M900_Tiny_Ilk_Acilis.md#m900-guncelleme) | [G6 yuva denetimi](G6_Mini_Ilk_Acilis.md#g6-guncelleme) |

“İlk açılış için risk özeti” seçilen yolları gösterir. Her satırı
`PCI_AYGIT` ve `PCI_BAG` kayıtlarıyla karşılaştırın. Aday kimlikler
farklıysa gözlenen kimliği not edin. Klavye veya USB bellek görünmüyorsa
kuruluma geçmeyin. [USB sahipliği, güç ve ses sınıfı notlarını](G6_Mini_Donanim.md#comet-lake-usb-ve-ses-uyumluluğu)
inceleyin.

İmzasız imaj için Secure Boot'u yalnız politika izin veriyorsa geçici
olarak kapatın. TPM'yi temizlemeyin. Deneme bitince önceki ayarları
geri yükleyin. G6 menü tuşları fiziksel makinede doğrulanacak.
[Donanım farklarını](G6_Mini_Donanim.md) raporla karşılaştırın.
Ekransız denemeden önce [seri konsol seçimini](KEMGU_OS_Kullanici_Kilavuzu.md#seri-konsol)
ve yerel klavyeden geri dönüşü sınayın.

Kurulu bir KEMGU hedefi varsa kendi UEFI girdisinden başlatın.

- [ ] [Sihirbazda](M900_Tiny_Ilk_Acilis.md#kurulu-sistemde-ilk-açılış-sihirbazı) Türkçe dilini, klavyeyi ve UTC farkını onaylayın. Gerekirse ilk yönetici adını girin ve parolanın yıldızlarla gizlendiğini kontrol edin.
- [ ] DHCP veya hazır statik profili seçin. Çevrimdışı deneme için DHCP'yi seçip güncelleme kaynağını boş bırakın. Son ekranda **Enter** ile kaydedin.
- [ ] [Görüntüyü önizleyin](M900_Tiny_Ilk_Acilis.md#çözünürlüğü-seçme-ve-geri-alma). Okunuyorsa 15 saniye içinde **Enter** ile onaylayın. Görüntü kaybolursa önceki kipin geri gelmesini bekleyin.
- [ ] Kapatıp yeniden açın. Oturum açarak klavyeyi, saat farkını ve çözünürlüğü denetleyin. Sorun varsa [tanı kaydını](M900_Tiny_Ilk_Acilis.md#tanıyı-başka-bilgisayarda-okuma) saklayın.

Tanı işaretli USB'nin ESP'sinde `EFI/KEMGU/DONANIM.TXT` bulunur.
Bilgisayarı kapattıktan sonra geliştirme bilgisayarında bağlı ESP
dizinini veya aynı diskin imajını okuyun.

```sh
python3 tools/donanim/rapor_oku.py build/tani.img
```

`Makine` satırı SMBIOS eşleşmesini gösterir. `Beklenip bulunamayan
aygıtlar` listesi takılı denetleyicilere göre hesaplanır.
`Bağlanmamış PCI aygıtları` başlığı altındaki donanım algılanmış
olsa da sürücü etkinleşmemiş olabilir. G6 benzetiminde çalışan
e1000e, fiziksel I219-LM beklentisini karşılamaz.

## Spark'ta USB belleği hazırlama

Depo kökünde `make -j10 kem_os_usb_tani.img` çalıştırın. Çıktı `build/kem_os_usb_tani.img` dosyasıdır. ESP üzerindeki `KEMGU/AYAR.TXT` içinde `tani=1` bulunur. İkinci FAT32 bölümüne açılış günlüğü ve CPU, PCI, USB ile ACPI özeti yazılır.

Aşağıdaki komutlar Spark kullanıcısı Mehmet içindir. Hedef belleğin modelini, seri numarasını, taşıma türünü ve kapasitesini ilk komutla belirleyin. `disk` değişkenine bu belleğin **tam aygıtını** yazın. Yazma işlemi üzerindeki bölümleri ve dosyaları değiştirir.

```bash
lsblk -o NAME,PATH,TYPE,TRAN,MODEL,SERIAL,SIZE,MOUNTPOINTS
read -r -p 'Hedef USB tam aygıt yolu: ' disk
lsblk -o NAME,PATH,TYPE,TRAN,MODEL,SERIAL,SIZE,MOUNTPOINTS "$disk"
lsblk -lnpo NAME,TYPE,MOUNTPOINT "$disk" |
  while read -r bolum tur bag; do
    if [ "$tur" = part ] && [ -n "$bag" ]; then udisksctl unmount -b "$bolum" || exit 1; fi
  done
```

Bağlı bölümlerin ayrıldığını ve `disk` değerinin seçtiğiniz USB belleğe ait olduğunu doğruladıktan sonra yazın. `cmp` için karşılaştırma uzunluğu imajın boyudur. Komutlar başarıyla bitince belleğin gücü kesilir.

```bash
imaj=build/kem_os_usb_tani.img
sudo dd if="$imaj" of="$disk" bs=4M conv=fsync status=progress &&
  sudo cmp -n "$(stat -c %s "$imaj")" "$imaj" "$disk" &&
  udisksctl power-off -b "$disk"
```

## Bilgisayarda açılış

UEFI ayarlarında Secure Boot'u kapatın. USB belleği takın, tek seferlik önyükleme menüsünden belleğin UEFI girişini seçin. Firmware'in GOP adresi, boyu, piksel biçimi ve devir satırını kaydedin. `TANI ACILIS`, USB aygıt satırları ve ardından kabuk beklenir. Kabukta `pwd`, `diskler`, `saat` ve `donanim` çalıştırın. Temiz kapanış için `kapat` yazın.

## ASUS siyah ekranını ayırma

- Firmware'in son satırı görünüyorsa ve çekirdek metni gelmiyorsa son görülen satırı fotoğraflayın. GOP adresi ve biçimini kaydedin.
- İstisna ekranı çıkarsa `VEKTOR`, `HATA`, `RIP`, `CR2` ve `ADIM` alanlarını aynı kareye alın.
- Monitör sinyali kesiliyorsa bunu, ekran aydınlık kalıp tek renk gösteriyorsa rengini ve son değişim zamanını kaydedin.
- Kabuk açılırsa sistem saatini gerçek saatle karşılaştırın. Kapanışta ACPI uyarısı varsa mesajı ve güç durumunu kaydedin.

## Günlüğü Spark'ta okuma

Belleği yeniden takıp `lsblk -f` çıktısından ikinci FAT32 bölümünün yolunu belirleyin. Bu bölümü salt okunur bağlayın ve bildirilen bağlama dizininden güncel dosyayı okuyun.

```bash
read -r -p 'USB veri bölümünün yolu: ' veri
udisksctl mount -b "$veri" -o ro
nokta=$(findmnt -nr -o TARGET -S "$veri")
cat "$nokta/kayit/acilis.txt"
cat "$nokta/kayit/donanim.txt"
ls -l "$nokta/kayit"
udisksctl unmount -b "$veri"
```

Önceki dört günlük `acilis.1.txt` ile `acilis.4.txt` arasında sıralanır. Veri bölümü henüz bağlanmadan açılış durursa son görülen ekran ve firmware devir satırı tanı için kullanılır.

## QEMU doğrulaması

`make calistir_x86_tani_imaji` üretilen tanı imajının kopyasını açar.
CPU, PCI, USB ve ACPI satırlarını FAT32 dosyasından okur, PCI listesini
QMP ile karşılaştırır ve konuk kapandıktan sonra `fsck.fat` çalıştırır.

`make -f tests/drivers/Makefile.drivers calistir_dalga26_pc` q35 ve pc
makine türlerini qemu64, Nehalem ve max CPU modelleriyle sınar.
`make calistir_x86_usb_matris` qemu-xhci ve nec-usb-xhci üzerinde USB
klavye ve depoyu doğrular. `make calistir_x86_dsdt` q35 ACPI yeniden
başlatma ve S5 kapatma olaylarını QMP'den ölçer.

ARM virt üzerinde `-device ramfb` ilk seri kabuk istemini 640×400
çerçeve tamponuna da yazar. `ekran olcek 2` yazıyı iki kat büyütür,
`ekran olcek 1` olağan boyuta döner. Ölçek değişince ekran temizlenir.
QEMU piksel doğrulaması için
`make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_ramfb`
çalıştırın. Fiziksel kart ekranı için ayrı sürücü gerekir.

`make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_usb`
ARM deneme çekirdeğinde kök PCI veri yoluna bağlı `qemu-xhci` ile
HID klavye raporunu ve USB depodan sektör okumasını ölçer. Deney
`virt,highmem-ecam=off` kullanır. Genel ARM kabuğunun klavye ve VFS
bağlantıları C26-009 kaydında izlenir.

`make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_acilis`
C ve self-host çekirdeklerinde ilk seri kabuk istemine kadar geçen
süreyi üçer bağımsız QEMU açılışında ölçer.
