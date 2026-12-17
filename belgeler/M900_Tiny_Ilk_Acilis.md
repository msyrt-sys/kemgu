# Lenovo ThinkCentre M900 Tiny ilk açılış

Bu kılavuz makine tipi **10FL** için hazırlanmıştır. KEMGU USB bellekten açılır. Windows'un bulunduğu M.2 SATA SSD açılış ortamı olarak kullanılmaz.

## USB imajı

```sh
make -f tests/drivers/Makefile.drivers m900-tiny.img
lsblk -o PATH,TYPE,TRAN,SIZE,MODEL,MOUNTPOINTS
```

`build/m900-tiny.img`, EFI Sistem Bölümü (ESP), KEMGU sistem bölümü ve tanı dosyalarını aktarmak için `KEMGU_TANI` adlı üçüncü bir FAT32 bölüm içerir. İmaj oluşturma hedefi yalnız `build/` altında dosya yazar.

Aşağıdaki örnek yalnız fiziksel kurulum içindir. USB belleği takmadan önce ve taktıktan sonra `lsblk` çıktısını karşılaştırın. Yeni aygıtın `TYPE=disk`, `TRAN=usb` ve beklenen model ile kapasitede olduğunu doğrulayın. Bağlı bölümlerini ayırın. `/dev/sdX` yerine doğruladığınız **USB diskinin tamamını** yazın. Komut hedefteki mevcut bölümleri siler.

```sh
dd if=build/m900-tiny.img of=/dev/sdX bs=4M conv=fsync status=progress
```

## BIOS

1. Açılışta **F1** ile BIOS Setup'ı açın. Secure Boot'u kapatın, USB önyüklemeyi açın ve CSM'yi kapatarak UEFI açılışı seçin.
2. Ekranı DisplayPort veya VGA üzerinden, klavye ve fareyi USB üzerinden bağlayın. USB belleği takın.
3. **F12** menüsünden USB belleğin UEFI girdisini seçin. İç SSD'yi önyükleme sırasında seçmeyin.
4. KEMGU açılış ekranından sonra masaüstünü veya `>` kabuk istemini bekleyin. Kabukta `donanim rapor`, SMBIOS bilgileri ve PCI sürücülerinin bağlanma durumlarıyla birlikte `MAKINE Lenovo ThinkCentre M900 Tiny (10FL)` satırını gösterir.

## İlk açılış kontrol listesi

- [ ] `build/m900-tiny.img` imajını oluşturun. [USB imajı](#usb-imajı) bölümündeki aygıt denetimini tamamlayın.
- [ ] [BIOS](#bios) ayarlarını kontrol edin. F12 menüsünde önce dağıtım USB'sinin UEFI girdisini seçin. Kurulumdan sonra kurulu KEMGU hedefini kendi UEFI girdisinden açın.
- [ ] [Sihirbazda](#kurulu-sistemde-ilk-açılış-sihirbazı) Türkçe dili, klavye düzenini ve UTC farkını onaylayın. İlk yönetici gerekiyorsa hesap adını girin ve parolanın yıldızlarla gösterildiğini kontrol edin.
- [ ] DHCP veya ağınız için hazırlanmış statik profili seçin. Çevrimdışı ilk açılış için DHCP'yi seçip güncelleme kaynağını boş bırakabilirsiniz. Son ekranda **Enter** ile kaydedin.
- [ ] [Ekran ayarlarında](#çözünürlüğü-seçme-ve-geri-alma) UEFI kipini önizleyin. Görüntüyü okuyabiliyorsanız 15 saniye içinde **Enter** ile onaylayın. Görüntü kaybolursa süre dolunca önceki kipin geri gelmesini bekleyin.
- [ ] Kapatıp yeniden açın. Hesapla oturum açın ve klavye, saat farkı ve çözünürlüğü doğrulayın. Açılış veya görüntü sorunu varsa [tanı kaydını](#tanıyı-başka-bilgisayarda-okuma) saklayın.

Çevrimdışı kurulum ve ilk oturum akışı, sanal SATA diski ve USB klavye ile C ve self-host QEMU imajlarında doğrulandı. Geliştirme bilgisayarında aynı QEMU sınamasını çalıştırabilirsiniz.

```sh
make -f tests/drivers/Makefile.drivers dalga53-m900
```

## Kurulu sistemde ilk açılış sihirbazı

Dağıtım USB'si deneme masaüstünü açar. Sihirbazı görmek için KEMGU'nun
kurulu olduğu ve veri bölümü bulunan hedefi kendi UEFI girdisinden açın.
Kullanıcı veritabanı boşsa sihirbaz ilk yönetici hesabını hazırlar.

1. Türkçe dili onaylayın ve klavyenize uygun `tr-q`, `tr-f` veya `us` düzenini seçin.
2. Saat için `UTC` veya `+03:00` gibi bir UTC farkı girin.
3. İlk yönetici için hesap adı ve 8–128 baytlık parola girin.
4. Ağ için `dhcp` seçin veya `IPv4/Önek Geçit DNS` yazın. İsteğe bağlı güncelleme kaynağına bir HTTP(S) adresi girin.
5. **F2** ile önceki adıma dönebilirsiniz. **F3** yüksek karşıtlığı, **F4** büyük yazıyı açıp kapatır. **Esc** mevcut ayarları koruyarak çıkar. Son ekranda **Enter** seçimleri ve ilk hesabı kaydeder.

![Kurulu SATA QEMU konuğunda ilk açılış sihirbazı](../docs/drivers/dalga53_ekranlar/10_m900.png)

## Çözünürlüğü seçme ve geri alma

**KEMGU → Ayarlar → Ekran** satırında firmware'in bildirdiği desteklenen
kipleri görün. Sol ve sağ oklarla bir kip seçin. **Enter** önizlemeyi
gösterir. Görüntü uygunsa 15 saniye içinde yeniden **Enter**'a basın.
**Esc** veya sayacın bitmesi önceki görüntüyü geri getirir. Ekran
kararırsa 15 saniye bekleyin. Canlı kip değişimi yapılamıyorsa onaylı
kip bir sonraki UEFI açılışında devreye girer.

![QEMU masaüstünde çözünürlük onay sayacı](../docs/drivers/dalga53_ekranlar/09_gop_onizleme.png)

## İlk ağ güncellemesi ve geri dönüş

1. İki yuvalı kurulumu [ESP hazırlama kılavuzuna](../docs/drivers/dalga51_yuvalar.md#m900-için-ilk-esp-hazırlığı) göre geliştirme bilgisayarında hazırlayın. Yalnız doğruladığınız KEMGU USB belleğinin EFI sistem bölümüne aktarın. Mevcut ESP'nin yedeğini alın ve kullanıcı verilerini taşıyan bölümleri koruyun.
2. F12 ile aynı USB'den açın. İlk açılışta `KEMGU EFI ESP A IMI` satırını ve masaüstünün açıldığını doğrulayın. Geri dönüş denetiminde karşılaştırmak için seri konsoldaki yuva kaydını saklayın.
3. [İmzalı paketi hazırlayıp yerel ağda sunun](../docs/drivers/dalga51_yuvalar.md#paketi-yerel-ağda-sunma). Yönetici oturumunda **Ayarlar → Ağ → Güncelle** alanına paket adresini girin. Kabukta aynı adresi `guncelle <url>` ile kullanabilirsiniz. `GUNCELLE ESP HAZIR` iletisini bekleyip yeniden başlatın.
4. Açılışta deneme yuvası seçilir. Masaüstüne ulaştıktan sonra `GUNCELLE ESP SAGLIKLI` iletisi yeni yuvanın onaylandığını gösterir. İki deneme de yarım kalırsa, bir sonraki açılışta UEFI önceki iyi yuvaya döner. Seri konsolda seçilen yuvayı ilk kaydınızla karşılaştırın.
5. Elle dönmek gerekirse KEMGU USB'sinin ESP'sindeki `EFI/KEMGU/AYAR.TXT` dosyasında bilinen iyi yuvayı `cekirdek_yuvasi=A` veya `cekirdek_yuvasi=B` ile seçin. Sonraki ağ güncellemesinden önce değeri `cekirdek_yuvasi=otomatik` yapın ve sistemi bu ayarla açın.

Yuva seçimi, iki başarısız açılıştan sonraki geri dönüş ve sağlıklı deneme onayı QEMU'daki disk imajlarıyla doğrulandı.

## Tanıyı başka bilgisayarda okuma

Bilgisayarı kapatın ve USB belleği öteki bilgisayara takın. `lsblk -o PATH,TYPE,PARTTYPE,LABEL,MOUNTPOINTS` ile ESP'yi ve `KEMGU_TANI` bölümünü bulun. ESP altındaki `EFI/KEMGU` dizini kalıcı açılış ve panik dosyalarının hedefidir. Kabuk `donanim rapor` ile donanım raporunu gösterir. `donanim kaydet` ile raporu USB'deki yazılabilir veri bölümüne alabilirsiniz.

Görüntü yoksa DisplayPort girişini ve kabloyu denetleyin. F12 menüsünde USB girişi yoksa USB önyükleme ve UEFI ayarlarını kontrol edin. Açılışta disk görünmüyorsa, `donanim rapor` SATA denetleyicisinin AHCI veya RAID sınıfında olduğunu gösterir. Windows kurulumunu etkileyebileceği için iç SSD'nin denetleyici kipini değiştirmeden önce mevcut ayarı kaydedin.

## Kablolu ağ önyüklemesi

BIOS'ta **Network Boot**, varsa **UEFI IPv4 PXE** veya **UEFI HTTP Boot** girdisini etkinleştirin. I219-LM bağlantısını açılış sunucusunun bulunduğu yerel ağa takın. F12 ile bir kez ağdan açın. Sürekli ağdan açılış için BIOS açılış sırasına ilgili UEFI ağ girdisini koyun.

```sh
make -f tests/drivers/Makefile.drivers ag_acilis_imaj
python3 tools/donanim/ag_acilis_sunucu.py build/ag_acilis
```

Komut varsayılan olarak yerel test için `127.0.0.1` üzerinde HTTP 8080 ve TFTP 6969 dinler. Fiziksel M900 için `--bagla` ile geliştirme makinesinin M900'e bakan IPv4 adresini seçin. Firmware HTTP Boot destekliyorsa önyükleme URI'si `http://SUNUCU:8080/BOOTX64.EFI` olur. PXE için mevcut DHCP sunucusuna M900'ün MAC adresine özel TFTP sunucusu ve `BOOTX64.EFI` önyükleme adı eklenir. PXE firmware genellikle UDP 69'a bağlanır. Bu durumda mevcut yetkili DHCP/TFTP hizmeti imaj dizinini sunar. Test ağı dışındaki DHCP ayarlarını değiştirmeyin.

Doğrudan kabloyla bağlı, başka DHCP sunucusu olmayan test ağı için `tools/donanim/m900-pxe.dnsmasq.conf.ornek` dosyası kullanılabilir. Yönetim makinesinin ilgili arayüzüne `172.30.46.1/24` adresini verin ve şablondaki arayüzü ve imaj yolunu düzenleyin. Ağ yöneticisi şablonu sistemin `dnsmasq` hizmetine ekler. QEMU denetimi ise mevcut OVMF PXE/HTTP kâhiniyle, yerel TFTP ve HTTP sunucularına karşı koşar.

## AMT ve seri konsol

MEBx'e açılışta **Ctrl+P** veya BIOS'taki Intel Manageability menüsünden girin. AMT'yi ve Serial-over-LAN'ı etkinleştirin. Yönetim kimlik bilgilerini cihaz üzerinde tanımlayın. Yönetim IP adresini MEBx ekranından veya size ait DHCP sunucusundan alın.

```sh
amtterm -u admin M900_YONETIM_ADRESI
```

Parola istendiğinde MEBx'te tanımladığınız parolayı girin. KEMGU PCI 16550'yi bağladığında çekirdek iletileri ve kabuk bu konsoldan erişilebilir. Fiziksel AMT oturumu için ağda aynı yönetim adresindeki SOL ve WS-Man hizmetlerinin etkin olması gerekir.

Güç yönetimi betiği WS-Man isteği için parolayı terminalden ister. AMT TLS uç noktası için kurumunuzun sertifikasını doğrulayabilen yönetim makinesini kullanın.

```sh
python3 tools/amt/m900.py ac https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py kapat https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py yeniden-baslat https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py sol M900_YONETIM_ADRESI
```

## Açılış kipi ve tanı dosyaları

M900 imajı üç saniye boyunca bir UEFI menüsü gösterir. Normal açılış için bekleyin veya 1'e basın. 2 güvenli kipi seçer. GOP, PS/2, USB klavye ve fare ile SATA AHCI üzerinden açılabilirsiniz. Ağ, ses, PCI seri ve ek çekirdekler kapalı olur. 3 ayrıntılı tanıyı etkinleştirir. 4, firmware tarafından ayrılan 256 KiB üzerinde iki desenli bellek denemesi çalıştırır ve sonucu açılış günlüğüne ekler. 1–4 yalnız o açılış için geçerlidir. **5** ile [kalıcı seri konsolu](KEMGU_OS_Kullanici_Kilavuzu.md#seri-konsol) seçin.

Açılış günlüğü, aynı sürücü aşamasında art arda iki yarım açılış
gösterirse üçüncü açılış o sürücüyü devre dışı bırakır ve masaüstünde
**Otomatik güvenli kip** bildirimi görünür. Diğer sürücüler başlatılır.
Temiz kapanış bu sayacı sıfırlar. Bu işlem tanı ESP'sindeki
`EFI/KEMGU/GUNLUK.TXT` kayıtlarını kullanır. Süre sınırından dolayı
durdurulan aygıtlar günlükte `SURUCU ZAMAN ASIMI` ile görünür.

[Açılış menüsü](../docs/drivers/dalga46_ekranlar/10_acilis_menu.png) · [Kurulu QEMU masaüstü](../docs/drivers/dalga46_ekranlar/12_m900_masaustu.png)

Kapattıktan sonra USB belleği başka bir bilgisayara takın. `lsblk -f` ile KEMGU'nun EFI sistem bölümünü bulun ve salt okunur açın. `EFI/KEMGU/GUNLUK.TXT` son dört açılışı tutar. Her kaydın başında açılış numarası, Unix zaman damgası ve günlük bayt sayısı vardır. `EFI/KEMGU/DONANIM.TXT` PCI kimliklerini, bağlanan ve bağlanmayan sürücüleri, ACPI tablolarını ve bellek haritası özetini içerir. Aynı donanım raporu `/ev/donanim.txt` içinden de okunabilir.

`ERKEN_ASAMA` satırları ESP bağlanana kadar RAM'de tutulur ve
bağlandığında günlüğün başına yazılır. Açılış bağlamadan önce takılırsa
son aşamayı GOP ekranından veya seri konsoldan kaydedin. Yeniden
başlatıldığında önceki RAM halkasının içeriği kaybolabilir.

Panik ekranında hata iletisi, kayıtlar, okunabildiği ölçüde yığın izi ve son 20 günlük satırı görünür. Önceden ayrılmış tanı alanı bulunan, AHCI veya doğrudan xHCI bağlantılı USB ile açılan diskte `EFI/KEMGU/PANIK.TXT` dosyası bu bilgileri taşır. Disk panik anında ulaşılamazsa ekranı veya seri konsolu kullanın.

[Panik ekranı](../docs/drivers/dalga46_ekranlar/06_panik.png) · [Sonraki açılış bildirimi](../docs/drivers/dalga46_ekranlar/06_onceki_acilis.png)

### Ağ üzerinden günlük

Açılış diskinde `EFI/KEMGU/AYAR.TXT` dosyasına geliştirme bilgisayarının IPv4 adresini ve portunu yazın. Aşağıdaki adres yalnız yazım biçimini gösterir. Kendi geliştirme bilgisayarınızın adresini girin.

```ini
acilis_menu=1
ag_log=192.0.2.10:5514
```

Geliştirme bilgisayarında `nc -u -l 5514` ile dinleyin. Ağ günlüğü varsayılan olarak kapalıdır. Hedef ayarlanırsa ağ adresi edinildikten sonra açılış kaydı ve sonraki çekirdek iletileri UDP ile akar. Kablo veya ağ kartı bulunamadığında açılış devam eder.

Bir sürücüyü ayrı kapatmak için `surucu_kapali=hda` gibi bir satır ekleyin. Birden fazla sürücü için ayrı satırlar kullanın. Tanınan değerler `xhci`, `nvme`, `ahci`, `hda`, `ac97`, `sol`, `smp`, `ecm`, `e1000`, `e1000e`, `igb`, `virtio-net`, `rtl8139` ve `i219`. Açılış aygıtınızın sürücüsünü kapatmadan önce geri dönebileceğiniz bir ortam hazırlayın.

UDP akışının en düşük ileti düzeyini seçmek için `ag_log_duzey=bilgi`,
`ag_log_duzey=uyari` veya `ag_log_duzey=hata` ekleyin. Kabukta
`gunluk uyari` örneğin uyarı ve hataları gösterir.

### İlk açılışta ağ çalışmazsa

`donanim rapor` ile `8086:15b7` kimliğini, `ag durum` ile bağlantı
ve adres durumunu kontrol edin. KEMGU bu I219-LM bağlamasını deneysel
olarak gösterir. `gunluk` içinde `I219` kayıtları varsa FWSM, ULP,
SWFLAG ve PHY doğrulamasının hangi aşamada durduğunu okuyun.

I219-LM geçişinde hata görülürse EFI sistem bölümündeki
`EFI/KEMGU/AYAR.TXT` dosyasına `surucu_kapali=i219` yazıp sistemi
yeniden açın. Yerel konsolu kullanarak tanı kaydını alın veya
desteklenen bir USB CDC-ECM bağlantısıyla yerel ağa geçin. QEMU'daki
82574L modeli ortak kuyruk yolunu sınar. I219-LM'nin PHY zamanlaması
ve NVM davranışı donanım doğrulaması gerektirir.

### Saat dilimi

İlk açılış için `EFI/KEMGU/AYAR.TXT` dosyasına `saat_dilimi=+03:00`
biçiminde UTC farkını yazın. `tarih` komutu ve masaüstü saati bu ayarı
kullanır. Kurulu sistemin `/ayarlar/sistem.cfg` dosyasında saat dilimi
varsa o değer önceliklidir. Ağ üzerinden saat eşitleme varsayılan olarak
kapalıdır.

### Güç düğmesi

**Ayarlar → Güç düğmesi** satırında **Sor**, **Kapat** veya **Uyku /
ekran kapat** seçilir. **Sor** seçiliyken **E** ile onay verebilir, **H**
ile masaüstüne dönebilirsiniz. Kaydedilmemiş bir belge varsa panel bunu
gösterir. **H** ile dönüp belgeyi kaydedebilirsiniz. **Kapat** temiz
kapanışı başlatır. ACPI S3 bulunmadığında **Uyku / ekran kapat** ekranı
karartır. Tuş veya fare hareketi ekranı geri getirir. Bir sonraki açılışın
ESP günlüğü önceki kapanışı temiz veya kirli olarak kaydeder.

### Açılış takılırsa

1. Ekrandaki son aşamayı veya seri konsolun son satırını kaydedin. Tanı
   diski başarıyla bağlandıysa aynı aşamayı ESP günlüğünde bulabilirsiniz.
2. USB'yi yeniden başlatın ve açılış menüsünde **2** ile güvenli kipi
   deneyin. Normal açılışta sorunlu görünen sürücüyü izole etmek için
   `EFI/KEMGU/AYAR.TXT` dosyasına `surucu_kapali=hda` gibi tek bir
   satır ekleyin. Sonraki açılışın raporunu ilk raporla karşılaştırın.
3. ESP'yi başka bilgisayarda salt okunur bağlayıp aşağıdaki komutu
   çalıştırın. Ham bir FAT32 veya GPT disk imajı da yol olarak verilebilir.
   Disk imajında sistem bölümü seçimi için `sfdisk` gerekir.

   ```sh
   python3 tools/donanim/rapor_oku.py /media/kemgu-esp
   python3 tools/donanim/rapor_oku.py build/m900-tiny.img
   ```

4. Ağ sürücüsü açılıyorsa [UDP günlük ayarını](#ağ-üzerinden-günlük)
   kullanıp başka bir bilgisayarda `nc -u -l 5514` ile dinleyin.
   USB açılamıyorsa [kablolu ağ önyüklemesi](#kablolu-ağ-önyüklemesi)
   üzerinden aynı çekirdeği deneyin.

### Klavye düzeni

Masaüstünde **Ayarlar → Klavye** üzerinden Türkçe Q, Türkçe F ve ABD
düzenlerini seçebilirsiniz. Ctrl+Alt+Boşluk bunlar arasında geçiş yapar.
Kurulu sistem düzeni kaydeder. Görev çubuğu etkin düzeni gösterir.

### Web ve metin dosyaları

KEMGU menüsünde **Metin tarayıcı** ile HTTP ve HTTPS belgelerini açın.
Ctrl+L adresi seçer. Alt+Sol ve Alt+Sağ geçmişte gezinir. Ctrl+F
sayfada arar. Ctrl+S dosya adı sorup HTML'yi `/ev` altında saklar.
Ctrl+D yer imi ekler. Ctrl+B yer imlerini, Ctrl+H ziyaret geçmişini açar.

**Düzenle** penceresinde Ctrl+S belgeyi kaydeder. Ctrl+F arar,
Ctrl+I harfe duyarlılığı değiştirir ve Ctrl+H bir veya tüm eşleşmeleri
değiştirir. Ctrl+G satıra gider, Ctrl+L satır numaralarını açar.
Ctrl+Z geri alır, Ctrl+Y yineler. Alt+F4, kaydedilmemiş değişiklikler
için onay ister. Super+F1 yerleşik masaüstü yardımını açar.

[Kullanıcı kılavuzu](KEMGU_OS_Kullanici_Kilavuzu.md) · [Klavye kısayolları](KEMGU_OS_Klavye_Duzeni.md)

### Ekran çıkışları

KEMGU masaüstü firmware'in açılışta seçtiği tek GOP yüzeyini kullanır.
İkinci DisplayPort çıkışı için bağımsız ekran desteği açık iş olarak duruyor.
