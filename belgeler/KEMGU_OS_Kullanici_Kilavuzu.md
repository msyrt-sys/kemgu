# KEMGU-OS kullanıcı kılavuzu

KEMGU-OS kabuğu x86_64 UEFI konuğunda ekran ve klavyeyle veya
COM1 seri konsoluyla, ARM64 konuğunda PL011 seri konsoluyla kullanılır. Bu
kılavuzdaki x86 örnekleri önyükleme USB'si olan test
konuğunu esas alır. ARM örnekleri ayrı bölümde gösterilir.

## Kılavuzda arama

x86 kabuğunda `kilavuz konular` kılavuzun konu adlarını
listeler. `kilavuz ara` başlıklarda ve konu metninde arar.
Sonuçtaki kısa adı `kilavuz konu` ile açın. Tek sözcükle ararken
`--kok` Türkçe büyük ve küçük harfleri eşler ve yaygın çoğul
ve hâl eklerini en fazla iki adımda kırpar.

<!-- dalga32-kapi: tests/qemu/dalga32_kilavuz_kahin.py -->
```text
kilavuz konular
kilavuz ara pencere
kilavuz ara --kok pencerelerden
kilavuz konu yerel-ag-ve-http
```

## Seri konsol

x86_64 UEFI açılışı COM1'de `KEMGU EFI` satırıyla başlar. Konsolu
115200 baud, sekiz veri biti, eşlik kapalı, bir dur biti ve akış denetimi
kapalı olarak açın. EFI Sistem Bölümü'ndeki `KEMGU/AYAR.TXT` dosyasında
`seri_port` ondalık port adresini, `seri_hiz` baud hızını seçer. Örneğin
COM2 adresi 760'tır. `KABUK_HAZIR` satırından sonra kabuk komut alır.
Yazdığınız satırı ok tuşlarıyla düzenleyebilir, istemde Ctrl+C ile
iptal edebilirsiniz. Ctrl+U geçmişi koruyarak satırı temizler.
Geri silme için BS veya DEL, komut ve yol tamamlama için Tab,
geçmiş ve taslak arasında geçiş için yukarı ve aşağı okları kullanın.
Seri konsol UTF-8 Türkçe metni alır ve yazar.
SOL terminalinde `seri crlf` ile satır sonlarını CRLF yapın.
`seri lf` otomasyonun kullandığı başlangıç biçimine döner.
Bu seçim günlük ve ekran kopyasını değiştirmez.

x86 UEFI menüsünde **5** tuşu çekirdek konsolunu sırayla otomatik
(COM ve PCI), yalnız COM1, yalnız PCI seri veya kapalı yapar. Enter
ile devam edin. Tercih açılış ESP'sinde `EFI/KEMGU/SERI.CFG` dosyasına
yazılır. Kaydetme başarısızsa seçim yalnız bu açılışta geçerlidir.
Menü için `EFI/KEMGU/AYAR.TXT` içinde `acilis_menu=1` kullanın. Güvenli
kipte PCI seri çalışmaz. Yerel klavyeyle otomatiğe dönebilirsiniz.

Otomatik veya PCI seri seçiliyken firmware PCI seri aygıtını sunuyorsa
SOL oturumunda da üç saniye içinde **1** veya **Enter** ile normal,
**2** ile güvenli, **3** ile ayrıntılı açılışı seçin. **4** belleği
sınar. **5** konsol tercihini değiştirir ve süreyi yeniden başlatır.
COM1 veya kapalı kaydederseniz sonraki açılışta SOL menüsüne erişmek
için önce yerel klavyeden otomatik seçin. `surucu_kapali=sol` yazılıysa
menü PCI seri girişini kullanmaz.
Firmware ve menü iletileri çekirdek seçiminin dışındadır.

<!-- dalga36-kapi: tests/drivers/uart/dalga36_pty_qemu.py -->
```text
echo Ağaç İş
cat /merhaba.txt
```

`yeniden` komutundan sonra yeni `KEMGU EFI` ve `KABUK_HAZIR` satırlarını
bekleyin. Kablo, firmware ve zaman damgalı JSONL kayıt adımları ayrı
kılavuzda yer alır. [Gerçek donanımda seri konsol ve ağdan açılış](Gercek_Donanim_Seri_Dongu.md)

<!-- dalga36-kapi: tests/drivers/uart/dalga36_guc_qemu.py -->
```text
yeniden
```

`seri dosya` VFS'deki bir dosyayı yerleşik seri konsoldan, en fazla
64 KiB olarak gönderir. Konak koşucusunun `--al` ve `--cikti` seçenekleri
boyu, parça sırasını ve CRC32'yi denetledikten sonra dosyayı kaydeder.
Aşağıdaki örnek daha önce kaydedilmiş bir donanım raporunu gönderir.
Konak komutu ve aktarım biçimi [seri konsol kılavuzunda](../docs/drivers/dalga36_seri.md#seri-dosya-aktarımı).

<!-- dalga36-kapi: tests/drivers/uart/dalga36_seri_dosya_qemu.py -->
```text
seri dosya /diskler/sata0p2/donanim.txt
```

## Ağdan açılış

UEFI PXE ve HTTP Boot aynı `BOOTX64.EFI` dosyasını yükler. PXE'de
firmware DHCP'den sunucu ve dosya adını alır, dosyayı TFTP ile indirir.
HTTP Boot'ta önyükleme adresi doğrudan EFI dosyasını gösterir. EFI
dosyası çekirdek ELF'ini içerir. Açılıştan sonra seri istemde aşağıdaki
komut kabuğun çalıştığını gösterir.

<!-- dalga36-kapi: tests/drivers/uart/dalga36_ag_acilis_qemu.py -->
```text
echo agdan-acilis
```

`ag durum` çekirdeğin açılıştan sonraki DHCP kirasını gösterir. Ayrı
kılavuz, imaj oluşturma ve test ağında sunucuyu çalıştırma adımlarını
gösterir. [Gerçek donanımda seri konsol ve ağdan açılış](Gercek_Donanim_Seri_Dongu.md)

<!-- dalga36-kapi: tests/drivers/uart/dalga36_masaustu_donanim.py -->
```text
ag durum
```

### Güç düğmesi

Kurulu masaüstünde **Ayarlar → Güç düğmesi** satırına tıklayın veya
ok tuşlarıyla seçip Enter'a basın. **Sor** varsayılan ayardır ve kapanış
onayını açar. Enter ile onaylayın veya Esc ile kapatın. **Kapat** doğrudan
temiz kapanışı başlatır. **Uyku / ekran kapat**, ACPI S3 varsa sistemi
uyutur. S3 yoksa ekran kararır ve tuş ya da fare hareketiyle geri gelir.
KEMGU kapanırken pencere yerleşimini ve oturumu kaydedip diskleri
eşitler. Sonraki açılışta masaüstü son yerleşimi geri yükler.

Görev çubuğundaki güç simgesinden **Yeniden başlat** seçildiğinde KEMGU
oturumu kaydeder ve FADT yeniden başlatma yazmacını kullanır. Bu yazmaç
kullanılamazsa uygun donanımda 0xCF9 veya 8042 yolu denenir.

QEMU q35 ve OVMF birlikte ACPI S3 sunuyorsa güç menüsünde **Uyut** görünür.
KEMGU pencere yerleşimini diske kaydeder. QEMU uyanışında EFI üzerinden
ekran, ağ ve USB başlatılır ve kayıtlı pencereler açılır. Bellekteki süreç
durumu ve kaydedilmemiş belge değişiklikleri bu sürümde geri yüklenmez.

**Ayarlar → Ekran** bölümünde **F5** parlaklığı, **F6** boşta ekran
süresini değiştirir. Boşta kalan x86 işlemcileri kesmeye kadar bekler.
`donanim rapor` çıktısındaki `ACPI _CST`, `ACPI _PSS` ve `AP MWAIT`
satırları donanım keşfini ve yardımcı işlemcilerin bekleme kipini gösterir.
QEMU'daki ARM64 RAMFB masaüstü, boşta zamanlayıcı kesmesine kadar WFI
ile bekler.

## Donanım

### Mini PC'de ilk açılış

1. Anakart kılavuzundan COM1 pin dizilimini bulun. RS-232 adaptör ve
   null modem kablosu kullanın. Firmware'de COM1'i `0x3F8`, IRQ4
   olarak etkinleştirin. Seri terminali 115200 baud, 8 veri biti,
   eşlik yok, 1 dur biti ve akış denetimi kapalı olarak ayarlayın.
   [Kablo ve seri koşucu ayrıntıları](Gercek_Donanim_Seri_Dongu.md#kablo-ve-firmware)
2. KEMGU UEFI imajını seçin. Monitör, klavye ve seri terminal açıkken
   başlatın. Seri günlükte `KEMGU-OS UEFI` ve `KABUK_HAZIR`
   satırlarını kaydedin.
3. Aşağıdaki donanım raporunu alın. PCI aygıt listesinden satıcı ve
   aygıt kimliğini, `PCI_BAG` satırından sürücü sonucunu okuyun.
   Bellek haritasını, HPET veya PIT satırını ve açılış GOP kipini
   imaj sürümüyle birlikte saklayın.
4. Ethernet bağlıysa `ag durum` ile DHCP kirasını kontrol edin. Raporu,
   seri günlüğü ve açılış imajının SHA-256 değerini birlikte saklayın.

<!-- dalga44-kapi: tests/drivers/ag/dalga44_intel_qemu.py -->
```text
ag durum
```

Dalga 44 kapıları QEMU eşdeğerleriyle çalıştırıldı. x86 S3 uyanışı QEMU
TCG ve OVMF yolunda kaydedilmiş pencere yerleşimini geri getirir. RAM'deki
süreçler ve kaydedilmemiş belgeler geri yüklenmez. ARM64 virt, VirtIO ağ
ve ses aygıtlarını kullanır. PSCI destekli seri kabuk sistemi kapatabilir.
Bu DTB açılışında ACPI-GED güç düğmesi desteği bulunmaz.

### HDA ile ses kaydı

HDA giriş yolu bulunduğunda `ses kaydet` yazılabilir bir WAV dosyasına
100–2.000 ms süreyle 48 kHz, 16 bit stereo PCM kaydeder. Aşağıdaki örnek
USB veri bölümüne 200 ms kaydeder. Kayıt tamamlandığında dosya eşitlenir.

<!-- dalga44-kapi: tests/drivers/ses/dalga44_kayit_qemu.py -->
```text
ses kaydet /diskler/usb0p2/kayit.wav 200
```

### Pil ve şarj

x86 firmware'i statik ACPI pil verisi sağlıyorsa görev çubuğunda pil
doluluk çubuğu görünür. Yeşil dolgu şarjı, sarı dolgu pil kullanımını,
kırmızı dolgu kritik durumu gösterir. Pil yüzdesi donanım raporunda
okunabilir. QEMU'nun standart q35 açılışında gösterge gizlidir. Bu
sürümün pil okuması, üst düzey SSDT aygıtındaki statik `_BIF` ve
`_BST` paketlerini kapsar. Dinamik AML ve gömülü denetleyici yöntemleri
gerektiren piller için durum bilgisi bulunmaz.

### Donanım raporu

**İlk açılış için risk özeti** ses, USB, ağ ve ekran yollarını
gösterir. G6 Mini'de “cAVS DSP atlandı” yazıyorsa KEMGU o denetleyicide
ses başlatmaz. “HDA uyum” satırı denetleyicinin kipini bildirir.
“RİSK Ses HDA” satırı bağlı sürücüyü doğrular. xHCI görünse de USB
klavye ve belleği ayrı ayrı deneyin. I219-LM yolu deneyseldir.
“UEFI GOP” firmware ekranını belirtir. [G6 ve M900 karşılaştırmasına](G6_Mini_Donanim.md)
bakın.

x86 kabuğunda `donanim rapor` PCI aygıtlarını, BAR ve MSI bilgilerini,
USB aygıtlarını, ACPI tablolarını, işlemci özelliklerini, GOP ekran
kiplerini, bellek bölgelerini ve varsa SMBIOS bilgilerini gösterir.
Her `PCI_BAR` satırı aygıt numarası, BAR sırası, onaltılık adres, bayt
sayısı ve türü gösterir. “yüksek” en az 4 GiB adresi, “eşlendi UC”
önbelleksiz belleği belirtir. “G/Ç” portu ve “atanmadı” adresi olmayan
pencereyi gösterir. Sürücünün bağlandığını `PCI_BAG` satırından denetleyin.
Yazılabilir kullanıcı alanı varsa raporu `/ev/donanim.txt` yoluna kaydeder.
Masaüstünde güç menüsünden **Sistem Bilgisi** ile raporu bir pencerede
açabilirsiniz. Pencere, çekirdek girişinden kabuğun hazır işaretine
kadar geçen son açılış süresini milisaniye olarak gösterir. Seri
konsoldan donanım bilgileri okunabilir.

<!-- dalga44-kapi: tests/drivers/uart/dalga44_donanim_qemu.py -->
```text
donanim rapor
cat /ev/donanim.txt
```

`donanim rapor --json` komutu NVMe, AHCI, HDA ve I219 bilgilerini
tek JSON belgesi olarak ekrana ve seri hatta verir. Dosya oluşturmaz.
Her dizide BDF, kimlik, BAR numarası, bayt adresi, yüksek adres ve
UC eşleme durumu ile sürücü sonucu yer alır. Olmayan aygıtların
dizisi boştur. İki JSON kaydını geliştirme makinesinde
`python3 tools/g6/rapor_karsilastir.py once.json sonra.json`
komutuyla karşılaştırın.

Yazılabilir USB veri bölümü bağlıysa `donanim rapor usb` aynı raporu
bölümün kökündeki `donanim.txt` dosyasına da yazar.

<!-- dalga36-kapi: tests/drivers/uart/dalga36_donanim_qemu.py -->
```text
donanim rapor usb
```

## Diske kurulum

KEMGU USB'den açıldığında `diskler` ile aygıtları denetleyin. Boş iç
diske kurmak için NVMe aygıtının adını verin. AHCI aygıtları `sata0`
biçiminde adlandırılır. Kurulum FAT32 EFI Sistem Bölümünü, çekirdeği
taşıyan sistem bölümünü ve `/ev` için ayrı FAT32 veri bölümünü oluşturur.
Kurulum tamamlanınca USB'yi çıkarıp iç diskten açın.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_kur_qemu.py -->
```text
kur nvme0 --evet
```

İmzalı ortamdan kurduktan sonra iç diskten açıp `kur dogrula` çalıştırın.
Komut EFI yükleyicisinin iki kopyasını, EFI ayarını ve ilk çekirdeği
kurulum ortamından gelen yayıncı anahtarıyla denetler. Bu kontrolün
güvenilirliği ortamın ve açık anahtarın korunmasına bağlıdır.

İkinci M.2 diski için önce `kur --liste` çalıştırın. Çıktıdaki adın
yanında 512 baytlık sektör sayısı vardır. Boş diskler de görünür.
`nvme1` o açılışta tanınan ikinci NVMe aygıtıdır. Fiziksel yuva
numarası ve algılama sırası farklı olabilir. Hedefin kimliğini
doğrulayamıyorsanız kurulum yapmayın. İkinci aygıtın boş ve doğru
hedef olduğunu doğruladıysanız `kur nvme1 --evet` kullanın.

AHCI diskine kurulumda aygıt adını `sata0` olarak seçin.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_kur_qemu.py -->
```text
kur sata0 --evet
```

Kurucu açılış diskini ve bağlı bölümü olan hedefi reddeder. Boş diskte bile açık onay gerekir.
`--onayla` verildiğinde mevcut bölümler ve tanınmayan veriler korunur.
Kurulum için tamamı boş bir disk gerekir. Güç kesintisinden sonra aynı
kurulum ortamıyla açın ve aynı hedefe kurulum komutunu yeniden verin.
Kurucu hedefteki yarım kurulum kaydını doğrulayıp aktarımı tamamlar.

TFTP veya HTTP ile açılan kurulum ortamında da aynı `kur nvme0 --evet` komutu
kullanılır. Ağ EFI dosyası, `tools/donanim/ag_acilis_imaj.py` aracının
`--kurulum-imaji` seçeneğiyle hazırlanır. Kaynak ham disk imajı tek bir
GPT ESP içermelidir. Bu ESP, EFI dosyasını ve `/KEMGU/CEKIRDEK.ELF`
dosyasını taşır. Konukta `KUR AG KAYNAGI HAZIR` mesajından sonra iç diski
seçin. Kurulumdan sonra ağ açılışını çıkarıp iç diski öne alın.

`--sifreli` seçeneği `/ev` ve `/ayarlar` için şifreli bir veri bölümü
oluşturur. Kurucu klavyeden parolayı iki kez ister. Açılıştan sonra
`sifreli ac` ile dördüncü bölümü açın. AHCI kurulumunda aygıt adı
`sata0p4` olur. Parola girilene kadar veri bölümü kilitli kalır.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_sifreli_kur_qemu.py -->
```text
kur --sifreli nvme0 --evet
sifreli ac nvme0p4
```

Veri sektörleri ChaCha20-Poly1305 ile korunur. Anahtar paroladan
PBKDF2-HMAC-SHA256 ile türetilir. Kurulum ve yazma için RDSEED veya
RDRAND gerekir. İki yazma yuvası ve doğrulama verisi nedeniyle bölüm
yaklaşık dört fiziksel sektör başına bir kullanılabilir sektör ayırır.

## İlk açılış sihirbazı

Kurulu x86 masaüstünde kullanıcı veritabanı yoksa ilk açılış sihirbazı
görünür. `AYAR.TXT` boşsa yönetici oturumunda ayar adımları açılır.
Türkçe arayüzü, klavye düzenini, UTC farkını ve ağ profilini seçin.
İlk yönetici için bir kullanıcı adı ve 8–128 baytlık parola girin.
Güncelleme kaynağını boş bırakabilir veya bir HTTP(S) adresi yazabilirsiniz.

**Enter** bir sonraki adıma geçer. **F2** önceki adıma döner.
**Esc** son onaydan önce sihirbazı kapatır ve mevcut ayarları korur.
Son ekranda **Enter** ayarları ve ilk kullanıcıyı kaydeder.
**F3** yüksek karşıtlığı, **F4** iki kat büyük yazıyı açıp kapatır.
Bu iki seçenek sihirbaz boyunca birbirinden bağımsız çalışır.

ARM64 QEMU'da sihirbaz kurulu olarak işaretlenmiş EFI diski, RAMFB
ekranı ve VirtIO klavyeyle açılır. İlk hesap kaydedilince seri
konsolda `giris <ad>` komutuyla oturum açın.

## Ayarlar

**Ayarlar → Ekran** satırında firmware'in sunduğu çözünürlükler
listelenir. Sol ve sağ oklarla bir kip seçin ve **Enter** ile önizleyin.
15 saniye içinde **Enter** seçimi kaydeder. **Esc** veya sayacın bitmesi
eski çözünürlüğü geri getirir. Canlı geçiş yapılamayan ekranlarda
onaylanan seçim bir sonraki açılışta uygulanır.
Küçük çözünürlükte kenarda kalan masaüstü simgeleri en yakın boş
hücreye sığdırılır. Önizlemeyi iptal ettiğinizde veya daha geniş
bir kipe döndüğünüzde simgeler kayıtlı yerlerine döner.

Kurulu x86 sistemin veri bölümünde `/ayarlar/sistem.cfg` bulunur.
Satırlar ASCII `anahtar=değer` biçimindedir. Boş satırlar ve `#` ile
başlayan açıklamalar geçilir. Bilinmeyen, yinelenen veya bozuk bir ayar
dosyanın tamamını geçersiz kılar. Açılış uyarıyla varsayılanları kullanır.

| Anahtar | Değer |
| --- | --- |
| `klavye` | `tr-q` (varsayılan), `tr-f` veya `us` |
| `tekrar_gecikme` | 200–2000 ms, 10 ms adımla (varsayılan 500 ms) |
| `tekrar_hizi` | 5, 10, 20, 25 veya 50 Hz (varsayılan 20 Hz) |
| `arayuz_olcegi` | 100 (varsayılan), 150 veya 200 |
| `saat_dilimi` | `UTC` (varsayılan) veya `+03:00` biçiminde sabit UTC farkı |
| `tema` | x86 masaüstünde `otomatik` saati izler. Varsayılan `elle` seçili temayı kullanır. |
| `guc_dugmesi` | `sor` (varsayılan), `kapat` veya `uyku` |
| `ekran` | `firmware` (varsayılan), `640x480`, `800x600`, `1024x768`, `1280x800`, `1920x1080` |
| `ag` | `dhcp` (varsayılan) veya `sabit` |
| `adres` | Sabit ağda ön ekli IPv4 adresi, ör. `10.0.2.42/24` |
| `gecit` | Sabit ağda IPv4 ağ geçidi, yoksa `0.0.0.0` |
| `dns` | IPv4 DNS sunucusu, `0.0.0.0` DHCP'nin verdiği sunucuyu kullanır |
| `oturum` | `kapali` (varsayılan) veya `acik` |

Kurulu sistemin `/ev` ev dizininde kullanılan `.ssh` ve `.guven`
klasörleri veri bölümünün `/ayarlar` dizininde saklanır. SSH
`known_hosts` kayıtları ve ek TLS kökleri yeniden açılışta korunur.

`ayarlar` kayıtlı değerleri listeler. `ayarlar pencere` aynı listeyi
masaüstünde açar. Pencere açıkken kabuk satırından ayarları düzenleyin.
`Esc` pencereyi kapatır. `ayarlar yaz` verilen değerleri birlikte doğrular,
saklar ve uygular.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_kur_qemu.py -->
```text
ayarlar
ayarlar pencere
ayarlar yaz ekran=800x600 saat_dilimi=+02:00
```

`oturum=acik` seçildiğinde kapanışta etkin sanal terminal, her açılmış
terminalin çalışma dizini ve Ayarlar penceresi kaydedilir. Bir sonraki
açılışta aynı terminal ve pencere geri gelir. `Alt+F1`–`Alt+F4` diğer
terminallere geçer. Masaüstü uygulaması Esc ile kapatıldığında açık
pencereleri, yerleşimi ve terminal dizinlerini kaydeder.
Masaüstünü yeniden başlattığınızda son yerleşim yüklenir.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_kur_qemu.py -->
```text
ayarlar yaz oturum=acik
baslat /ev/masaustu.elf terminal
ayarlar yaz oturum=kapali
```

## USB yedeği

Kurulu sistemde `yedekle` kullanıcı dosyalarını ve ayarları tek bir
imzasız ZIP dosyasında toplar. `/ayarlar` arşivde ayrı bir köktür.
Açılış günlükleri ve sistem kayıtları kurulu diskte kalır. ZIP en çok
64 KiB boyutundadır. USB veri bölümünü yazılabilir bağlayın ve yeni bir
dosya adı seçin. Geri yükleme her üyeyi ve çakışmaları yazmadan önce
denetler. Aynı baytları içeren dosyaları korur ve farklı içerikle
karşılaşırsa işlemi durdurur.

Bir veya daha fazla `/ev` alt dizinini seçmek için yedek dosyası adından
sonra dizinleri yazın. `yedekle --artimli önceki.zip yeni.zip` kipinde iki
dosya için de USB üzerindeki yolu belirtin. Yeni ZIP, FAT değişiklik
zamanı, boyut ve SHA-256 özeti önceki kayıttan farklı olan dosyaları
saklar. Başlangıç arşivini ve artımlı arşivleri saklayın. Silinen
dosyalar için işlem kaydı üretilmez.

`yedek_liste` arşiv üyelerini CRC denetiminden sonra gösterir.
`geri_yukle` komutunda ZIP'ten sonra `/ev` altındaki dosya veya dizin
yollarını yazarak geri yüklenecek üyeleri seçin. Başlangıç ve artımlı
yedekleri sırayla uygularken değişen dosyaları değiştirmek için
`geri_yukle --degistir` kullanın.

Aşağıdaki sıra `/ev/belge` için temel yedek, sonraki değişiklikleri
içeren ZIP ve artımdan tek dosya geri yükleme örneğidir.

<!-- dalga52-kapi: tests/drivers/disk/dalga52_yedek_qemu.py -->
```text
yedekle /diskler/usb0p1/tam.zip /ev/belge
yedekle --artimli /diskler/usb0p1/tam.zip /diskler/usb0p1/artim.zip /ev/belge
geri_yukle --degistir /diskler/usb0p1/artim.zip /ev/belge/bir.txt
```

`yedekle --deflate` ZIP üyelerini sıkıştırır ve başarılı yazımdan
sonra giriş boyutunu, ZIP boyutunu, ZIP'in girişe oranını ve geçen
mikrosaniyeyi bildirir. Giriş boyutuna yedek bilgi kaydı dâhildir.
Oran, ZIP boyutunun giriş boyutuna tam sayı yüzdesidir. Küçük
arşivlerde ZIP başlıkları yüzünden oran %100'ü aşabilir. Süre
arşivin hazırlanmasından USB'ye yazılan baytların eşitlenmesine
kadar ölçülür. Artımlı kipte `--deflate` seçeneğini `--artimli`
seçeneğinden önce yazın.

<!-- dalga52-kapi: tests/drivers/disk/dalga52_yedek_qemu.py -->
```text
yedekle --deflate /diskler/usb0p1/sikismis.zip /ev/oran
yedekle --deflate --artimli /diskler/usb0p1/tam.zip /diskler/usb0p1/artim-s.zip /ev/belge
```

`yedek_zamanla gunluk /diskler/usb0p1 2026-12-25 23:30:00` yedeği
belirtilen RTC tarihinden başlayarak her gün çalıştırır. `haftalik`
aynı gün ve saatte yedi günde bir
çalışır. Takvimi kaydederken hedef USB takılı olmalıdır. Saatinde USB
takılı değilse aynı birim yeniden takılınca bekleyen yedek alınır.
Masaüstü tamamlanan yedeği bildirir. `yedek_zamanla iptal` takvimi kaldırır.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_yedek_qemu.py -->
```text
bagla --yazilabilir usb0p1
yedekle /diskler/usb0p1/yedek.zip
geri_yukle /diskler/usb0p1/yedek.zip
```

## Güncelleme

ESP çekirdek yuvaları ayarlanmış sistemlerde `guncelle` imzalı KEMUPD2
paketini boşta olan yuvaya yazar. Yönetici oturumunda HTTP veya HTTPS
adresi kullanılabilir.
Aynı işlem masaüstünde **Ayarlar → Ağ → Güncelle** ile başlatılır. Adresi
ayarlara girip Enter'a basın. Yeni sürüm hazır olduğunda yeniden başlatın.
UEFI, sonraki açılışta yeni yuvayı dener. Masaüstü aşaması tamamlanırsa
seçim kalıcı olur. İki başarısız denemeden sonraki açılış önceki iyi yuvayı
seçer. Elle geri dönmek için ESP'deki `/EFI/KEMGU/AYAR.TXT` içinde iyi
yuvanın harfini `cekirdek_yuvasi=A` veya `cekirdek_yuvasi=B` olarak
belirtin. Ağ güncellemesine dönmeden önce `cekirdek_yuvasi=otomatik`
yazıp yeniden açın. Yuva kurulumu ve yerel paket sunumu
[ESP çekirdek yuvaları kılavuzunda](../docs/drivers/dalga51_yuvalar.md) açıklanır.

**Ayarlar → Ağ → Güncelleme geçmişi** son sekiz kaydı gösterir. Her
kayıtta UTC tarihi, sürüm numarası ve sonuç yer alır. **Hazır** yeniden
başlatmayı bekleyen, **İyi** onaylanan sürümü gösterir. **Geri dönüş**
satırı UEFI'nin reddettiği sürümü gösterir. Geçmiş açılış ESP'sinde saklanır.

### Ham disk bölümlü kurulumlar

`guncelle` kurulu diskteki B sistem bölümünü hazırlar. Kurulum ortamı
yayıncı anahtarını ve HTTPS indirme aracını ESP'de taşımalıdır. Paket
imzası, hedef mimari, sürüm ve SHA-256 özeti geçerli olduğunda imaj B'ye
yazılır ve sonraki açılış bu imajı seçer.

B açılışında kabuk hazır olduğunda sistem sürümü sağlıklı olarak
işaretler. Kabuk açılmadan duran bir konuk yeniden başlatılabilir.
Üç başarısız açılıştan sonra ürün yazılımı diskteki önceki A imajını
seçer. `/ev` ve `/ayarlar` iki sistem sürümünde de aynı veri bölümünü
kullanır.

Paket adresini yayıncınızdan alın. Aşağıdaki adres QEMU testinde
kullanılan yerel HTTPS sunucusuna aittir. `GUNCELLE B HAZIR` ile yeni
sürüm numarasını gördükten sonra sistemi yeniden başlatın. İmza, özet
veya sürüm denetimi başarısız olduğunda disk içeriği korunur.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_guncel_qemu.py -->
```text
guncelle https://dalga39.test/iyi
```

Yayıncının imzalı kanal bildirimi adresiyle önce sürümü denetleyebilirsiniz.
Çıktı kanal adını, çalışan sistemin sürümünü ve aday sürümü gösterir.
Denetim 128 baytlık bildirimi alır. İmajın kurulması ayrı bir komut gerektirir.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_guncel_qemu.py -->
```text
guncelle --denetle https://dalga39.test/kararli
```

## Diskler ve dosyalar

`UYARI kirli FAT32` diskin düzgün kapatılmamış olabileceğini bildirir.
KEMGU, açılış sektörünün durum baytında bit 0 kuruluysa veya etkin
FAT tablosunun ikinci girdisinde temiz kapanış biti (27) silinmişse
uyarır. Salt okunur bağlama bu işaretleri değiştirmez ve onarım yapmaz.
`diskler` altında “tanınmadı” görünen NVMe bölümü bağlı değildir.
`TAHSIS PANIK` panik günlüğü için ayrılan RAM adresini ve bayt sayısını
gösterir. Başarılı açılışlarda da görünür.

`pwd` çalışma dizinini, `ls` dizin girdilerini, `diskler`
bağlanan bölümleri gösterir. `cd` ile dizin değiştirin ve
`cat` ile dosya okuyun. `/diskler` altında aygıt ve bölüm adı
kullanılır. x86 UEFI'de `/ev` önyükleme aygıtının yazılabilir
veri bölümüdür. EFI Sistem Bölümü salt okunurdur. `/ram`
x86'da geçici dosyalar içindir.

`ls -l saat.txt` dosya boyunu ve FAT32 değiştirme damgasını
gösterir. x86 FAT32 yazma yolu tarihi RTC'den alır. FAT32
değiştirme zamanı iki saniyelik çözünürlüktedir.

`mv kaynak/veri.txt hedef` dosyayı mevcut `hedef` dizinine
taşır. Hedefte aynı ad varsa işlem hata verir. Dizini
kopyalarken `cp -r --ilerleme kaynak kopya` kullanın.
Her tamamlanan girdi için `cp sayı/toplam yol` yazılır.

Aşağıdaki oturum, önyükleme USB'sinin ikinci bölümündeki
`bin` dizininde aynı dosyayı önce oluşturur, sonra sonuna
bir satır ekler. Son komut `ilk` ve `ikinci` satırlarını
gösterir.

<!-- dalga32-kapi: tests/qemu/boru_kahin.py -->
```text
bagla --yazilabilir usb0p2
cd /diskler/usb0p2/bin
echo ilk > n.txt
echo ikinci >> n.txt
kedi < n.txt
```

`mkdir` dizin oluşturur, `yaz` metni dosyaya kaydeder,
`cp` dosya kopyalar, `mv` taşır, `sil` dosya ve
`rmdir` boş dizin kaldırır. FAT32 uzun adları, Türkçe
karakterleri ve kısa ad çakışmalarını destekler.

<!-- dalga32-kapi: tests/qemu/ramdisk_kahin.py -->
```text
mkdir /ev/agac
mkdir /ev/agac/alt
yaz /ev/agac/alt/çığ.txt içerik
find /ev/agac -name *.txt
cp -r /ev/agac /ev/kalici
du /ev/kalici
df /ev/kalici
```

`find` iç içe dizinlerde ad arar. `du` ayrılan baytı,
`df` toplam, kullanılan ve boş küme sayısını ve küme
boyutunu verir. x86'da `rm -r` önyükleme verisinde ve
`/ram` içinde çalışır. Kök ve geçerli dizin korunur.
`sync` bekleyen disk yazmalarını tamamlar.

x86 kabuğunda `fsck` FAT32 tablosunu ve dizin zincirlerini
denetler. Aşağıdaki örnek ikinci bir QEMU diskinde sahipsiz
kümeleri bulur. Yazma izni verildikten sonra `--onar` bu
kümeleri boşaltır ve FSInfo sayaçlarını yeniler. Çapraz zincir
veya dosya boyu hatası işlemi durdurur.

<!-- dalga32-kapi: tests/drivers/fs/fsck_qmp.py -->
```text
fsck /diskler/nvme0p1
bagla --yazilabilir nvme0p1
fsck --onar /diskler/nvme0p1
fsck /diskler/nvme0p1
```

## Yönlendirme ve boru

`>` dosyayı oluşturur veya içeriğini değiştirir, `>>`
sonuna ekler, `<` standart girdiyi bir dosyadan alır.
`|` bir komutun standart çıktısını sonraki komuta
bağlar. Bir boruda en çok üç aşama vardır.

<!-- dalga32-kapi: tests/qemu/boru_kahin.py -->
```text
kedi < iz.txt | bul ağaç | say > sonuc.txt
kedi < utf.txt | head -n 2
wc -w < utf.txt
kedi < utf.txt | sort
kedi < utf.txt | uniq
```

Bu örnekler kapıda hazırlanan UTF-8 girdileri kullanır.
`tail -n` son satırları, `grep` düzenli ifadeyle eşleşen
satırları, `diff` iki girdinin satır farkını üretir.
`$?` son çıkış kodudur. `grep` eşleşme bulamadığında ve
`diff` fark bulduğunda kod 1 olur.

## Betik ve ortam

x86 kabuğu 256 KiB'a kadar betik dosyası ve 16.384
yürütülebilir satır kabul eder. Her yürütme aralığı en
az 4.096, uzun betiklerde aralıktaki adım sayısının dört
katı kadar adım çalıştırabilir. Sınır aşıldığında kabuk
hatalı satırı bildirir.

`ayarla` bir kabuk değişkeni tanımlar. `ortam` tanımları
gösterir. `$AD` gibi bir başvuru, değişkenin değerini
ekler. Betikte `#` ile başlayan satırlar yorumdur.

<!-- dalga32-kapi: tests/qemu/boru_kahin.py -->
```text
ayarla AD=ağaç
echo $AD
ayarla AD=ikinci
ortam
calistir -e deneme.ks
echo $?
calistir deneme.ks
```

`calistir -e` ilk hata veya sıfır dışı çıkış kodunda durur.
Kapıdaki `deneme.ks` örneğinde ilk koşum 1 döndürür.
`-e` olmadan sonraki satırlar çalışır. `/ev/.kabukrc`
varsa açılışta okunur ve değişkenler açılan kabuğa geçer.

Kimlik doğrulamalı oturum açıldığında kullanıcının ev dizinindeki
`.baslangic` o kullanıcıyla ve ev dizininden çalışır.
`bildir Hoş geldin` betikten masaüstüne bir satır gönderir. İleti
1–96 UTF-8 bayt olabilir. Masaüstü son iletiyi gösterir ve bildirim
geçmişine ekler. Başlangıç dosyası isteğe bağlıdır.

`eğer komut` sıfır çıkış kodunda ilk bloğu, sıfır dışı kodda
varsa `değilse` bloğunu çalıştırır. `iken komut` koşul sıfır
döndükçe bloğu tekrarlar. Her iki yapı `son` ile kapanır.
`$1`–`$9` konumsal argüman, `$#` argüman sayısıdır.
Aşağıdaki kapı örneği iki metin argümanıyla çalışır.

<!-- dalga32-kapi: tests/qemu/boru_kahin.py -->
```text
calistir -e akis.ks iki uc
```

### KEMGU kaynak araçları

Konakta x86_64 için iki kullanıcı aracını üretin.

```sh
make build/kemgu build/codegen
python3 tests/qemu/surec_elf.py build/kemgu.elf --kaynak test/kullanici/kemgu.kem --derleyici build/kemgu
python3 tests/qemu/surec_elf.py build/ir.elf --kaynak test/kullanici/parcalar/ir_elf.kem --derleyici build/kemgu
```

İki ELF'i de USB veri bölümünüzün `bin/` dizinine koyun. Örnekte USB bölümü
`/diskler/usb0p2`, kaynak dosyası `/ev/ornek.kem` yolunda.

<!-- dalga52-kapi: tests/qemu/dalga52_kemgu_kahin.py -->
```text
calistir /diskler/usb0p2/bin/kemgu.elf --token /ev/ornek.kem
calistir /diskler/usb0p2/bin/kemgu.elf --parse /ev/ornek.kem
calistir /diskler/usb0p2/bin/kemgu.elf --check /ev/ornek.kem
```

<!-- dalga53-kapi: tests/qemu/dalga53_llvm.py -->
```text
calistir /diskler/usb0p2/bin/kemgu.elf --llvm /ev/ornek.kem
/diskler/usb0p2/bin/kemgu.elf --llvm /ev/ornek.kem > /ev/ornek.ll
```

`--token` sözcük türünü, satırı, sütunu, bayt ofsetini ve uzunluğunu
tab ayrımlı olarak yazar. `--parse` düz sözdizimi ağacını, `--check`
tanı kodunu ve konumunu ya da `OK` sonucunu verir. Kaynak en çok
1 MiB olabilir. Ondalık sabitler binary64'e en yakın değere
yuvarlanır. Alt normal sayılar ve işaretli sıfır korunur.

`--llvm`, tip denetiminden geçen kaynağın x86_64 LLVM IR metnini
standart çıktıya yazar. `>` ile dosyaya kaydedip Düzenle'de
inceleyebilirsiniz. Çıktı `.ll` uzantılı LLVM IR metnidir.
Sonlu `kesirli32` sabitleri de derlenir. Örneğin `0.1` değeri tek
duyarlığa yuvarlanır. İki aday eşit uzaklıktaysa son biti çift olan seçilir.

Düzenle'de örneğin `fib.kem` dosyasını açın. Değişiklikleri
**Ctrl+S** ile kaydedip **F5**'e basın. Düzenleyici kaynağı denetler,
`kemgu.elf` ile IR üretir ve `ir.elf` ile derler. Alt panelde 55,
durum satırında çıkış kodu 0, ayrılan bellek ve süre görünür.
Bellek, sürece ayrılan sabit adres alanı ve sayfa tablolarının
KiB cinsinden toplamıdır. Süre, programı başlatmadan çıkışını
alana kadar 10 ms çözünürlükte ölçülür. Derlemeyi içermez.
F5 geçici dosyalarını işlem
sonunda siler. Yazılabilir `/ev` gerekir. İlk altı satır gösterilir.
Her süreç için üç saniye, IR için 64 KiB ve program çıktısı için
4.096 bayttan kısa bir akış sınırı vardır.

**Shift+F5** kayıtlı dosyayı derler ve masaüstüne **F5 ELF** simgesini
ekler. Simgeye çift tıklayın. Program yeni bir terminalde çalışır.
Bu tek kısayol için `/ev/f5uyg.elf` kullanılır. Var olan dosya korunur.
Başka bir program eklemek için önce Dosyalar'da eski ELF'in adını
değiştirin. Kaynağı sonradan düzenlemek bu ELF'i değiştirmez.

Yalnız güvenilir kaynaklarınızı çalıştırın. Tamsayı döngüleri,
kesirli32 ve kesirli64 aritmetiği, işlev değerleri, lambdalar, metin
işlemleri, diziler ve basit yapılar desteklenir. Kesirli sonucu görmek
için örneğin `yazdir_metin(kesirli_metin(7.0 / 3.0));` yazın.
Dizinin ilk indisi 0'dır. Negatif indis veya dizi boyuna eşit ya da
daha büyük bir indis, okumada ve yazmada programı 134 koduyla
durdurur. Desteklenmeyen bir çağrıda, örneğin `arg_sayi()` için
F5 ilgili IR satırını gösterir. F5 ve Shift+F5 kaynak denetiminde hata bulursa
imleç ilk tanının satır ve sütununa gider. Başka bir tanıya tıklayarak
o konuma geçebilirsiniz. Kaynak konumu olmayan IR hatalarında imleç
yerinde kalır.
Kalıcı bir ELF için kabukta önce yukarıdaki yönlendirmeyle
`/ev/ornek.ll` dosyasını oluşturun. Sonra
`calistir /diskler/usb0p2/bin/ir.elf /ev/ornek.ll /ev/ornek.elf`
ve `calistir /ev/ornek.elf` komutlarını çalıştırın. Çıktı yolunda
önceden bir dosya bulunmamalıdır.

Düzenle'de kayıtlı bir `.kem` dosyasını açıp F7'ye basın.
`kemgu.elf` programı `/bin`, çalışma dizini, `/KEMGU` ve
`/diskler/usb0p2/bin` altında bu sırayla aranır. Bir tanıya
tıklayınca düzenleyici ilgili satır ve sütuna gider. Değişiklik
yaptıysanız denetimden önce dosyayı kaydedin.

Kayıtlı bir `.kem` dosyasında **Shift+F7**, konukta LLVM IR üretir
ve metni salt okunur **LLVM IR** penceresinde açar. Satır sayısı ve
tanımlanan işlevlerin adları metnin üstünde görünür. Pencereyi
kapatınca düzenleyiciye dönersiniz. Kaydedilmemiş kaynak
değişikliklerini önce kaydedin.

Düzenle'de `Ctrl+Shift+N` ile **Yeni KEMGU dosyası** şablonunu açın.
`Ctrl+S` ile `.kem` uzantılı bir dosya adı verin. Açık belgenizde
kaydedilmemiş değişiklik varsa önce onu kaydedin.

Kabukta **kemgu derle x.kem** yazınca ön uç ve kod üreticisi
sırayla çalışır. `kemgu.elf` ile `ir.elf` aynı program dizininde
olmalıdır. Kaynağın yanına `x.elf` yazılır. Programı çalıştırmak için
örneğin `calistir /ev/veri/x.elf` kullanın. Derleme, aynı adlı bir
`.ll` veya `.elf` zaten varsa onu korur. Kendi oluşturduğu geçici
`.ll` dosyasını bitince siler. Çıktı dizini yazılabilir olmalıdır.
Derleme için kaynak yolunu da verebilirsiniz.

x86-64 üzerinde hata ayıklarken **kemgu derle --ayikla x.kem**
kullanın. ELF içinde işlev adlarını adreslerle eşleyen bir simge
tablosu oluşur. Sıfıra bölme, geçersiz kaydırma ve dizi sınırı
paniklerinde tanının altında `Islev: hesap` gibi bir satır görünür.
Program yine 134 koduyla durur. IR dosyanız hazırsa
`ir --ayikla x.ll x.elf` de aynı bilgiyi ekler.

Kaynak örneklerini konukta bir klasöre çıkarmak için `--ornekler`
kullanın. Komut `temel.kem` ve `sayac.kem` ile birlikte on F5 örneği kurar.
`kare.kem` iki kez kare alır (81), `ebob.kem` ortak böleni bulur (6),
`faktor.kem` faktöriyel hesaplar (120), `fib.kem` Fibonacci terimini
bulur (55) ve `toplam.kem` 1 ile 10 arasındaki sayıları toplar (55).
Komut klasörde bulunan aynı adlı dosyaları korur.

Şu örnekleri Düzenle'de açıp **F5** ile çalıştırın.

| Dosya | İşlem | Çıktı |
|---|---|---|
| `kesir.kem` | 3 ve 4,5 ölçümlerinin ortalamasını hesaplar. | 3.75 |
| `lambda.kem` | Dışarıdaki `pay` değerini yakalayan işlevle 35’e 7 ekler. | 42 |
| `ulke.kem` | Metin dizisinin son öğesini boyutundan bir çıkararak seçer. | Türkiye |
| `yazi.kem` | Boş diziye iki parça ekleyip birleştirir. | KEMGU |
| `zaman.kem` | İki süreyi toplar, ilk öğeyi değiştirir ve birim ekler. | 45 dk |

<!-- dalga52-kapi: tests/qemu/dalga52_kemgu_kahin.py -->
```text
calistir /diskler/usb0p2/bin/kemgu.elf --ornekler /ev/ornekler
```

ARM64 Model B QEMU kâhinleri ayrı kullanıcı ELF'lerinde `--token`
ve `--llvm` çıktılarını doğrular. ARM seri kabuğunun `calistir` komutu
`.ks` betikleri içindir. [Model B ELF ve IR kâhini](../docs/drivers/dalga53_oz_barindirma.md#11-arm64-model-b).

## Düzenleyici, geçmiş ve işler

x86 kabuk isteminde `Ctrl+A` satır başına, `Ctrl+E` satır
sonuna gider. `Ctrl+K` imleçten satır sonuna kadar siler.
`Ctrl+R` geçmişte yazdığınız metni sondan başa arar. Yeniden
`Ctrl+R` daha eski eşleşmeye geçer. Enter bulunan komutu
çalıştırır. Boş sorguda ikinci Ctrl+R en yeni kaydı seçer.
Esc önceki taslağı ve imleci geri getirir.

`geçmiş` x86 kabuğunda tutulan komutları eskiden yeniye numaralandırır.
`!1` o anki listenin ilk komutunu yürütür. Tekrar edilen komut geçmişte
özgün metniyle görünür.
`!-3` en sondan üçüncü komutu yürütür. `gecmis ara` metin
eşleşmelerini listedeki numaralarıyla gösterir.

<!-- dalga31-kapi: tests/qemu/dalga31_takmagecmis_kahin.py -->
```text
gecmis ara merhaba
!-3
```

x86 ekranında aşağıdaki komut düzenleyiciyi açar.
`Ctrl+Insert` geçerli satırı varsa satır sonuyla birlikte
kopyalar. `Ctrl+V` yapıştırır. `Ctrl+O` yeni belge açar ve
`Ctrl+T` açık belgeler arasında sırayla geçer. Her belgede
imleç ve düzenleme geçmişi korunur. `Ctrl+S` etkin belgeyi
kaydeder. `Ctrl+Q` açık belgelerden biri değişmişse uyarır.
İkinci `Ctrl+Q` kaydetmeden çıkar.

<!-- dalga32-kapi: tests/qemu/duzenle_kahin.py -->
```text
calistir /diskler/usb0p2/bin/duzenle.elf /diskler/usb0p2/notlar/deneme.txt
```

Kabuk ekranında `Shift+PgUp` görüntüyü geçmişe alır,
`Shift+PgDn` canlı görüntüye doğru ilerler. Yazmaya
başlamak canlı istemi geri getirir. Hata satırları
kırmızıdır.

<!-- dalga32-kapi: tests/qemu/is_kahin.py -->
```text
hesap uzun &
isler
sonlandir %3
onplan %3
echo $?
```

Sondaki `&` komutu arka planda başlatır. `isler` iş
numarasını ve durumunu listeler. `onplan` işi ön plana
alır ve çıkış kodunu toplar. Örnekteki `%3` kapının
üçüncü işidir. Kendi oturumunuzda `isler` çıktısındaki
numarayı kullanın.

x86 kabuğunda `dayanim 5` seri hatta beş saniyede bir `DAYANIM` satırı
yazar. `dayanim dur` yayını keser. Uzun ön plan komutları örneği geciktirebilir.
`t` açılıştan beri geçen milisaniye, `cekirdek_heap` serbest bloklar çıkarıldıktan
sonra başlıklar dahil kullanılan bayt, `kullanici_heap` canlı süreçlere eşlenmiş
toplam heap baytıdır. Bu alan uygulama içindeki boş blokları da içerir.
`surec` canlı süreçleri, `tcp_acik` etkin yuvaları, `tcp_biten` düzgün kapanan
bağlantıları sayar. `hata` TCP hata, ret ve veri uyuşmazlığı sayaçlarının toplamıdır.

`ps` süreçleri ve zamanlayıcı dilimlerini listeler. x86
`top` tek örnek alır ve süreç başına CPU yüzdesini,
ayrılmış bellek baytlarını ve durumu gösterir. Belleğe
sayfa tabloları dahildir. Örnek, hesaplama yapan bir
sürecin çalışmasını gösterir.

<!-- dalga32-kapi: tests/drivers/uygulama/ps_qmp.py -->
```text
baslat hesap uzun &
top
sonlandir 1
ps
bekle 1
```

Örnekteki PID 1, kapı konuğunun ilk sürecidir. Kendi
oturumunuzda `baslat` çıktısındaki PID'yi kullanın.

x86'da `oldur`, kabuktan başlatılan bir sürece sinyal
gönderir. `DURDUR` süreci askıya alır ve `ps` durumunu
`durdu` olarak gösterir. `SURDUR` onu sürdürür.
`SONLANDIR` varsayılan olarak 143, `KULLANICI1` 138
çıkış kodu üretir. Süreç iki sinyal için işleyici
kaydedebilir. Askıdayken gelen işleyici çağrısı, süreç
sürdürülünce çalışır. `sinyal.elf` kâhin uygulaması
bu örnekte KULLANICI1'i yakalar.

<!-- dalga32-kapi: tests/qemu/dalga32_sinyal_kahin.py -->
```text
sinyal &
oldur -DURDUR 1
ps
oldur -KULLANICI1 1
oldur -SURDUR 1
oldur -SONLANDIR 1
bekle 1
```

x86'da `oncelik` bir programın zaman dilimi ağırlığını
1–16 aralığında ayarlar. Varsayılan ağırlık 1'dir ve
alt süreçler başlatanın ağırlığını devralır. QEMU kâhini
aynı işlemciye bağlı şu iki işin payını ölçer.

<!-- dalga32-kapi: tests/qemu/dalga32_oncelik_kahin.py -->
```text
oncelik 1 hesap uzun yerel &
oncelik 4 hesap uzun yerel &
ps
```

`bekle` bir PID veya `%N` iş numarası alır. Normal
çıkışın kodunu `$?` içine koyar. Sonlandırmada kod
128 + sinyal numarasıdır. Duraklatılan bir işi beklemek
148 döndürür. x86'da `ps -kaynak` kullanıcı CPU süresini
mikrosaniye, ayrılan belleği bayt, VFS tanıtıcılarını
ve zamanlama ağırlığını sayı olarak verir.

<!-- dalga32-kapi: tests/qemu/dalga32_zaman_kahin.py -->
```text
zaman hesap
zaman surecden cocuk
echo $?
ps -kaynak
```

`zaman`, duvar süresini ve komutun başlatıp beklediği
yeni ön plan süreç ağaçlarının kullanıcı CPU süresini
mikrosaniye olarak yazar. Toplama, kök beklemesi bittiğinde
sonlanmış alt süreçlerin süresi ve çalışan alt süreçlerin
o ana kadar tamamladığı dilimler girer. Uyku ve gözetmen
kipindeki sistem çağrıları ayrı kalır. Zaman raporu
komutun çıkış kodunu korur.

Kâhindeki `agacden.elf` iki yaprağı olan bir süreç ağacı
oluşturur. Yaprak kipinde tek işin CPU süresi ölçülür.

<!-- dalga32-kapi: tests/qemu/dalga32_agac_kahin.py -->
```text
zaman agacden yaprak
zaman agacden
```

## x86 ekran ve klavye

USB fare tekerleği kabuk çıktısını üç satır kaydırır.
`konsol ara Satır 12` kaydırma tamponundaki en yeni eşleşmeyi
ekranın üstüne getirir.

`klavye tr-q`, `klavye tr-f` ve `klavye us` fiziksel klavye düzenini değiştirir. `klavye tr` Türkçe Q ile eşdeğerdir.
Her açılışta aynı düzeni seçmek için ilgili komutu
`/ev/.kabukrc` dosyasına bir satır olarak ekleyin.

`takma gun=echo` ile tanımlanan kısayol, `gun merhaba`
komutunda `echo merhaba` olarak açılır. `takma` tanımları
listeler. Kalıcı tanımı `/ev/.kabukrc` dosyasına ekleyin.
Tanımda `$1`–`$9` verilen konumlardaki argümanları, `$#`
argüman sayısını alır. Yer tutuculu tanımlar yalnız seçilen
argümanları geçirir. Eksik konum boş metne açılır.

<!-- dalga31-kapi: tests/qemu/dalga31_takmagecmis_kahin.py -->
```text
takma ters=echo $# $2 $1
ters ilk son
```

x86 düzenleyicisi `.kem` dosyalarında anahtar kelimeleri
renkli gösterir. `baslat bul --sinir 1 -i ağaç a.txt b.txt`
dosyaların tamamında toplam bir eşleşme gösterir.

`ekran kip` etkin çözünürlüğü, UEFI'nin devrettiği GOP kipini
ve QEMU standart VGA'da kullanılabilen BGA kiplerini gösterir.
`ekran kip 1024x768` desteklenen VGA üzerinde çözünürlüğü
değiştirip konsol görünümünü yeniden kurar.

## USB seri bağlantı

x86 `seri` tanınan USB seri aygıtını bildirir. QEMU'nun
`usb-serial` aygıtı FTDI olarak görünür. Kâhin konak soketinden
giden baytları alır ve karşı yönde kendi yanıtını yollar.

<!-- dalga32-kapi: tests/drivers/usb/seri_qmp.py -->
```text
seri
seri yaz Merhaba seri
seri oku
```

### Dosya izleme

x86'da `izle yol` bir dosyayı veya dizinin doğrudan girişlerini izlemeye
başlar. Oluşturma, yazma, silme ve taşıma olayları oluş sırasıyla tutulur.
`izle oku` kuyruğu boşaltır. 32 olaydan sonra gelenler `IZLE KAYIP` olarak
sayılır. `izle durdur` izlemeyi bitirir.

<!-- dalga35-kapi: tests/qemu/dalga35_izle_kahin.py -->
```text
mkdir /ev/olay
izle /ev/olay
yaz /ev/olay/ilk.txt bir
mv /ev/olay/ilk.txt /ev/olay/son.txt
sil /ev/olay/son.txt
izle oku
izle durdur
```

`izle -r` aynı bağlı dosya sistemi içindeki alt dizinleri izler.
İzleme başladıktan sonra oluşturulan dizinler de kapsama girer.

<!-- dalga35-kapi: tests/qemu/dalga35_izle_kahin.py -->
```text
izle -r /ev/olay/alt
mkdir /ev/olay/alt/derin
yaz /ev/olay/alt/derin/iz.txt veri
izle oku
izle durdur
```

## Yerel ağ ve HTTP

`ag dns` önbellekteki IPv4 adresini ve saniye cinsinden kalan
süresini gösterir. `ag dns temizle` kaydı boşaltır.
`ag dns bozuk.test` yerel DNS kâhinindeki adı sorgular.

x86_64'te `ag durum` DHCP satırının altında Ethernet durumunu yazar.
Görev çubuğundaki ağ simgesi aynı üç durumu gösterir. Yeşil, bağlantı
ve IP adresi; sarı, bağlantı var ama IP adresi yok; kırmızı, bağlantı yok.

x86_64'te sabit IPv4 profilinde ilk DNS adresinden sonra isteğe bağlı
ikinci adresi yazabilirsiniz. Kabukta `ayarlar yaz` komutunun `dns2`
anahtarı aynı alanı ayarlar. İlk sunucu geçerli bir yanıt vermezse
çözücü ikinciye geçer. TTL'si sıfır olan yanıt yeniden kullanılamaz.

x86_64 ve ARM64'te `ag dns tcp` TCP/53 üzerinden sorgulanacak IPv4 çözümleyicisini
seçer. Bu örnekte 10.0.2.100, QEMU'nun konaktaki geri döngü DNS
sunucusuna yönlendirdiği adrestir. `cozumle` olumlu yanıtı TTL
süresince saklar. `ag dns tcp kapat` önbelleği temizler ve DHCP ile
edinilen UDP çözümleyicisine döner.

<!-- dalga35-kapi: tests/qemu/dalga35_dns_kahin.py -->
```text
ag dns tcp 10.0.2.100
cozumle cache.test
ag dns tcp kapat
```

Seçilen TCP çözümleyicisinden `--aaaa` ile IPv6 adresi, `--ters`
ile IPv4 veya IPv6 adresinin PTR kaydı alınır.

<!-- dalga35-kapi: tests/qemu/dalga35_dns_kahin.py -->
```text
ag dns tcp 10.0.2.100
cozumle --aaaa ipv6.test
cozumle --ters 192.0.2.17
cozumle --ters 2001:db8::17
ag dns tcp kapat
```

Yerel QEMU soket ağı üzerinde birinci konukta
`aktar ver 9119 /diskler/usb0p2/bin` çalıştırın. İkinci konukta
`aktar al http://192.0.2.1:9119/iz.bin iz.bin` ile alın.
HTTP dizin listesi adları UTF-8 bayt sırasına göre gösterir.
Yanıtın `Content-Type` alanı dosya uzantısına göre seçilir.

`ag` alt komutları arayüzleri ve TCP durumunu gösterir.

x86 ve ARM'da `ag tcp liste` etkin TCP yuvalarını yerel ve uzak portlarıyla
listeler. `ag tcp <yuva>` seçilen bağlantının tıkanıklık penceresini
(`cwnd`), yavaş başlangıç eşiğini ve uçuşta onay bekleyen baytları gösterir.
Son sütun bağlantının yeniden iletim sayısıdır. Yuva numarası bağlantı
kapandıktan sonra başka bir bağlantıya atanabilir.

<!-- dalga32-kapi: tests/qemu/ag_tcp_secenek.py -->
```text
ag tcp liste
ag tcp 1
```

x86'da Nagle, uçuşta veri varken küçük yazmaları birleştirir.
Gecikmeli ACK, iki veri kesitini tek onayla karşılayabilir.
İki ayar varsayılan olarak açıktır. Aşağıdaki ayarlar yeni
bağlantılara uygulanır.

<!-- dalga32-kapi: tests/qemu/dalga32_tcp_kucuk_kahin.py -->
```text
ag tcp nagle kapat
ag tcp nagle ac
ag tcp gecikmeli kapat
ag tcp gecikmeli ac
```

`indir` bir HTTP yanıtını dosyaya kaydeder. x86_64 istemcisi gzip
yanıtlarını sabit uzunluklu ve parçalı aktarımlarda açar. Sıkıştırılmış ve
açılmış gövde için ayrı ayrı 2 MiB sınırı vardır. Gzip sağlama toplamı
doğrulandıktan sonra hedefe yazılır. İstemci kapısı ayrıca yönlendirmeleri ve
zaman aşımını sınar.

x86_64'te `indir URL DOSYA URL DOSYA` aynı sunucuya ait isteklerde
HTTP bağlantısını yeniden kullanır. Sunucu boşta bağlantıyı kapatırsa
ve yanıt başlamamışsa sonraki GET bir kez yeni bağlantıda denenir.

Yerel QEMU örneğinde `/diskler/usb0p2/bin` altındaki dosyaları
sunmak için aşağıdaki komutu çalıştırın. Kâhin, konaktan üç
HTTP/1.1 isteğini tek bağlantıyla gönderir.

<!-- dalga35-kapi: tests/qemu/dalga35_http_kahin.py -->
```text
sunucu http /diskler/usb0p2/bin
```

x86_64 ve ARM64 üzerinde `indir --devam URL DOSYA`, yerel dosyanın boyundan
başlayan aralığı ister. Sunucunun bildirdiği başlangıç ve toplam boy
doğrulanır. Aralık geçersizse veya yanıt yarıda kesilirse yerel dosya
korunur. Dosya yoksa baştan indirilir.

<!-- dalga32-kapi: tests/qemu/is_kahin.py -->
```text
ag ayarla 10.0.2.15/24 10.0.2.2
```

HTTP sunucusunu açmak için çalışma dizinini verin.

<!-- dalga32-kapi: tests/qemu/ag_http_kahin.py -->
```text
sunucu http /ev
```

İlk komut QEMU slirp örneğinin adresini kullanır. İkinci
komut `/ev` ağacını konuk portu 8080'de sunar. Konak kâhini,
`127.0.0.1` üzerinde açılan yönlendirilmiş porttan dizin listesini
ve dosyaları alır. x86_64 sunucusu istemci gzip kabul ettiğinde
120 KiB'a kadar statik dosyaları sıkıştırır. Daha büyük dosyaları
doğrudan aktarır. Olmayan dosya 404 verir. `Ctrl+C` sunucuyu durdurur.
Statik dosyalarda tek bir `Range: bytes=a-b` aralığı 206 yanıtı
üretir. Açık uçlu aralıklar ve sonek aralıkları desteklenir.
Dosyanın dışından başlayan istekler 416 döndürür.

ARM64 istemci sabit ve parçalı gzip yanıtlarını açar.
Aktarılan ve açılmış gövde için 64 KiB sınırı vardır.
ARM64 sunucu en çok 64 KiB'lık statik dosyaları gzip ile veya
tek bayt aralığıyla verir. Tek bağlantıyı işler, yanıt sonunda
bağlantıyı kapatır. Curl ve Python istemci kâhinleri localhost
üzerindeki QEMU ile çalışır.

<!-- dalga34-kapi: tests/qemu/dalga34_arm_http_kahin.py -->
```text
sunucu http /ev/VERI
```

### SSH

x86_64 KEMGU terminalinde `ssh`, SSH-2 sunucusunda etkileşimli kabuk
açar. Hedef `kullanici@ana_makine[:port]` biçimindedir. Varsayılan
port 22'dir. Aşağıdaki örneklerde `HEDEF` ortam değişkenine kendi
hesabınızı, adresinizi ve gerekiyorsa portu yazın.

İlk bağlantıda gösterilen `SHA256:` parmak izini güvenli bir kanaldan
aldığınız sunucu parmak iziyle karşılaştırıp eşleşiyorsa `evet` yazın.
Anahtar `$HOME/.ssh/known_hosts` dosyasına kaydedilir. Parola istenirse
girişiniz ekranda görünmez.

`ssh-anahtar uret`, `$HOME/.ssh/id_ed25519` ve
`$HOME/.ssh/id_ed25519.pub` dosyalarını oluşturur. Özel anahtar
şifrelenmeden saklanır. İzinleri kısıtlanmış ev dizini kullanın.
Açık anahtar satırını sunucu hesabının `authorized_keys` dosyasına
ekleyin. [Spark'a açık anahtar kurma](Gercek_Donanim_Seri_Dongu.md#ssh-ile-sparka-bağlanma)

<!-- dalga37-kapi: tests/drivers/ag/dalga37_spark_qemu.py -->
```text
ssh-anahtar uret
```

`-i` seçeneği özel anahtar dosyasını seçer. Bu QEMU örneğinde dosya USB
bölümündeki `veri/client` yolundadır. Kendi kurulumunuzda ürettiğiniz özel
anahtarın yolunu verin.

<!-- dalga37-kapi: tests/drivers/ag/dalga37_openssh_qemu.py -->
```text
ssh -i /diskler/usb0p2/veri/client $HEDEF
```

Etkileşimli oturum `xterm-256color` PTY ister. Ok tuşları, Ctrl
tuşları, Türkçe karakterler ve alternatif ekran desteklenir. Terminal
penceresini boyutlandırdığınızda sunucu yeni ölçüleri alır. Sunucu kabul
ediyorsa `-e` ile uzak oturuma bir ortam değeri gönderebilirsiniz.
Hedeften sonra komut verilirse komutun çıkış durumu yerel kabuğa döner.
Aşağıdaki örnekte test sunucusu `cikti` isteğine sabit veri döndürür.

<!-- dalga37-kapi: tests/drivers/ag/dalga37_kanal_qemu.py -->
```text
ssh -e LANG=deney $HEDEF
ssh $HEDEF cikti > /diskler/usb0p2/ssh.bin
```

`ssh kopyala al` uzak dosyayı yerel yola, `ssh kopyala gonder` yerel
dosyayı uzak yola SFTP v3 ile aktarır. Her çağrı tek dosya işler ve
var olan hedefi korur. Anahtarla bağlanmak için `kopyala` komutundan
hemen sonra `-i özel_anahtar` yazın.

<!-- dalga37-kapi: tests/drivers/ag/dalga37_sftp_qemu.py -->
```text
ssh kopyala al $HEDEF al.bin /diskler/usb0p2/aldi.bin
ssh kopyala gonder $HEDEF /diskler/usb0p2/veri/sftp.bin gonder.bin
```

| Yerel hata | Çıkış kodu |
| --- | --- |
| Bağlantı, kimlik doğrulama veya aktarım hatası | 1 |
| Geçersiz komut satırı | 2 |
| Sunucu anahtarı değişikliği | 3 |
| Ortak algoritma bulunamadı | 4 |
| Sunucu SSH-2 desteklemiyor | 5 |

SSH, ilk tercih olarak Curve25519 ve Ed25519 sunar. P-256 kullanan
sunucularla `ecdh-sha2-nistp256` ve `ecdsa-sha2-nistp256` de anlaşılabilir.
İstemci kullanıcı anahtarı için Ed25519 kullanır.

`--yeniden` etkileşimli bağlantı koparsa aynı hedefe bir kez yeniden
bağlanır ve sunucu anahtarını yeniden doğrular. `-i` kullanıldığında
özel anahtar tohumu bu SSH sürecinin belleğinde tutulur ve süreç
çıkmadan önce silinir. Parolayla girişte parola tekrar istenir.
Yeniden açılan kabuk yeni bir uzak oturumdur.

<!-- dalga37-kapi: tests/drivers/ag/dalga37_yeniden_qemu.py -->
```text
ssh --yeniden -i /diskler/usb0p2/veri/client $HEDEF
```

`-L`, KEMGU'daki `127.0.0.1` üzerinden bir TCP bağlantısını SSH
sunucusunun erişebildiği adrese iletir. `YON` ortam değişkenine
`yerel_port:uzak_ad:uzak_port` biçiminde değer verin. Bu örnekte
`&` ile kabuk başka bir yerel komut çalıştırmaya devam eder.
Yerel bağlantı kapanınca yönlendirme sonlanır.

<!-- dalga37-kapi: tests/drivers/ag/dalga37_yon_qemu.py -->
```text
ssh -L $YON -i /diskler/usb0p2/veri/client $HEDEF &
```

### SSH anahtar değişimi

`ssh_kex.elf`, SSH-2 sürüm satırını ve KEXINIT'i alır,
`curve25519-sha256` ile ortak sırrı hesaplar ve sunucunun Ed25519
imzasını doğrular. Üçüncü argüman, doğrulanmış 32 baytlık sunucu açık
anahtarının 64 onaltılık hanesidir. İmza denetiminden sonra TCP
oturumu kapanır. Program RDSEED veya RDRAND destekli bir x86 işlemci
ister. Derleme ve ölçüm adımları ayrı kılavuzda yer alır.
[SSH anahtar değişimi](../docs/drivers/dalga36_ssh.md)

<!-- dalga36-kapi: tests/drivers/ag/dalga36_ssh_qemu.py -->
```text
ssh_kex --yardim
```


## HTTPS ve sertifikalar

`indir` TLS 1.3 üzerinden HTTP/1.1 kullanır. Sunucu sertifikasının adını,
zincirini ve geçerlilik tarihini denetler. Konuğun RTC saati doğrulamada
kullanılır. ARM64 QEMU konuğunda TLS için VirtIO RNG ve PL031 RTC gerekir.
Bir istek en çok beş yönlendirme izler ve HTTPS'ten HTTP'ye
yönlendirmeyi reddeder. Tek bir `indir` çağrısında aynı HTTPS kökenine
yeniden bağlanırken geçerli bir TLS oturum bileti kullanılabilir.

Aşağıdaki örneklerde QEMU DNS kâhini `dalga39.test` adını yerel test
sunucusuna çözer. Dosyalar geçerli çalışma dizinine yazılır. İkinci
indirme örneği önce kısa bir dosya alır, ardından aralık isteğiyle tamamlar.

<!-- dalga39-kapi: tests/drivers/ag/dalga39_https_qemu.py -->
```text
indir https://dalga39.test/yon gzip.txt
indir https://dalga39.test/ilk aralik.txt
indir --devam https://dalga39.test/aralik aralik.txt
```

x86_64'te `tls dene` TLS sürümünü, şifre takımını, ALPN'yi ve sunucunun
sunduğu her sertifikanın konu adını, yayıncısını ve SHA-256 parmak izini
gösterir. İsteğe bağlı portun varsayılan değeri 443'tür. Sunucu OCSP yanıtı
eklerse `tls dene` sonucu sunucunun bildirdiği durum olarak gösterir.

<!-- dalga39-kapi: tests/drivers/ag/dalga39_https_qemu.py -->
```text
tls dene dalga39.test
```

x86_64 UEFI imajındaki sistem kökleri ESP'nin `/KEMGU/KOKLER.PEM`
dosyasından okunur. `guven ekle` bir CA sertifikasını parmak iziyle
kullanıcının `$HOME/.guven/` dizinine yazar. ARM64 sistem kökleri
`/diskler/virtio0p1/KEMGU/KOKLER.PEM` yolundan, kullanıcı kökleri ev
dizinindeki `.guven/` altındaki PEM dosyalarından okunur. Yerel test kökü
aşağıdaki x86_64 örneğinde USB veri bölümündedir.

<!-- dalga39-kapi: tests/drivers/ag/dalga39_guven_qemu.py -->
```text
guven ekle /diskler/usb0p2/veri/ca.pem
guven listele
```

`-k`, ad ve sertifika zinciri denetimini kapatır. Komut bu kipte
bir uyarı yazar. Bu kipi yerel tanılama verileriyle kullanın. Aşağıdaki yerel testte sertifika `yanlis.test` adını
kapsamaz.

<!-- dalga39-kapi: tests/drivers/ag/dalga39_https_qemu.py -->
```text
indir -k https://yanlis.test/metin dogrulanmadi.txt
```

x86_64 masaüstünde `goster --html` dosyayı etiketleri ayıklanmış metin
olarak görüntüler. `goster --metin` düz UTF-8 dosyasını açar. Yukarı ve
aşağı oklarla kaydırın, Escape ile pencereyi kapatın.

<!-- dalga39-kapi: tests/drivers/ag/dalga39_https_qemu.py -->
```text
indir https://dalga39.test/duz duz.txt
goster --metin duz.txt
indir https://dalga39.test/sayfa sayfa.html
goster --html sayfa.html
```

## Yerel paket deposu

Yerel depo dizini bir `paketler.txt` bildirimi ve bildirimin
işaret ettiği ELF dosyalarını içerir. Her satır paket adını,
sürümünü, ELF adını, bayt uzunluğunu ve SHA-256 özetini taşır.
Paket aracı kurulumdan önce dosyanın boyunu ve özetini doğrular.
Bu oturum, çalışma dizini `/ev` olan bir x86 kabuğunda çalışır.

<!-- dalga32-kapi: tests/qemu/ag_paket_kahin.py -->
```text
paket guncelle ./depo
paket liste
cd /ev/bin
paket kur hesapla
hesapla 44-2
paket kaldir hesapla
```

Konuk içinde çalışan bir HTTP deposuna aynı konuğun geri döngü adresinden
erişebilirsiniz. Örnekte `/ev/bin/paketler.txt` bildirimi, `kurulan`
paketinin kaynak dosyası olarak `aritmetik.elf` dosyasını gösterir.

<!-- dalga32-kapi: tests/qemu/dalga26_uygulama.py -->
```text
sunucu 18080 /ev/bin &
paket guncelle http://127.0.0.1:18080
paket kur kurulan
```

Kurulum indirilen ELF'i bildirimin SHA-256 değeriyle karşılaştırır.
Uyuşmazlık halinde kurulum hata verir ve geçici indirme dosyası silinir.

## İki panelli dosyalar, hesap ve saat

<!-- dalga32-kapi: tests/qemu/dalga26_uygulama.py -->
```text
dosyalar /ev/sol /ev/sag
hesap (1.25+2.5)*2
hesap gecmis
baslat saat geri 2
```

- İki paneli açmadan önce iki dizini oluşturun. Tab ile paneli değiştirin.
  F5 ve F6 seçili dosyayı karşı panele kopyalar veya taşır. Delete siler.
  Onay için E, vazgeçmek için H kullanın.
- `hesap` üç ondalık basamak kullanır. Çarpma ve bölmede daha küçük
  kesirler sıfıra doğru kesilir. Başarılı işlemler `/ev/.hesap-gecmis`
  dosyasına eklenir. Örneğin sonucu `7.5` değeridir.
- `baslat saat` saat uygulamasını açar. `geri` saniye, `alarm`
  `saat:dakika` veya `saat:dakika:saniye` alır. Geçmiş saat için
  bir sonraki günün aynı saati beklenir.

## Zamanlayıcı profili ve 64 MiB kopya

<!-- dalga32-kapi: tests/drivers/fs/buyuk_disk_kahin.py -->
```text
profil baslat
cp /diskler/usb1p1/BUYUK.BIN /diskler/sata0p1/KOPYA.BIN
profil durdur
profil oku
```

Kopya örneği yazılabilir SATA FAT32 hedefi ve mevcut 64 MiB USB kaynak dosyası
gerektirir. Profil komutu ARM ve x86 kabuğunda en fazla 4.096 kesilen adresi
kaydeder. Ham seri günlüğündeki adresleri aynı açılışın ELF dosyasıyla çözün.

```bash
python3 tools/kapi/profil_rapor.py build/kem_os.elf build/profil.seri
```

## x86 metin düzenleyicisi

`Ctrl+F` ileri, `Ctrl+B` geri arar. `Ctrl+H` aranan ve yeni
metni sorar. `1` ilk eşleşmeyi, `2` tüm eşleşmeleri değiştirir.
E onaylar, H iptal eder. `3` her eşleşme için ayrı onay ister.

`Ctrl+Z` düzenlemeyi geri alır ve düzenleme öncesindeki imleci
geri getirir. `Ctrl+Y` yineler. Tümünü değiştirme tek bir geçmiş
adımıdır. Aynı baytlarla değiştirme belgenin kayıt durumunu
korur. `Ctrl+S` kaydeder ve `Ctrl+Q` çıkar.

<!-- dalga35-kapi: tests/qemu/dalga35_duzenle_kahin.py -->
```text
baslat duzenle /ev/veri/duz.txt
```

## ARM seri kabuğu

ARM64 seri kabuğunda `/ev` yazılabilir köke işaret eder.
Yönlendirme ve metin araçlarının dosya ve boru tamponu
sınırı 64 KiB'dir. Düzenleyicide `Ctrl+F` ve `Ctrl+R`
ileri ve geri arar, `Ctrl+I` harf duyarlılığını değiştirir,
`Ctrl+W` değiştirir, `Ctrl+G` satıra gider. `Ctrl+Z/Y` geri
alır veya yineler. `Ctrl+C` satırı kopyalar, `Ctrl+V`
yapıştırır, `Ctrl+O/T` belge açar veya değiştirir. `Ctrl+S`
etkin belgeyi kaydeder ve `Ctrl+Q` çıkar. Arka plan betikleri
adımlar arasında seri kabuğa sıra verir. Saklanan iş çıktısı `onplan` ile okunur.

<!-- dalga32-kapi: tests/qemu/arm_kabuk_parite.py -->
```text
echo ilk > YON.TXT
echo son >> YON.TXT
cat < YON.TXT | kedi | cat
duzenle GIRDI/ESKI.TXT
calistir -e GIRDI/AKIS.KS iki uc
```

### ARM sanal konsolları, ISO ve ağ

PL011 isteminde `konsol sec 1`–`konsol sec 4` ayrı çalışma
dizini ve ortam taşıyan konsolları seçer. RAMFB takılıysa
önceki konsolun ekranı ve imleci de geri yüklenir.
`bagla iso` ARM'da 512 baytlık VirtIO bölümünden 2048
baytlık ISO9660 bloklarını salt okunur açar. `arsiv` hem ZIP
çıkarabilir hem de yeni ZIP yazabilir.

ARM'da DHCP istemcisini açıkça başlatabilir veya bir IPv4
ağ komutuyla ilk kirayı alabilirsiniz. Sunucu için önce
statik adres verin. DHCP havuzu ilk adresten başlayarak 16
adres tutar. DNS sunucusu A ve AAAA kayıtlarını dosyadan okur.

<!-- dalga31-kapi: tests/qemu/dalga31_arm_parite_kahin.py -->
```text
konsol sec 2
konsol listele
bagla iso virtio0p3 /mnt/cd
arsiv liste /ev/VERI/IN.ZIP
arsiv olustur CIKTI.ZIP --deflate PARCA.TXT
ag ayarla 192.0.2.2/24 0.0.0.0
ag dhcp sunucu 192.0.2.40 8
ag dns sunucu /ev/VERI/DNS.TXT
ag dhcp istemci
cozumle kontrol.test
```

### ARM oturumu ve ext2 izinleri

Veri bölümünde `/sistem/kullanicilar` varsa ARM seri kabuğu
giriş bekler. PL011 parola baytlarını ekrana veya seri
çıktıya yazmaz. Arka plan kabuk işleri başlatanın uid/gid
değerleriyle devam eder. Çıkış bekleyen işleri ve konsol
ekranlarını temizler.

Yönetici grubundaki hesap `yonetici` ile tek bir desteklenen
komutu yükseltebilir. Ev yolu verilmezse ARM kabuğu da `/ev/<ad>` oluşturur. ARM denetim günlüğü zamanı genel
sayacın saniye değeriyle yazar. Ext2 dosya işlemleri ve
`calistir` betikleri sahibin, grubun ve diğerlerinin izinlerini
uygular.

<!-- dalga31-kapi: tests/qemu/dalga31_arm_kullanici_kahin.py -->
```text
giris yon
yonetici kullanici listele
yonetici kullanici ekle eda 1050 42
yonetici bagla ext2-rw virtio0p3 /mnt/veri
kip 640 /mnt/veri/ortak/yeni
calistir /mnt/veri/is.ks
cikis
```

## Dalga 27 kabuk örnekleri

### ext2 okuma

x86 kabuğunda ext2 bölümü `/mnt` altında boş bir ada bağlanır.
Yol adları büyük ve küçük harfe duyarlıdır. Dosyalar doğrudan,
tek ve çift dolaylı adreslemeyle okunur. Bağ içindeki dosya
ve dizinler salt okunurdur.
Kısa ve blokta saklanan sembolik bağlantılar izlenir.
Mutlak bağlantı hedefleri bağlı ext2 bölümünün kökünden başlar.


<!-- dalga27-kapi: tests/drivers/fs/ext2_vfs_kahin.py -->
```text
bagla ext2 sata0p1 /mnt/veri
ls /mnt/veri
cd /mnt/veri/alt
cat konuk.txt
```

### Kabuk istemi ve dizin renkleri

x86 ekranında `ISTEM`, her yeni istemin metnini belirler. `%u` kullanıcı
adını, `%d` çalışma dizinini, `%t` RTC saatini ve `%k` son çıkış kodunu
yerleştirir. `%%` yüzde işareti gösterir. `ayarla ISTEM=` varsayılan `> `
istemine döner.

`ls --renk` dizinleri camgöbeği, çalıştırılabilir ext2 dosyalarını yeşil,
salt okunur dosyaları kehribar gösterir. Seri çıktı dosya adlarını düz
metin olarak verir.

<!-- dalga33-kapi: tests/qemu/dalga33_istem_kahin.py -->
```text
ayarla ISTEM=%u:%d:%t:%k
cd /mnt/renk
ls --renk
ayarla ISTEM=
```

### Tab ile tamamlama

x86 kabuğunda komutun veya yol bileşeninin ilk harflerini yazıp Tab'a
basın. Birden çok aday varsa kabuk adları listeler ve ortak öneki
tamamlar. Tek aday bulunduğunda imlecin sağındaki aynı bileşen de
değişir. Yolun kalan bölümü ve komutun argümanları korunur.

Örnekte `cat /ev/tab/al` yazıp Tab'a basınca `alfa.txt` ve
`alfa2.txt` listelenir. Ortak önek `alfa` olur. `.txt` ekleyip
Enter'a basınca ilk dosya okunur.

<!-- dalga35-kapi: tests/qemu/dalga35_tab_kahin.py -->
```text
mkdir /ev/tab
yaz /ev/tab/alfa.txt ilk
yaz /ev/tab/alfa2.txt ikinci
```

`kaynak` ile yüklenen betik işlevleri de komut adının ilk
sözcüğünde tamamlanır. Örnekte işlev betiğini yükleyin, `d52s`
yazıp Tab'a basın. `d52say` ve `d52satir` listelenir, önek
`d52sa` olur. `y bir` ekleyip Enter'a basınca `say:bir`
yazılır. `calistir` işlevleri betiğin çalıştığı süre boyunca tutar.

<!-- dalga52-kapi: tests/qemu/dalga35_tab_kahin.py -->
```text
kaynak /ev/veri/d52sekme.ks
```

### Ondalık hesap ve metin biçimleme

`hesap --kayan` dokuz anlamlı basamaklı ondalık kayan nokta kullanır.
İfadelerde `e` ile üs yazılabilir ve etkili üs −99 ile 99 arasındadır.
`$(hesap --kayan ...)` sonucu kabuk metni içinde kullanılabilir.

`bicimle --metin` içindeki `%s` metin, `%d` tam sayı, `%f` ondalık
değer ve `%%` yüzde işareti yazar. `%.2f` iki ondalık basamağa yuvarlar.
`%05d` sıfırla doldurur. Tırnaklar argüman içindeki boşlukları korur.
`\n` bir satır sonu ekler. Biçim çıktısı kabuk ikamesine ve dosyaya
yönlendirmeye uygundur.

<!-- dalga33-kapi: tests/qemu/dalga33_bicim_kahin.py -->
```text
echo $(hesap --kayan 1/8)
bicimle --metin "%s %05d %.2f%%\n" "iki  soz" -7 3.256
bicimle --metin %s:%04d\n yan -7 > /ev/bicim-sonuc.txt
cat /ev/bicim-sonuc.txt
```

### Notlar

`notlar ekle` bir başlık, bir etiket ve not metni alır. Başlık ile
etiket birer sözcüktür. Kayıtlar çalışma dizinindeki `.notlar.tsv`
dosyasında saklanır. Eklemek için yazılabilir bir ext2 dizinine geçin.
`notlar listele` isteğe bağlı etikete göre süzer. `notlar ara` başlık,
etiket ve metinde Türkçe büyük/küçük harfleri eşleştirir. Arama sonuç
bulamazsa çıkış kodu 1 olur. Bir kayıt en çok 4 KiB, defter 32 KiB'dır.
Yeni kayıtlarla aynı dizinde `.notlar.idx` oluşturulur. Bu dosya en az
üç harflik aramalarda adayları daraltır. Uygulama adayları not metniyle
doğrular. Dizini olmayan eski kayıtlar, kısa aramalar ve geçersiz dizin
kayıtları için defter doğrudan taranır.

`notlar listele --markdown [etiket]` terminalde `# Başlık`, `- Madde`,
`* Madde` ve `**kalın**` biçimlerini gösterir. Başlığın başında en çok
altı `#` bulunabilir. Kapanmayan kalın işareti olduğu gibi görünür.

<!-- dalga33-kapi: tests/qemu/dalga33_notlar_kahin.py -->
```text
bagla ext2-rw nvme0p1 /mnt/not
cd /mnt/not/defter
notlar ekle İş okul bir ağaç
notlar listele okul
notlar ara ağaç
```

### Komut, aritmetik ve betik

`$(komut)` çıktıyı metne dönüştürür, `$((ifade))` tam sayı
aritmetiği yapar. İkame içindeki çalışma dizini ve kabuk
değişkenleri dış oturumdan ayrıdır. İkame çıktısının sonundaki
satır sonları ayıklanır.

<!-- dalga27-kapi: tests/drivers/dalga27_kabuk.py -->
```text
echo $(pwd)
echo $(echo $((2+3*4)))
```

Betikte `islev` kendi konumsal argümanlarını kullanır.
`yerel` ile tanımlanan ad işlev bitince kaybolur.

<!-- dalga27-kapi: tests/drivers/dalga27_kabuk.py -->
```text
islev selam {
 yerel A=ic
 echo $A-$1
}
```

`&&` önceki komut başarılı olduğunda, `||` başarısız
olduğunda sıradaki komutu yürütür. Zincir soldan sağa
işlenir. Betikteki `<<SON` komuta satırları olduğu gibi
verir. Bitiş etiketi tek başına kendi satırına yazılır.

<!-- dalga27-kapi: tests/drivers/dalga27_kabuk.py -->
```text
echo bas && echo son
cat /ev/yok && echo hata || echo yedek
```

<!-- dalga27-kapi: tests/drivers/dalga27_kabuk.py -->
```text
kedi <<SON
ilk
  iki && uc
$AD
SON
```

### Düzenli ifade ve düzenleyici

`bul -E` ve `bul --regex` düzenli ifade kabul eder ve satır
numaralarını yazdırır. `-i` harfe duyarsız düz metin kipidir.
Eşleşme yoksa çıkış kodu 1, geçersiz desen veya seçenek için 2'dir.

<!-- dalga27-kapi: tests/qemu/program15_kahin.py -->
```text
baslat bul -E ^ağa.$ desen.txt
```

x86 düzenleyicide Ctrl+L satır numaralarını açıp kapatır.
Numaraları başlangıçta görmek için `duzenle --satir <dosya>` kullanın.
Esc ile komut satırını açıp `n 12` veya `12` girerek 12. satıra
gidin. Bulunmayan satırda imleç yerinde kalır.

Düzenleyici `.kem` ve `.ks` dosyalarında anahtar sözcükleri, sayıları,
metinleri ve yorumları ayrı renklerle gösterir. Kabuk betiğinde
değişken başvuruları da renklidir. Düz metin tek renkte kalır.

<!-- dalga32-kapi: tests/qemu/dalga32_renk_kahin.py -->
```text
duzenle /ev/veri/renk.kem
duzenle /ev/veri/renk.ks
```

### Ağ ve açılış

TCP yankı sunucusu 9001 numaralı konuk portunu dinler.
Aşağıdaki kip 32 eşe kadar eşzamanlı hizmet verir.
`ag istatistik` fiziksel arayüz ve yerel döngü için alınan ve
gönderilen paketleri, baytları ve hataları gösterir.

<!-- dalga27-kapi: tests/qemu/dalga27_tcp32_kahin.py -->
```text
ag tcp dinle 32
```

<!-- dalga27-kapi: tests/qemu/dalga27_istatistik_kahin.py -->
```text
ag istatistik
```

Birbirine doğrudan bağlı iki konuğun ilkinde dinleme komutunu,
ikincisinde gönderme komutunu çalıştırın. Mesaj alınınca
dinleyen konuk aynı oturumda yanıt verir.

<!-- dalga27-kapi: tests/qemu/dalga27_sohbet_kahin.py -->
```text
sohbet dinle 9171 192.0.2.2 9172 iki taraftan
sohbet gonder 9172 192.0.2.1 9171 ilk mesaj
```

ARM virtio-blk sürücüsü yazma özelliğini aygıtla uzlaşır.
FAT32 değişiklikleri aşama aşama diske yazılır ve flush
özelliği sunuluyorsa her aşamada diske eşitlenir.
Salt okunur aygıttaki yazma isteği hata döndürür.

x86 UEFI başlangıcında GOP çubuğu ACPI, PCI, USB ve disk
aşamalarını gösterir. Ölümcül açılış hatasında son aşama
kırmızı işaretlenir ve hata mesajı ekranda kalır.

ARM seri kabuğunda `ping` sayıyı, aralığı ve zaman aşımını
kabul eder. İlk fiziksel ağ komutu DHCP ile bağlantıyı hazırlar.
`indir` her URL ve dosya çifti için en çok 64 KiB HTTP gövdesini
FAT32'ye yazar. Sabit uzunluk, parçalı gövde ve beş yönlendirme
desteklenir. Başarısız yanıt hedef dosyayı açmaz.


## Dalga 28 örnekleri

### ext2 yazma ve ARM okuma

x86 üzerinde `ext2-rw` mevcut temiz bölümü yazılabilir açar.
Salt okunur `ext2` bağlama kipi x86 ve ARM'da kullanılabilir.
ext2 yol adları harfe duyarlıdır. Dosya veya inode alanı
tükendiğinde yazma hata döndürür. x86 `fsck /mnt/ad`
ext2 blok ve inode sayaçlarını salt okunur denetler.

<!-- dalga28-kapi: tests/drivers/fs/ext2_yaz_kahin.py -->
```text
bagla ext2-rw sata0p1 /mnt/veri
yaz /mnt/veri/yeni.txt yeni-dosya
yaz /mnt/veri/alt/eski.txt kisa
cat /mnt/veri/alt/eski.txt
```

`bag -s` x86_64 ve ARM64'te yazılabilir ext2 bölümünde sembolik bağ oluşturur.
`okubag` bağın sakladığı yolu gösterir. `cat` yolu izler. Göreli hedef
bağın dizinine, `/` ile başlayan hedef aynı ext2 bölümünün köküne göre
çözülür. 16 bağdan sonra çözüm `ELOOP` ile durur.

<!-- dalga35-kapi: tests/qemu/dalga35_bag_kahin.py -->
```text
bagla ext2-rw sata0p1 /mnt/veri
cd /mnt/veri
bag -s alt/veri.txt kisa
okubag kisa
cat kisa
```

ARM örneğinde üçüncü virtio bölümü açılır ve göreli sembolik
bağlantı izlenir.

<!-- dalga28-kapi: tests/qemu/dalga28_arm_ext2_kahin.py -->
```text
bagla ext2 virtio0p3 /mnt/veri
ls /mnt/veri/alt
cat /mnt/veri/goreli
```

### İşler, betik ve ortam

`on` işi ön plana alır. `Ctrl+Z` kabuk istemini geri verir.
`arka` durdurulan işi sürdürür. Arka planda tamamlanan iş
durum ve çıkış kodunu bildirir. Numarayı `isler` çıktısından alın.
x86 süreç yuvası yeniden kullanıldığında `isler` son 16 tamamlanan
işi saklar. `on N` saklanan çıkış kodunu `$?` içine alır ve kaydı
kaldırır.

<!-- dalga28-kapi: tests/qemu/is_kahin.py -->
```text
on 2
isler
arka 2
```

İş 1 duraklatıldığında `isler` durumunu gösterir. `arka` aynı
işi yürütür, `on` kabuğun girişini yeniden işe bağlar.

<!-- dalga35-kapi: tests/qemu/dalga35_is_kahin.py -->
```text
isler
arka 1
on 1
```

`bekle %N` arka plan işinin çıkış kodunu `$?` içine koyar. ARM
seri kabuğu işin tamponlanan çıktısını da gösterir. İş numarasını
`isler` çıktısından alın. Aşağıdaki örnekte ilk arka plan komutu
`%1` numarasını alır.

<!-- dalga35-kapi: tests/qemu/dalga35_arm_parite_kahin.py -->
```text
echo is-hazir &
bekle %1
echo $?
```

Betikte `için` listedeki her değeri sırayla değişkene bağlar.
`koşul -f` normal dosya, `koşul -d` dizin denetler. `=` ve
`!=` metinleri, `-eq`, `-ne`, `-lt`, `-le`, `-gt`, `-ge`
işaretli 64 bit sayıları karşılaştırır.

<!-- dalga28-kapi: tests/qemu/dalga28_betik_kahin.py -->
```text
ayarla D=bir
için x içinde a b c {
    echo $x
    için y içinde $D iki { echo $x-$y }
}
```

`dışa`, çocuk süreçlerin ortamına geçecek değişkeni tanımlar.
`ortam` geçerli oturumdaki değişkenleri gösterir.

<!-- dalga28-kapi: tests/qemu/dalga28_ortam_kahin.py -->
```text
dışa AD=Ağaç İş
disa BOS=
ortam
```

### Arşiv

`arsiv liste` ve `arsiv ac` USTAR ve gzip sıkıştırılmış USTAR
okur. Çıkarma çalışma dizinine yapılır. `arsiv olustur`
seçilen dosya ve dizinlerden sıkıştırmasız bir USTAR yazar.
`gzip_ac` tek gzip üyesinin boyunu ve CRC32 değerini denetler.

<!-- dalga28-kapi: tests/qemu/dalga28_targz_kahin.py -->
```text
cd /diskler/usb0p2/notlar
arsiv liste /diskler/usb0p2/bin/ornek.tar.gz
arsiv ac /diskler/usb0p2/bin/ornek.tar.gz
arsiv olustur sonuc.tar alt metin.txt
```

### Yerel ağ

`saat esitle` geçerli DHCP kirasındaki NTP adresini kullanır.
`saat esitle <ipv4>` bir adres seçer. Başarılı yanıt sapmayı
gösterir ve RTC'yi günceller. `ag baglantilar` TCP ve UDP
için yerel adres, uzak adres, durum ve kuyruk bilgisi verir.

<!-- dalga28-kapi: tests/qemu/ag_ntp_kahin.py -->
```text
saat esitle
```

<!-- dalga28-kapi: tests/qemu/ag_arac_es.py -->
```text
ag baglantilar
```

`sunucu http` hizmet dizininin kökündeki dosyalara HTTP PUT
kabul eder. Yerel kapı `curl -T` ile yeni dosya için 201 ve
mevcut dosya için 204 alır. Üst sınır 256 KiB'dir. Eksik
gövde 400 döndürür ve önceki dosya korunur.

<!-- dalga28-kapi: tests/qemu/ag_http_kahin.py -->
```text
sunucu 9131 /diskler/usb0p2/bin
```

ARM `top` bir ölçüm penceresinde arka plan işlerinin CPU
payını, bekleyen çıktı baytını ve durumunu gösterir.
ARM `ag istatistik` geri döngü ve varsa virtio arayüzünün
paket, bayt ve hata sayaçlarını gösterir.

### Sayfalayıcı ve CSV

`daha` dosyayı 20 satırlık sayfalara böler. Boşluk ve Enter
ileri, `b` geri gider. `/` ile metni yazıp Enter'a basın,
`n` ile sonraki eşleşmeye geçin. `q` uygulamayı kapatır.

<!-- dalga28-kapi: tests/qemu/dalga28_daha_kahin.py -->
```text
cd /diskler/usb0p2/bin
calistir daha.elf gunluk.txt
```

`tablo` CSV sütunlarını hizalar. `--sirala N` başlığı yerinde
tutar ve satırları N'inci sütunun metnine göre artan sıralar.
Sütun numarası 1'den başlar. Eşit anahtarlı satırlar giriş
sırasını korur.

<!-- dalga28-kapi: tests/qemu/dalga28_tablo_kahin.py -->
```text
cd /diskler/usb0p2/bin
calistir tablo.elf veri.csv --sirala 2
```

## Dalga 29 örnekleri

### Yerel IPv6

`ag adres`, yapılandırılmış IPv4 adresi ile EUI-64 bağlantı-yerel
IPv6 adresini gösterir. Geçerli bir Router Advertisement geldikten
ve DAD tamamlandıktan sonra SLAAC adresi de listelenir. Bu örneklerin
IPv6 adresi QEMU'daki Python eşine aittir. Yerel IPv6 HTTP adresi
köşeli parantez gerektirir.

<!-- dalga29-kapi: tests/qemu/dalga29_ipv6_kahin.py -->
```text
ag adres
ping6 fe80::51:59ff:fe17:1
ag yanki
indir http://[fe80::51:59ff:fe17:1]:8123/veri v6.txt
```

<!-- dalga29-kapi: tests/qemu/dalga29_dns6_kahin.py -->
```text
cozumle6 kemgu.test fe80::51:59ff:fe17:1
```

### ZIP komutları

`zip` x86_64 ve ARM64 üzerinde dosyaları bir ZIP arşivine kaydeder.
`unzip` depolanan veya deflate ile sıkıştırılan üyeleri geçerli
dizine çıkarır. Dosyaları yazmadan önce tüm üyelerin CRC-32
değeri kontrol edilir.

<!-- dalga35-kapi: tests/qemu/dalga35_zip_kahin.py -->
```text
zip /ev/yerel.zip /ev/veri/tek.txt /ev/veri/bos.bin
mkdir /ev/acilan
cd /ev/acilan
unzip /ev/veri/girdi.zip
unzip /ev/yerel.zip
```

`zip --deflate` arşivi sabit Huffman ile sıkıştırır. Çalışma
dizini `/ev/acilan` iken arşivi açarak dosyayı oraya çıkarın.

<!-- dalga35-kapi: tests/qemu/dalga35_zip_kahin.py -->
```text
zip --deflate /ev/sikisan.zip /ev/veri/tekrar.txt
unzip /ev/sikisan.zip
```

### Dosya ve metin araçları

Örnek dosyalar kâhin imajının `veri` dizinindedir. `sirala -n`
sayısal sıralama, `-r` ters sıra, `-k` boşlukla ayrılan anahtar
alanını seçer. `-t` ile boşluk yerine tek baytlık bir ayıraç
kullanın. Yan yana iki ayıraç boş alan oluşturur. `fark` üç bağlam
satırlı birleşik çıktı verir.
`ara -i` ASCII harf büyüklüğünü yok sayar, `-n` satır numarası
ekler, `-v` desene uymayan satırları seçer.

<!-- dalga29-kapi: tests/qemu/dalga29_arac_kahin.py -->
```text
sirala -n -r -k 2,2 sayi.txt
tekil -c yigin.txt
say -lwc sayi.txt
bas -n 2 yazi.txt
son -n 2 yazi.txt
kes -d : -f 2,4- kes.txt
cevir a-z A-Z < yazi.txt
fark ilk.txt ikinci.txt
ara -niv alpha ara.txt
```

<!-- dalga35-kapi: tests/qemu/dalga35_bul_kahin.py -->
```text
sirala -k 2 -t : /mnt/agac/alan.txt
```

`tee` girdiyi ekrana veya boruya iletir ve aynı baytları verilen
dosyalara yazar. `-a` mevcut dosyanın sonuna ekler. `herbiri -n`
standart girdiden okunan sözcükleri gruplar ve her grubu bir ELF
çağrısına argüman olarak verir. `sirala -u` eşit anahtarlardan ilk
satırı korur. `tekil -d` bitişik tekrarların her grubunu bir kez yazar.

<!-- dalga34-kapi: tests/qemu/dalga34_metin_kahin.py -->
```text
tee /diskler/usb0p2/bir.bin < /ev/veri/ham.bin > /diskler/usb0p2/iki.bin
herbiri -n 2 echo < /ev/veri/soz.txt > /diskler/usb0p2/grup.txt
sirala -u < /ev/veri/metin.txt > /diskler/usb0p2/sirali.txt
tekil -d < /ev/veri/metin.txt > /diskler/usb0p2/cift.txt
```

`degistir` düzenli ifade ile satır içi değiştirme yapar.
`s/desen/yeni/` ilk eşleşmeyi, sondaki `g` ise bütün eşleşmeleri
değiştirir. Örneğin `2,3s/a/b/g` yalnız ikinci ve üçüncü satıra
uygulanır. `&` eşleşen metni yazar. İfadeyi kabuk genişletmesinden
korumak için tek satırlık bir dosyaya yazıp `-f` ile verin.

<!-- dalga34-kapi: tests/qemu/dalga34_ifade_kahin.py -->
```text
degistir -f /ev/veri/ifade1.txt < /ev/veri/girdi.txt
```

Yedek metinde `\1` ... `\9` yakalama gruplarıdır.
Örnekteki ifade dosyası `s/([a-z]+)([0-9]+)/\2:\1/g`
ile harf ve rakam gruplarının yerini değiştirir.

<!-- dalga34-kapi: tests/qemu/dalga34_ifade_kahin.py -->
```text
degistir -f /ev/veri/grup1.txt < /ev/veri/girdi.txt
```

`alanla` tek alanı yazdırır veya bir sütunu toplar. İfade dosyasına
`{print $2}` ya da `{t += $2} END {print t}` yazın. Varsayılan
ayırıcı boşluk ve sekmedir. `-F :` iki nokta üst üste ile ayrılmış
alanları seçer. Toplamda en çok altı ondalık basamak tutulur.

<!-- dalga34-kapi: tests/qemu/dalga34_ifade_kahin.py -->
```text
alanla -F : -f /ev/veri/ifade3.txt < /ev/veri/csv.txt
```

İki dizin ağacını karşılaştırmak için `-r` kullanılır. Tek
taraftaki adlar ve dosya/dizin tür farkları ayrı satırlarda görünür.

<!-- dalga29-kapi: tests/qemu/dalga29_fark_r_kahin.py -->
```text
fark -r sol sag > /diskler/usb0p2/agac.txt
```

### Çalma ve ekran

AC97 veya Intel HDA bağlı x86 QEMU konuğunda `ses dene` bir sınama tonu çalar.
`cal`, FAT32 veya ext2'den en fazla 2 MiB, 8 veya 16 bit mono veya
stereo PCM WAV alır. Son sayı isteğe bağlı ses düzeyidir. HDA 44,1 ve 48 kHz
dosyaları çalar. AC97 değişken örnekleme hızlarını da destekler.

Intel HDA için `ses seviye 60` ile oturumun çalma düzeyini seçin.
Başlangıç değeri 60, sessiz düzey 0, tam düzey 100'dür.
`ses ton 1000 500` yarım saniye sürer. Aralık 20–10000 Hz ve 10–5000 ms.
`ses cal /diskler/usb0p2/veri/ses.wav` 16 bit mono veya stereo PCM,
44,1 veya 48 kHz, en fazla 2 MiB ve 524288 çerçeve kabul eder.
Çalma sırasında seri konsol yalnız `ses dur` satırını ve Ctrl-C'yi işler.
Başka bir komut girmeden önce KABUK_HAZIR satırını bekleyin.
`ses rapor` son akışın LPIB konumunu, IOC sayısını, pin ve EAPD bilgisini gösterir.

Masaüstünde Dosyalar'da bir WAV seçip Enter'a basın veya çift tıklayın.
Görev çubuğundaki güç simgesinin hemen sağındaki ses çubuklarını tıklayarak
düzeyi seçin. Tekerlek düzeyi onar puan değiştirir. Sağ tık sessize alır veya
önceki düzeyi geri getirir. Orta tık bildirim sesini açıp kapatır. Kurulu
oturum ayarları `/ayarlar/ses` dosyasına kaydedilir. `cal`, son sayı
verilmediğinde kaydedilmiş düzeyi kullanır.

<!-- dalga29-kapi: tests/qemu/dalga29_ses_kahin.py -->
```text
ses dene
```

<!-- dalga29-kapi: tests/qemu/dalga29_wav_cal_kahin.py -->
```text
bagla ext2 nvme0p1 /mnt/ses
cal /mnt/ses/iyi.wav 75
```

`ciz` çizgi, dikdörtgen, daire ve metni gösterir. USB fare bağlıysa imleç çizim alanında hareket eder.
`goster` 24 veya 32 bit BMP ile RGB, gri tonlamalı ve paletli PNG açar.
x86_64 üzerinde GIF87a ve GIF89a dosyalarının ilk karesini ve 8 bit temel
JPEG dosyalarını da gösterir. JPEG renk alt örneklemesi 4:2:0 ve 4:4:4
olabilir. Görüntü ekrana sığdırılır.
RGB ve gri tonlamalı PNG'de 8 veya 16 bit örnekler, isteğe bağlı
alfa ve saydamlık anahtarı desteklenir. Paletli PNG 1, 2, 4 ve
8 bit indeks alır. Görüntü 16 bit örneğin üst baytını kullanır.
BMP'yi oklarla kaydırabilir, Q ile çıkabilirsiniz.

x86_64 üzerinde `goster --pencere` PNG, GIF ve JPEG görüntüsünü
bir GOP penceresine açar. Sağ alt köşeden boyutu değiştirin.
Görüntü oranını korur ve her çıktı pikseli için en yakın kaynak
pikseli kullanır. Esc, Q veya pencerenin kapatma düğmesiyle çıkın.

<!-- dalga35-kapi: tests/qemu/dalga35_resim_kahin.py -->
```text
goster --pencere /ev/veri/renk.png
goster --pencere /ev/veri/gecis.gif
goster --pencere /ev/veri/renk420.jpg
```

<!-- dalga29-kapi: tests/qemu/dalga29_ciz_kahin.py -->
```text
baslat ciz
```

<!-- dalga29-kapi: tests/qemu/dalga29_bmp_kahin.py -->
```text
baslat goster /diskler/usb0p2/veri/yirmi4.bmp
```

<!-- dalga31-kapi: tests/qemu/dalga31_png_kahin.py -->
```text
goster /ev/veri/renk.png
goster /ev/veri/palet4.png
goster /ev/veri/rgba16.png
```

ARM RAMFB üzerinde `goster` PNG görüntüsünü ekrana sığdırır.
Seri terminalde Q veya Esc kabuğa döner. Dosya okuma izinleri
gösterim için de geçerlidir.

<!-- dalga32-kapi: tests/qemu/dalga32_arm_medya_kahin.py -->
```text
goster /ev/GORUNTU/A.PNG
```

### Resim küçültme, kırpma ve döndürme

`resim kucult` hedef genişlik ve yükseklik için en yakın pikseli
seçer. `resim kirp` sol üst köşeden başlayan bir bölgeyi kopyalar.
Hedef uzantısı çıktı türünü belirler. PNG saydamlığı saklar.
BMP saydam pikselleri siyah zemin üzerine birleştirir.

<!-- dalga31-kapi: tests/qemu/dalga31_resim_kahin.py -->
```text
cd /ev/veri
resim kucult 19 12 alfa.png kucuk.bmp
resim kirp 3 4 9 7 alfa.png kesit.png
```

`resim dondur` görüntüyü 90, 180 veya 270 derece saat yönünde
döndürür. `resim aynala` varsayılan olarak sağla solu değiştirir.
`dikey` seçeneği üstle altı değiştirir.

<!-- dalga32-kapi: tests/qemu/dalga32_resim_kahin.py -->
```text
resim dondur 90 alfa.png d90.png
resim dondur 180 alfa.png d180.png
resim dondur 270 alfa.png d270.png
resim aynala alfa.png ay.png
resim aynala dikey alfa.png ad.bmp
```

### ext3 günlüğü

`bagla ext3`, x86 ve ARM’da klasik iç JBD günlüğündeki kesinleşmiş işlemleri
bellekte uygulayarak salt okunur bir görünüm açar. Günlükteki geri
çekmeler uygulanır ve tamamlanmamış son işlem atılır. Disk ve günlük
baytları korunur. Harici, sağlama toplamlı ve 64 bit günlükler bu
yoldan açılamaz.

<!-- dalga32-kapi: tests/qemu/dalga32_ext3_kahin.py -->
```text
bagla ext3 nvme0p1 /mnt/gunluk
cat /mnt/gunluk/yeni.txt
```

Temiz bir iç JBD günlüğü olan x86 veya ARM bölümü `bagla ext3-meta` ile
bağlanabilir. Bu kip `kip` ve `sahiplik` için inode değişikliklerini
günlüğe yazar. Dosya verileri ve dizin işlemleri salt okunurdur.

<!-- dalga32-kapi: tests/qemu/dalga32_ext3_meta_kahin.py -->
```text
bagla ext3-meta nvme0p1 /mnt/meta
kip 640 /mnt/meta/dosya.txt
sahiplik 1000:42 /mnt/meta/dosya.txt
```

ARM örneğinde üçüncü virtio bölümü salt okunur oynatılır. Beşinci
bölümde temiz günlüğe kip ve sahiplik değişiklikleri yazılır.

<!-- dalga33-kapi: tests/qemu/dalga33_arm_fs_kahin.py -->
```text
bagla ext3 virtio0p3 /mnt/gunluk
cat /mnt/gunluk/yeni.txt
bagla ext3-meta virtio0p5 /mnt/meta
kip 640 /mnt/meta/dosya.txt
sahiplik 1000:42 /mnt/meta/dosya.txt
```

ARM EL0 dosya kilitleri aynı inode’a ulaşan farklı adları birleştirir.
Paylaşılan kilitler birlikte alınabilir. Özel kilitle çakışan istek
`-11` döner. Dosya kapanınca veya süreç bitince kilit bırakılır. ARM EL0
işlem grubunda kullanıcı sinyali, sonlandırma, durdurma ve sürdürme
desteklenir. Kaydedilmiş işleyiciden dönüş kullanıcı yazmaçlarını
geri yükler. Sinyal, bekleyen `bekle_coklu` çağrısını kesebilir.

### QEMU paylaşılan klasörü

x86 UEFI konuğuna ayrı bir konak klasörü paylaşmak için QEMU'yu
`-virtfs local,path=/yol/klasor,mount_tag=k33,security_model=none,readonly=on`
ile başlatın. Kök kullanıcı paylaşımı `/paylasim` altında bağlar. Paylaşım
9P2000.L üzerinden okunur. `cd` ile paylaşılan dizine geçilebilir.
`bagla 9p-ayir /paylasim` bağlantıyı kapatır.

<!-- dalga33-kapi: tests/qemu/dalga33_9p_kahin.py -->
```text
bagla 9p k33 /paylasim
ls /paylasim
cat /paylasim/alt/ornek.txt
bagla 9p-ayir /paylasim
```

Konak paylaşımı `readonly=on` olmadan açıldığında `yaz` dosya oluşturur
veya içeriğini değiştirir. `mv` aynı paylaşım içinde dosyayı yeniden
adlandırır ve `sil` dosyayı kaldırır. Örnekte `k33rw` etiketli ayrı bir
konak klasöründe `alt` dizini bulunur.

<!-- dalga33-kapi: tests/qemu/dalga33_9p_kahin.py -->
```text
bagla 9p k33rw /paylasim
yaz /paylasim/yeni.txt ilk deger
mv /paylasim/yeni.txt /paylasim/alt/tasinan.txt
sil /paylasim/alt/tasinan.txt
```

`stat` bir 9P yolunun sekizlik erişim kipini, konak UID ve GID değerlerini,
bayt boyunu ve üç zaman damgasını gösterir. Damgalar erişim, içerik
değişikliği ve nitelik değişikliği sırasındadır. Her damga Unix saniyesi ve
nanosaniye olarak yazılır. Yazılabilir paylaşımda `kip` erişim izinlerini,
`dokun` yalnız içerik değişikliği zamanını günceller.

<!-- dalga33-kapi: tests/qemu/dalga33_9p_kahin.py -->
```text
stat /paylasim/alt/tasinan.txt
kip 640 /paylasim/alt/tasinan.txt
dokun 1700000123 /paylasim/alt/tasinan.txt
```

ARM QEMU konuğunda `-fsdev local,id=ortak,path=/yol/klasor,security_model=none`
ile `-device virtio-9p-device,fsdev=ortak,mount_tag=ortak` seçeneklerini kullanın.
MMIO v2 için `-global virtio-mmio.force-legacy=false` gerekir.

<!-- dalga33-kapi: tests/qemu/dalga33_arm_io_kahin.py -->
```text
bagla 9p ortak /paylasim
ls /paylasim
cd /paylasim/alt
cat kayit.txt
ayir /paylasim
```

ARM EL0 `bekle_coklu`, x86 ile aynı FD, istek maskesi ve sonuç
maskesi düzenini kullanır. Boru, PL011 girişi ve 127.0.0.1 UDP
soketleri aynı çağrıda beklenebilir. ARM UDP kuyruğu en çok dört
datagram tutar. Bir datagram en fazla 1000 bayt taşır.

### Dosya yöneticisi penceresi

`baslat dosyalar --pencere` geçerli dizini açar. Komutun sonuna
bir yol ekleyerek başlangıç dizinini seçin. Dizine çift tıklayınca
içine girilir. Metin dosyası düzenleyicide açılır. PNG, GIF ve JPEG
resimleri görüntüleyici penceresinde, BMP ekrana sığdırılarak açılır. Dosya penceresine dönmek için
düzenleyiciden Ctrl+Q, görüntüleyiciden Esc ile çıkın.

Bir girdiyi seçip Delete tuşuna basın. E silmeyi onaylar,
H veya Esc iptal eder. Pencereyi başlığından taşıyabilir ve sağ
alt köşesinden boyutlandırabilirsiniz.

Dosya satırında sol düğmeyi basılı tutup bir dizin satırında
bırakarak dosyayı o dizine taşıyın. Aynı adlı hedef varsa durum
satırı `Hedef zaten var` bildirir. Pencere dışına bırakmak işlemi iptal eder.

<!-- dalga35-kapi: tests/qemu/dalga35_gezgin_kahin.py -->
```text
baslat dosyalar --pencere /ev/masa
```

### Masaüstü

KEMGU düğmesi uygulama menüsünü açar. Görev çubuğu açık uygulamalar,
saat, ağ bağlantısı, disk ve bellek durumunu gösterir. Seri kabuktaki
komutlar grafik oturumdan bağımsız çalışır.

Kurulu x86 masaüstü kapanırken açık pencerelerin türünü, konumunu,
boyutunu, bağlı oldukları sanal masaüstünü, etkin masaüstünü ve terminal dizinlerini `/ayarlar/masa.dat` içine kaydeder.
Masaüstü yeniden açıldığında pencereler geri gelir. Eksik ya da bozuk
kayıtta varsayılan terminal açılır. `dalga43-oturum` kapısı pencereyi
taşıyıp boyutlandırdıktan sonra kaydı ve yeniden açılışı doğrular.

| Girdi | İşlev | QEMU kapısı |
| --- | --- | --- |
| Alt+F1, oklar, Enter | Uygulama menüsünü açar ve uygulamayı seçer | `dalga42-menu` |
| Super | Tek başına basıp bırakınca masaüstü aramasını açar. Uygulama, ayar veya dosya adı yazın. | `dalga52-arama` |
| Super+F1 | Masaüstü Yardım penceresini açar. Oklar ve PgUp/PgDn metni kaydırır. Esc pencereyi kapatır. | `dalga45-masa-yardim` |
| Alt+Tab | Etkin masaüstündeki pencerelerin küçük önizlemelerini açar. Alt basılıyken Tab ile sıradaki uygulamaya geçer. | `dalga45-pencere-gecisi` |
| Alt+F4 | Odaktaki pencereyi kapatır. | `dalga45-pencere-gecisi` |
| Super+D | Etkin masaüstündeki pencereleri küçültür. Görev çubuğundan veya Alt+Tab ile geri açabilirsiniz. | `dalga45-pencere-gecisi` |
| Super+L | Masaüstünü kilitler. Aynı hesabın parolasıyla açık pencerelere dönülür. | `dalga49-giris` |
| Kilit ekranında F2 | Yerel giriş ekranına döner. Önceki masaüstü bekler ve çalışan işler UID değerlerini korur. | `dalga50-oturum` |
| Ctrl+Alt+Ok | Dört sanal masaüstü arasında geçer. Sol/Yukarı önceki, Sağ/Aşağı sonraki masayı açar. | `dalga45-sanal-masa` |
| Ctrl+Alt+Shift+Ok | Odaktaki pencereyi önceki veya sonraki masaüstüne taşır. Etkin masaüstü görev çubuğundaki dört çizgide vurgulanır. | `dalga45-sanal-masa` |
| Başlığı çift tıklama | Büyütür veya önceki boyuta döner | `dalga42-islemler` |
| Başlıktaki çizgi, görev çubuğundaki düğme | Küçültür veya geri açar | `dalga42-cubuk` |
| Dosyalar'da F2, F5, F6 | Görünümü değiştirir, kopyalar ya da taşır | `dalga42-dosyalar` |
| USB dizininde F3 | USB diskini eşitleyip güvenle çıkarır | `dalga44-usb` |
| Dosyalar'da Delete, F7, F8, F9 | Çöpe taşır, çöpü açar, geri alır veya boşaltır | `dalga43-cop` |
| Düzenleyici'de F5 | Kayıtlı .kem dosyasını kemgu.elf ve ir.elf ile derleyip çalıştırır. Altta ilk altı çıktı satırını, çıkış kodunu, ayrılan belleği ve süreyi gösterir. Shift+F5 masaüstüne F5 ELF kısayolu ekler. Kaynakta hata varsa imleç ilk tanıya gider. --ornekler ile kurulan kesir.kem, lambda.kem, ulke.kem, yazi.kem ve zaman.kem dosyalarını açabilirsiniz. | `dalga55-f5` |
| Düzenleyici'de F7 | Kayıtlı `.kem` dosyasını `kemgu.elf --check` ile denetler. İlk altı tanıdan birine tıklayarak satır ve sütuna gidin. | `dalga52-denetle` |
| Düzenleyici'de Shift+F7 | Kayıtlı `.kem` için LLVM IR metnini satır sayısı ve işlev adlarıyla açar. | `dalga53-duzenle-ir` |
| Düzenleyici'de Ctrl+Shift+N | Yeni KEMGU dosyası şablonunu açar. | `dalga52-denetle` |
| Dosyalar'da ZIP veya TAR üzerinde Enter | Arşiv yöneticisini açar. Oklarla bir üye seçip Enter ile arşivin yanına çıkarın. | `dalga49-arsiv` |
| Dosyalar'da F11 | Seçili dosyayı ZIP'e yazar ve arşiv yöneticisinde açar. | `dalga49-zip-yaz` |
| Dosyalar'da Ctrl+F | Açık dizinde dosya aramasını başlatır. F2 ile ad ve içerik arasında geçiş yapılır. | `dalga49-arama` |
| Düzenle'de Ctrl+S | Belgeyi kaydeder | `dalga42-belgeler` |
| Ctrl+C, Ctrl+V | Terminal ve Düzenle arasında seçili metni aktarır | `dalga42-pano` |
| Super+V | Oturumda kopyalanan son 20 metni açar. Oklarla dolaşın, Enter ile panoya alın ve Ctrl+V ile yapıştırın. Esc panoyu değiştirmeden kapatır. | `dalga45-pano-gecmis` |
| Dosyalar'dan Düzenle'ye sürükleme | Metin dosyasını açar | `dalga42-surukle` |
| İlk açılış | F2 önceki adıma döner. Enter ilerler. Esc kurulumu kapatır. F3 yüksek karşıtlığı, F4 büyük yazıyı açıp kapatır. | `dalga53-ilk-acilis` |
| Ayarlar'da Ekran | Sol ve Sağ aday kipi seçer. Enter önizler. 15 saniyede Enter onaylar, Esc geri alır. | `dalga43-gop` |
| Ayarlar'da F2 ve F3 | İçerik yazısını büyütür ve yüksek karşıtlığı açar | `dalga42-erisim` |
| Ayarlar'da F1 | Ağ sekmesini açar. Ağ arayüzlerini gösterir ve DHCP veya sabit IPv4 ayarını uygular. | `dalga50-ag-ayar` |
| Ayarlar'da F12 | Yönetici açılış ESP'sinde NTP, ağ günlüğü ve sürücü kara listesini düzenler. | `dalga49-ayarlar` |
| Ayarlar'da F5, F6 | Parlaklığı ve boşta ekranın kapanma süresini değiştirir | `dalga44-ekran` |
| Ayarlar'da F11 | Otomatik temayı açar veya kapatır. Yerel saat 07:00–19:00 arasında açık, akşam 19:00'dan itibaren koyu tema uygulanır. | `dalga45-otomatik-tema` |
| Super+Ok | Odaktaki pencereyi ilgili yarıya döşer. Yatay ve dikey okları art arda kullanmak pencereyi çeyreğe döşer. | `dalga45-doseme` |
| Başlığı kenara veya köşeye sürükleme | Bırakınca yarıya veya çeyreğe döşer. Başlığı içeri çekince pencere önceki boyutuna döner. | `dalga45-doseme` |
| Masaüstü simgesini sürükleme | Simgeyi bırakırken boş ızgara hücresine hizalar. Esc sürüklemeyi iptal eder. | `dalga45-simge-dose` |
| Görev çubuğundaki saate sol tıklama | Aylık takvimi açar veya kapatır. | `dalga45-takvim-not` |
| Görev çubuğundaki saate sağ tıklama | Dijital ve analog Saat penceresini açar. | `dalga45-saat-alarm` |
| Saat'te F2/F3 | Kronometreyi başlatır veya duraklatır, F3 sıfırlar. | `dalga45-saat-alarm` |
| Saat'te F4/F5/F6 | F4 ile dakika ve saniyeyi girip Enter'a basın. F5 geri sayımı başlatır veya duraklatır, F6 sıfırlar. | `dalga45-saat-alarm` |
| Saat'te F7/F8 | F7 ile saat ve dakikayı girip Enter'a basın. Alarm bir kez çalar. F8 alarmı iptal eder. | `dalga45-saat-alarm` |
| Ctrl+Alt+M | Müzik penceresini açar. Oklarla bir WAV dosyası seçin. Ctrl+L ile başka bir klasör açabilirsiniz. | `dalga45-muzik` |
| Müzik'te Enter, Boşluk, N, + ve - | Enter seçili parçayı çalar. Boşluk duraklatır veya sürdürür, N sonraki parçaya geçer, + ve - ses düzeyini değiştirir. | `dalga45-muzik` |
| Takvim'de Ok, PgUp/PgDn, Home | Gün, ay ve bugün arasında gezinir. Bir günü fareyle de seçebilirsiniz. | `dalga45-takvim-not` |
| Takvim'de Enter ve Esc | Enter seçili güne not eklemeyi başlatır ve kaydeder. Esc girişi iptal eder. Notlar `/ev/takvim` altında tarih başına bir dosyaya eklenir. | `dalga45-takvim-not` |
| Hesap makinesinde Enter | İfadeyi değerlendirir | `dalga42-uygulamalar` |
| Hesap makinesinde F2 | Temel ve bilimsel kip arasında geçer. Yukarı/Aşağı son 16 ifadeyi geri çağırır. PgUp/PgDn sonuçları kaydırır. | `dalga45-bilimsel-hesap` |
| PrintScreen / Alt+PrintScreen | Tam ekranı veya etkin pencereyi `/ev/Resimler` altında PNG olarak kaydeder. | `dalga45-goruntu-alma` |
| Shift+PrintScreen | Sol düğmeyle bir alan seçin ve bırakın. Esc seçimi iptal eder. | `dalga45-goruntu-alma` |
| Esc | Grafik kabuğa döner | `dalga42-odak` |

#### Türkçe klavye düzenleri

Türkçe Q ve Türkçe F düzenleri x86'da PS/2 ve USB, ARM64 QEMU'da virtio
klavyelerde çalışır.

AltGr ile `@ € ~ | { } [ ] \` yazabilirsiniz. Önce `^`, `¨` veya `´`
ölü tuşunu, ardından bir sesli harfi kullanarak harfe işareti ekleyin.
Caps Lock açıkken `i` harfi `İ`, `ı` harfi `I` olur.

Ctrl+Alt+Boşluk düzeni değiştirir. Etkin düzen ve Caps Lock ile Num Lock
işaretleri görev çubuğundadır. Ayarlarda F7 tekrar gecikmesini, F8 tekrar
hızını, F9 gri tonlu yazıyı ve F10 arayüz ölçeğini değiştirir.

#### Günlük uygulamalar

Takvim bugünü RTC saatinden alır. Aya ve güne oklarla geçin, Enter ile
tarih seçip not ekleyin. Görev çubuğundaki saate sağ tıklayarak kadranı,
kronometreyi, geri sayımı ve sesli alarmı açın.

Müzik çalar WAV klasörlerini açar ve çalarken diğer pencereleri
kullanabilirsiniz. Resim galerisi PNG ve JPEG dosyalarını açar. Ekran
görüntülerini galeride Ctrl+L ile `/ev/Resimler` dizinine giderek açın.
Pano geçmişinden daha eski bir metni seçip Ctrl+V ile yapıştırabilirsiniz.

Hesap makinesinde F2 bilimsel kipi açar. `kok(2)` karekökü,
`sin(30)` ve `cos(60)` derece cinsinden trigonometrik değeri,
`us(2,-3)` ise tam sayı kuvvetini hesaplar. Bilimsel kip en çok üç
ondalık basamak gösterir. Üs −31 ile 31 arasında olmalıdır.

Notlar'da `notlar listele --markdown` kayıtlı metinlerdeki başlıkları,
listeleri ve kalın vurguları terminalde biçimlendirir.

Okuyucu'da Ctrl+L ile HTTP veya HTTPS adresi yazıp Enter'a basın.
Ctrl+T yeni sekme açar, Ctrl+Tab sıradaki açık sekmeye geçer.
Ctrl+W sekmeyi kapatır. Sonuncuyu kapatırsanız boş bir sekme kalır.
En çok sekiz sekme açabilirsiniz. Her sekmenin gezinme geçmişi,
yakınlaştırması ve kaydırma konumu ayrıdır. Sekme değiştirmeden önce
yüklemenin tamamlanmasını bekleyin. Form alanları geçişte sıfırlanır.

Sunucu bir dosya eki gönderirse Okuyucu alınan bayt sayısını gösterir.
64 KiB sınırına kadar sıkıştırılmamış ekleri Enter ile /ev altına kaydedin.
Esc aktarımı veya kaydı iptal eder. Güvenli olmayan adlar indirme.bin olur.
Var olan bir dosyanın üzerine yazılmaz.

Okuyucu sesi kendiliğinden indirmez ve çalmaz. Ses indir bağlantısını
seçerseniz aynı indirme ve kayıt kuralları uygulanır. Sunucu bir ek adı
vermediğinde ses dosyasının adı ses.bin olur.

DNS, TCP, TLS ve HTTP hata sayfalarında F5 aynı adresi yeniden ister.
İstek GET kullanır. Gönderdiğiniz formun içeriği tekrarlanmaz.
Adresi değiştirmek için Ctrl+L kullanın.
Bağlantıyı tıklayın, Alt+Sol ile geri ve Alt+Sağ ile ileri gidin.
Yukarı ve Aşağı tuşları veya fare tekerleği sayfayı kaydırır.
Geniş sayfada Sol ve Sağ yatay kaydırır. Form alanındaysanız
önce Esc ile odaktan çıkın.
Sertifika doğrulanamazsa sayfa açılmaz. Okuyucu küçük HTML
belgelerini gösterir. Sınırlar 4 KiB, 96 açılı ayraç (`<`)
ve 512 bayt gömülü CSS. JavaScript çalışmaz.
Yukarı ve aşağı okları veya fare tekerleği önce görünür bir
kaydırma kutusunu, sınırda sayfayı kaydırır.

Formda bir alanı veya etiketini tıklayın. Tab ileri, Shift+Tab
geri gider. Metinde oklar, Home, End, Backspace ve Delete çalışır.
Boşluk işaretler, listede oklar seçer. Esc alanı bırakır.
Göndermek için gönder düğmesini tıklayın veya Enter kullanın.
Gönder düğmesi odaktayken Boşluk da çalışır. Çok satırlı alanda
Enter yeni satır açar. HTTPS sayfasından HTTP
adresine geçişte uyarıyı Enter ile onaylayın veya Esc ile iptal edin.
Parola yalnız HTTPS üzerinden POST ile gönderilebilir.

Ctrl+F ile metni arayın. Aynı metni tekrarlamak sonraki eşleşmeye
gider. İ ve i aynı kabul edilir, I ve ı ayrı bir çifttir. Bir
bağlantıdaki #id ilgili öğeye gider. Geri ve ileri sayfayı yeniden
yükler, doldurduğunuz alanları saklamaz.

Metni fareyle sürükleyerek veya Shift ve ok tuşlarıyla seçin.
Ctrl+C seçimi masaüstü panosuna kopyalar. İlk 1023 bayt içinde
kalan tam karakterler alınır.

Ctrl+S ile /ev altında kaydetmek için bir dosya adı yazın.
.txt görünür metni, .html sayfa kaynağını saklar. Var olan dosyanın
üzerine yazmak için Enter tuşuna basın. Esc veya tıklama iptal eder.

Ctrl+K odaktaki bağlantının adresini kopyalar. Ctrl+Enter bağlantıyı
geçmişe ekleyerek açar. Odak yoksa seçimdeki ilk bağlantı kullanılır.
Seçim de yoksa sayfadaki ilk bağlantı kullanılır.

Ctrl+= ile üç kata kadar büyütün, Ctrl+- ile küçültün. Ctrl+0
özgün boyuta döner. İlk görünen metin düğümü ekranda tutulur.

Ctrl+R okuma kipini açar veya kapatır. Gezinme, kenar ve alt bilgi
öğeleri gizlenir. Geçmişte her sayfa kendi kipini korur.

Tab ve Shift+Tab görünür bağlantılar ile alanlar arasında dolaşır.
Önce pozitif tabindex değerleri küçükten büyüğe, ardından sıfır
ve sıra belirtilmemiş öğeler gelir. Negatif değerler atlanır.
Mavi çerçeve odağı gösterir. Bağlantıyı Enter ile açın. Resim bağlantısının alternatif
metni durum satırında gösterilir. Esc odağı bırakır.

Ctrl+H son ziyaret edilen adresleri en yeniden başlayarak listeler.
F3 son arama eşleşmesini seçer. Ctrl+F seçili metni arama alanına
getirir. 256 baytı aşan bir seçimde arama alanı boş kalır.

Ayrıntı özetine tıklayın veya Tab ile özete gelip Enter ya da Boşluk
tuşuna basın. Aynı işlemi tekrarlayarak ayrıntıyı kapatabilirsiniz.

Okuyucu'da Ctrl+D geçerli adresi kaydeder. Ctrl+B yer imlerini,
Ctrl+H geçmişi açar. Oklarla seçip Enter ile gidin. Her liste
16 adres tutar. Bozuk liste üzerine yazılmaz.

Metin tarayıcıda Ctrl+L adresi seçer. Alt+Sol ve Alt+Sağ
sayfalar arasında gezinir. Ctrl+F sayfada metin arar. Ctrl+S
dosya adı sorar ve sayfanın HTML içeriğini `/ev` altında kaydeder.
Ctrl+D yer imi ekler. Ctrl+B yer imlerini, Ctrl+H ziyaret geçmişini açar.

Düzenle'de Ctrl+F metin arar. Ctrl+H arananı ve yeni metni ister.
1 tek eşleşmeyi, 2 tümünü değiştirir. Ctrl+I harfe duyarlılığı
değiştirir. Ctrl+G satıra gider ve Ctrl+L satır numaralarını gösterir.
Ctrl+Z geri alır, Ctrl+Y yineler. Ctrl+S belgeyi kaydeder.

Otomatik güvenli kip, art arda iki açılışta aynı sürücünün yarım
kaldığı tanı günlüğünde görülürse üçüncü açılışta devreye girer.
Masaüstü bir bildirim gösterir ve sorunlu sürücü o açılışta kapalı
kalır. Temiz kapanış sayacı sıfırlar.

Alt+F3 bildirim geçmişini açar. Oklar ve PgUp/PgDn listeyi kaydırır.
Home ve End listenin başına veya sonuna gider. Esc paneli kapatır.

#### Güvenli kiple açılış ve günlük

Otomatik güvenli kip bildirimi çıkarsa Sistem penceresindeki açılış
raporunu ve tanı ESP'sindeki `EFI/KEMGU/GUNLUK.TXT` dosyasını kontrol
edin. `SURUCU ZAMAN ASIMI` kaydı, bekçinin durdurduğu aygıtı belirtir.
UEFI menüsünde 2 ile güvenli kipi elle de seçebilirsiniz. Bu seçim
ağ ve ses gibi isteğe bağlı sürücüleri o açılışta kapatır.

İlk aşama kayıtları ESP bağlanıncaya kadar RAM'dedir. Açılış daha önce
takılırsa GOP'taki son aşamayı veya seri çıktıyı kaydedin. Sonraki
açılışta otomatik kipin çalışması, önceki iki aşamanın kalıcı günlükte
bulunmasına bağlıdır.

#### Grafik Ayarlar

KEMGU menüsünden **Ayarlar**'ı açın. Bir satıra tıklayın veya oklarla
seçip Enter'a basın. Bir alanı düzenlerken Enter değeri uygular ve Esc
düzenlemeyi iptal eder. F2 yazı ölçeğini, F3 yüksek karşıtlığı değiştirir.

- **Tema** satırı açık, koyu ve yüksek karşıtlık arasında geçiş yapar.
- **Duvar** alanına PNG veya JPEG dosyasının mutlak yolunu yazın. `-` düz
  zemini seçer. Alanı boş bırakmak varsayılan resmi geri getirir.
- **Klavye** satırı Türkçe Q, US ve Türkçe F düzenleri arasında geçiş yapar. Kurulu oturumda Ctrl+Alt+Boşluk aynı sırayı izler ve seçimi kaydeder. Görev çubuğu etkin düzeni gösterir. Düzenin yanındaki yeşil işaret Caps Lock, sarı işaret Num Lock açıkken görünür.
- **Tekrar** satırlarında F7 gecikmeyi, F8 saniyedeki tekrar sayısını değiştirir.
- Ayarlarda F9, 2× PSF yazıda gri tonlu kenar yumuşatmayı açar veya kapatır. F2 normal yazı ölçeğini değiştirir. F10 pencere, menü, görev çubuğu ve simgelerin arayüz ölçeğini %100, %150 ve %200 arasında değiştirir.
- **UTC farkı** alanı `UTC` veya `+03:00` biçiminde bir fark kabul eder.
- **Sabit IPv4 ayarla** alanına adres ve öneki, ağ geçidini ve DNS adresini
  boşlukla ayırarak yazın. Örnek değer `10.0.2.42/24 10.0.2.2 10.0.2.3`.
  **Ağ** satırına tıklayarak DHCP'ye dönün.
- **Ekran** satırına tıklayarak veya Enter'a basarak firmware'in
  bildirdiği `1024x768`, `1280x800` ve `1920x1080` kipleri arasında
  geçin. Desteklenen kipler pencerenin alt satırında görünür. QEMU BGA
  aygıtı geçişi açık oturumda uygular. Firmware kayıtlı kipi sonraki
  açılışta GOP üzerinden seçer. `dalga43-gop` üç kipi ve yeniden açılışı
  sınar.

Kurulu x86 sisteminde görünüm `/ayarlar/erisim` içinde, klavye, saat ve ağ
ayarları `/ayarlar/sistem.cfg` içinde saklanır. `dalga43-ayarlar` kapısı
değişiklikleri uygulama açıkken ve konuk yeniden açıldıktan sonra doğrular.

#### Pencereli masaüstü

x86 PXE açılışında masaüstü için imzalı RAM diski içinde
`/KEMGU/MASAUSTU.ELF` bulunmalıdır. Otomatik açılış için aynı dizinde
`MASA.CFG` dosyasına yalnız `ac` ve bir LF yazıp imajı imzalayın.
Ayar yoksa seri kabukta `masaustu ac` kullanın. Sonradan değişen
dosya reddedilir. Diskten açılışta önyükleme bölümü kullanılır.

İlk kareden sonra seri konsolda `MASAUSTU HAZIR` ve çözünürlük görünür.
Masaüstü ilk özetleri ister. Yönetici seri kabukta `ekran ozet` ile tekrar
isteyebilir. `EKRAN OZET` satırları bölge adını, sol üst köşeyi, genişliği,
yüksekliği ve satır sırasındaki RGB baytlarının SHA-256 özetini verir.
Saati dışarıda bırakmak için çubuğun ilk 80 sütunu kullanılır. Etkin
pencere varsa başlığın ve içeriğin sol üst bölümleri de ölçülür.

Kayıtlı girdi varsayılan olarak kapalıdır. Yalnız yerel seri kabukta
yönetici olarak, çalışan masaüstünde `masa kayit ac` yazın.
`masa tus <kod> <unicode> <durum> <degistirici>` ile bir tuş gönderin.
Durum 1 basar, 0 bırakır, 2 basıp bırakır. Örneğin `masa tus 30 97 2 0`
küçük a yazar. Değiştirici bitlerinde Shift 1, Ctrl 2, Alt 4 değerindedir.
`masa fare <x> <y> <dugme>` ekranla sınırlanan mutlak konuma gider.
Sol 1, sağ 2, orta 4, bırakma 0 değerindedir. Her komuttan sonra
`MASA KUYRUK` ve `MASA ISLENDI` satırlarını bekleyin. Dolu kuyruk
`HATA masa kuyruk dolu` döndürür. `masa kayit kapat` izni kaldırır.
Masaüstünü kapatmak veya kilitlemek de izni sıfırlar.

x86 ekranda `masaustu.elf` iki pencere açar. Bir pencereye tıklayarak
öne getirin. Başlık çubuğunu sürükleyerek pencereyi taşıyın ve sağ üstteki
kırmızı düğmeyle kapatın. Sağ alt köşedeki iki çizgiyi sürükleyerek
pencereyi boyutlandırın. Pencere bu hareket sırasında öne gelir ve
masaüstü sınırları içinde kalır. Fareyi bırakırken yapılan son hareket
da pencerenin boyutuna yansır. `Esc` kabuğa döner.
Alt görev çubuğu açık pencereleri ve RTC saatini gösterir. Çubuktaki bir
pencere düğmesine tıkladığınızda o pencere öne gelir ve klavye odağını alır.
Ağ bağlantısı varken yeşil çubuklar, bağlantı kesildiğinde çarpı görünür.
Ağ simgesine tıklayarak taşıyıcı durumunu görün. Kablolu Intel kartlarda
bağlantı kaybı ve geri gelişi bildirilir. Bağlantı kesilirse açık ağ TCP
oturumları ağ hatasıyla kapanır. DHCP kirası bağlantı dönünce yenilenir.
Kurulu sistemde saat, ayarlanan UTC farkıyla gösterilir. `Disk`, `/ev`
veri bölümündeki doluluğu, `Bellek` ayrılmış fiziksel çerçevelerin
oranını gösterir. Her iki değer de yüzdeliktir.
Fiş simgesi ACPI güç düğmesi desteği varsa açık renktedir. Bekleyen bir
güç düğmesi olayı simgeyi turuncuya çevirir.

x86 kabuğunda kapanış ve yeniden başlatma, çalışan süreçlerin açık dosyalarını
kapatır ve FAT32 yazımlarını diske aktarır. `kapat` ACPI S5 ile gücü keser.

<!-- dalga41-kapi: tests/drivers/disk/dalga41_kur_qemu.py -->
```text
kapat
yeniden_baslat
```

x86 UEFI açılış bölümünde `/KEMGU/MASAUSTU.ELF` varsa grafik
ekran duvar kâğıdı, görev çubuğu ve terminalle açılır. Seri konsol kendi
kabuğunu kullanır. Masaüstünü Esc ile veya terminalde ya da seri
kabukta `masaustu kapat` yazarak kapatabilirsiniz. `masaustu ac` aynı
oturumu yeniden başlatır. Açılış ELF'i yoksa grafik kabuk açılır.
UEFI masaüstü imajını `make -f tests/drivers/Makefile.drivers dalga42-imaj`
komutu `build/dalga42/masaustu-uefi.img` yolunda üretir.

<!-- dalga42-kapi: tests/qemu/dalga42_masaustu_kahin.py -->
```text
masaustu kapat
masaustu ac
```

<!-- dalga33-kapi: tests/qemu/dalga33_pencere_kahin.py -->
```text
baslat masaustu
```

ARM'da RAMFB ve virtio-tablet ile `baslat masaustu` aynı çerçeve,
odak, taşıma, boyutlandırma ve kapatma hareketlerini kullanır. QEMU'yu
`-device ramfb -device virtio-tablet-device` ile çalıştırın.
Seri terminalde Esc veya Q kabuğa döner.

ARM64 QEMU'da masaüstü oturumunu açtığınızda RAMFB duvar kâğıdı, iki
pencere ve alt görev çubuğu görünür. Virtio-tablet ile başlıktan taşıyın,
kenarları sürükleyerek boyutlandırın veya başlığı çift tıklayarak büyütün.
Görev çubuğundaki düğme küçültülen pencereyi geri açar. Q seri kabuğa döner.
Virtio klavyede Ctrl+Alt+Boşluk Türkçe Q, US ve Türkçe F arasında geçer.
Ayarlar'da F9, 2× gri tonlu yazıyı açar veya kapatır.

<!-- dalga42-kapi: tests/qemu/dalga42_arm_kahin.py -->
```text
baslat masaustu oturum
```

<!-- dalga33-kapi: tests/qemu/dalga33_arm_masaustu_kahin.py -->
```text
baslat masaustu
echo masaustu-sonu
```

#### Duvar kâğıdı ve kısayollar

Bir PNG veya JPEG dosyasını `/ayarlar/duvar` yoluna koyduğunuzda
masaüstü resmi açılışta ekran alanına ölçekler. Canlı imajlar resmi
`/KEMGU/DUVAR` yolundan da alabilir. Dosyanın üst sınırı 512 KiB'dir.
Bozuk veya eksik dosyada yerleşik duvar kâğıdı kullanılır.

Terminal ve Merhaba simgelerini çift tıklayarak yeni terminali veya
örnek belgeyi açabilirsiniz.
Simgeleri boş bir konuma sürükleyip bırakın. Masaüstü simgeyi en yakın
ızgara hücresine hizalar. Dolu hücreye bırakmak konumu korur. Sürükleme
sırasında Esc iptal eder. Kurulu oturumda yerleşim yeniden açılışta geri gelir.

#### Uygulama menüsü

Görev çubuğundaki KEMGU düğmesi veya Alt+F1 menüyü açar. Yukarı ve
aşağı oklar seçimi değiştirir. Enter seçilen öğeyi açar. Esc menüyü
kapatır. Kapat öğesi grafik kabuğa döner.

`/ayarlar/menu` dosyası menünün sırasını belirler. Canlı imajlarda
`/KEMGU/MENU.TXT` kullanılabilir. Her satıra bir öğe yazılır.
Geçerli adlar `terminal`, `dosyalar`, `duzenle`, `goruntuleyici`,
`ayarlar`, `hesapla`, `izleyici`, `tarayici`, `okuyucu`, `galeri`, `arama`, `yardim` ve `kapat`. Boş dosya, bilinmeyen veya yinelenen öğe varsa
varsayılan liste açılır.

#### Klavye kısayolları

x86_64 masaüstünde Alt+F2 düzenleyiciyi açar. Oklarla Terminal, Dosyalar
veya Ayarlar'ı seçin. Enter'a basıp yeni Ctrl veya Alt birleşimini girin.
Geri tuşu seçili kısayolu varsayılana döndürür. Esc düzenlemeyi iptal eder
veya paneli kapatır. Yinelenen ve masaüstüne ayrılmış birleşimler reddedilir.
Varsayılanlar sırasıyla Alt+T, Alt+D ve Alt+A'dır. Kurulu imajda değişiklik
`/ayarlar/kisayol` dosyasında saklanır.

#### Masaüstü kilidi

x86_64 masaüstünde Ctrl+Alt+L ekranı kilitler. Dalga 41 kullanıcı
ayarında o hesap için kayıtlı parolayı yazıp Enter'a basın.
Parola yıldızlarla görünür. Beş yanlış denemeden sonra yeniden
denemek için 30 saniye bekleyin. Doğrulama tamamlanınca açık
uygulamalar ve terminal içeriği geri gelir.

#### Hesap makinesi ve Görev yöneticisi

KEMGU menüsünden Hesap makinesi'ni açın. Tam sayı ifadesini yazıp
Enter'a basın. Dört temel işlem ile parantez kullanılabilir.
Görev yöneticisi güncel CPU ve fiziksel bellek yüzdelerini, PID'leri,
süreç durumlarını ve çalıştırılan zaman dilimi sayısını gösterir. Alttaki
grafikler son 60 saniyeyi soldan sağa çizer. Üst satırdaki C0, C1 ve
sonraki değerler her çekirdeğin son ölçüm aralığındaki kullanımını gösterir.
Çekirdekler tek satıra sığmazsa F3 ile sonraki grubu açın.
Görev çubuğunda Disk ile Bellek arasındaki küçük CPU grafiği tüm çevrimiçi
çekirdeklerin toplam kullanımını gösterir. Her sütun yaklaşık yarım
saniyedir. En yeni örnek sağdadır.
Kabuktaki `islemci` komutu çevrimiçi çekirdekleri, APIC kimliklerini,
zamanlayıcı sayacını, farklı süreç sayısını ve birikimli boşta oranını
gösterir. Örneğin dört çekirdekli bir konukta C0–C3 görünür.
Bir süreç seçin ve Delete'e
basın. Enter sonlandırmayı onaylar, Esc isteği iptal eder. Oturumun
masaüstü süreci bu listeden sonlandırılamaz.

#### Metin tarayıcı

Kurulu masaüstünde KEMGU menüsünden Metin tarayıcıyı açın. Ctrl+L
adres çubuğunu seçer. HTTP veya HTTPS adresini yazıp Enter'a basın.
Mavi bağlantı metnine tıklayarak başka bir sayfayı açın. Geri ve
İleri düğmeleri, Alt+Sol ve Alt+Sağ ile de çalışır. Ok tuşları,
fare tekeri ve sağdaki kaydırma çubuğu metni kaydırır.
Sayfa başlığı adresin altında görünür. Başlıklar, numaralı ve
işaretli listeler, vurgulu metin ve kod ayrı biçimlerle gösterilir.
Normal metin sözcük sınırında kayar. Ön biçimli bloklar boşlukları
korur. Tarayıcı en çok beş yönlendirme izler ve 64 KiB'a kadar
belge gösterir. Parçalı ve gzip sıkıştırılmış yanıtları okur.
Doğrulanamayan sertifika, bozuk yanıt ve zaman aşımı ayrı iletiler
gösterir.

Ctrl+F sayfada arama alanını açar. Enter, büyük ve küçük harfleri
eşleyerek sonucu vurgular ve görünür satıra kaydırır. Aynı terimi
yeniden yazıp Enter'a basmak sıradaki eşleşmeyi gösterir. Ctrl+S
sayfanın HTML içeriğini kaydeder. Dosya adını uzantısıyla girip
Enter'a basın. Yeni dosya `/ev` altında oluşur. Aynı adlı dosya
varsa başka bir ad seçebilirsiniz.

Ctrl+D açık sayfayı yer imlerine ekler. Ctrl+B yer imlerini, Ctrl+H
ziyaret geçmişini gösterir. Oklarla bir kayıt seçin ve Enter ile açın.
Esc sayfaya döner. Yer imleri ve son başarılı 16 ziyaret
`/ev/.web/` altında saklanır. Yer imi listesi en çok 16 adres tutar.

#### Resim galerisi

KEMGU menüsünden Resim galerisi'ni açın. Galeri, `/ev` dizinindeki
PNG ve JPEG dosyalarını küçük resimlerle gösterir. Sağ ve sol oklarla
geçiş yapın veya küçük resme tıklayın. + ve - önizlemeyi ortasından
yakınlaştırır ve uzaklaştırır. Ctrl+L ile bir dizin yolu girin.
Bozuk dosya seçildiğinde hata satırı görünür.

#### Masaüstü arama

`Super` tuşuna tek başına basıp bırakın. Uygulama, ayar ya da
`/ev` altındaki bir dosyanın adından bir parça yazıp Enter ile arayın.
Ok tuşlarıyla sonucu seçip Enter ile açın. Bir ayar sonucu
Ayarlar penceresini açar. Yeni bir sorgu için tekrar `Super`
veya `Ctrl+F` kullanın.

#### Dosya arama

KEMGU menüsünden Dosya arama'yı açın. Bir dosya adı parçası yazıp
Enter'a basın. Ad araması Türkçe büyük ve küçük harfleri eşler. F2
içerik aramasına geçer ve dosyadaki yazımı aynen arar. Ctrl+F yeni
sorgu girer, Ctrl+L arama dizinini değiştirir. Kurulu sistemde başlangıç
dizini `/ev` olur. Sonuca tıklayın veya oklarla seçip Enter'a basın.
Arama alt dizinleri tarar. Sonuç, dosya boyutu veya tarama sınırına
varırsa durum satırında belirtilir.

#### ARM64 RAMFB masaüstü

RAMFB üzerinde Ayarlar'ı açmak için aşağıdaki komutu kullanın. Virtio
tablet ile satıra tıklayın veya virtio klavyede ok ve Enter tuşlarını kullanın.

<!-- dalga43-kapi: tests/qemu/dalga43_arm.py -->
```text
baslat masaustu ayarlar
```

F1 Ayarlar'ı, F2 Dosyalar'ı açar. Ctrl+N bir terminal alanı açar ve
Ctrl+L odaktaki terminalin dizinini değiştirir. Ayarlar ve Dosyalar
görev çubuğundaki düğmelerden de açılır.

Ayarlar yazı ölçeğini, temayı, duvar kâğıdını, TR-Q/TR-F/US klavyeyi, saat
dilimini ve DHCP veya sabit IPv4'ü değiştirir. RAMFB satırı 640×400,
1024×768, 1280×800 ve 1920×1080 kipleri arasında geçer. Sabit ağ
alanına `adres/önek geçit DNS [DNS2]` biçiminde değer girin.
`ag durum` etkin adresi ve varsa ikinci çözümleyiciyi gösterir. Erişim ve sistem
ayarları `/ayarlar` altında saklanır.

Dosyalar `/ev` dizininde açılır. Enter dizine girer, Geri tuşu üst dizine
döner. Delete ve Enter seçilen öğeyi çöpe taşır. F7 çöp kutusunu
gösterir, F8 geri alır, F9 ve Enter çöpü boşaltır. Esc çıkarken
oturum kaydedilir. Sonraki `baslat masaustu oturum` komutunda açık
uygulamaların yerleşimi ve terminal dizinleri geri gelir.

x86 masaüstünde Ayarlar içindeki F5, GOP çizim parlaklığını %100, %75,
%50 ve %25 arasında değiştirir. F6 boşta kalma süresi için 300, 60, 15
ve 5 saniyeyi sırayla seçer. Süre dolunca GOP ekranı siyaha boyanır.
Fare veya klavye girdisi mevcut görüntüyü geri getirir. Ayarlar
oturum kapandığında varsayılan değerlerine döner.

USB depolama takıldığında Dosyalar kenar çubuğunda yeni bölümler görünür.
USB dizinindeyken F3 ile **Güvenli çıkar** işlemini başlatın. Dosyalar
**Güvenle çıkarıldı** iletisini gösterdiğinde aygıtı sökebilirsiniz.
Etkin sistem veya ev bölümünü taşıyan USB diskini bu işlem ayırmaz.

#### Masaüstünde ilk ayarlar

1. Alt+F1 ile KEMGU menüsünü açın ve Ayarlar'ı seçin. Tema satırına
   tıklayın. Yazıyı büyütmek için F2'yi kullanın.
2. Duvar satırında `/ev/duvar.png` gibi bir resim yolu girin ve
   Enter'a basın. Düz zemin için `-` yazın.
3. Saat diliminde `+03:00` örneğindeki gibi UTC farkını girin.
   Klavye satırı Türkçe Q, US ve Türkçe F düzenleri arasında geçiş yapar.
4. Ayarlar'da F1 ile Ağ sekmesini açın. Sekme ağ arayüzlerini ve etkin
   adresi gösterir. **DHCP uygula** otomatik adres alır. **Sabit IPv4 düzenle**
   alanına adres ve ağ maskesi, ağ geçidi, DNS ve isterseniz ikinci
   DNS adresini girip Enter'a basın. Örneğin
   `10.0.2.42/24 10.0.2.2 10.0.2.3` yazın. `/24` yerine
   `/255.255.255.0` da yazabilirsiniz. Esc Genel sekmesine döner.
5. Ekran satırından 1024×768, 1280×800 veya 1920×1080 seçin.
   Ayarlar yeniden başlatma isterse yeni kip sonraki açılışta uygulanır.

Yerel hesapla giriş yaptıktan sonra Ayarlar'daki tema ve klavye
seçimleri hesabınıza kaydedilir. Diğer hesaplar kendi seçimleriyle
açılır. Yeni bir hesap sistem varsayılanlarını kullanır.

Görünüm ve sistem ayarları kurulu imajda `/ayarlar` altında saklanır.
F6 ile boşta ekran süresini ayarlayabilirsiniz.

Ağ sekmesindeki **Bağlantıyı test et**, etkin ağ geçidine bir ICMP
yankı isteği gönderir. Sonuç, ağ geçidinin yanıtını veya bağlantı
durumunu gösterir.

Ağ sekmesinde uygulanan profil açılış ESP'sindeki `/EFI/KEMGU/AYAR.TXT`
dosyasında `ag_ipv4` satırına kaydedilir. Geçersiz girişte ayarlar
korunur ve pencere bir hata gösterir.

Kurulu x86 sisteminde yönetici hesabıyla Ayarlar'da F12'ye basın.
Açılış ESP'sindeki `/EFI/KEMGU/AYAR.TXT` satırlarını görür ve tek
satırlık değişikliği Enter ile kaydedersiniz. Örneğin `ntp=kapali`
otomatik saat eşitlemesini kapatır. `ag_log=kapali` ağ günlüğünü
kapatır. Bir günlük alıcısını `ag_log=IPv4:port` biçiminde, düzeyi
`ag_log_duzey=bilgi`, `uyari` veya `hata` olarak girin.
`surucu_kapali=hda` sürücüyü sonraki açılış için kapatır,
`surucu_acik=hda` aynı kaydı kaldırır. Bu ayarlar sonraki
açılışta uygulanır. Geçersiz girişte pencere hata gösterir.

#### Pencere gölgesi ve açılış animasyonu

x86_64 masaüstünde Ayarlar'a girip F4'e basın. Pencere gölgesi açılır
ve yeni açılan pencerenin üst kenarı kısa süre vurgulanır. F4 aynı
ayarları kapatır. Kurulu imaj seçiminizi saklar.

#### Yerel oturum ve ekran kilidi

Kullanıcı hesabı bulunan kurulu x86 sisteminde açılıştaki Yerel
Oturum ekranına hesap adını yazıp Enter'a basın. Parolayı girip
yeniden Enter'a basın. Parola ekrana veya seri günlüğe yazılmaz.
Yanlış paroladan sonra çekirdek yarım saniye bekler. Hesap dosyasında
parolanın tuzlu özeti saklanır. Metin kabuğunda `giris <ad>` ve
`cikis` komutları da kullanılabilir.

Masaüstünde Super+L ekranı kilitler. Ctrl+Alt+L de aynı işlemi yapar.
Yeniden girişte parolanızı yazarak açık pencerelere dönün.

#### Masaüstünde oturum ve çöp kutusu

1. Terminalde `cd /ev/ikinci` ile örnek dizine geçin. Dosyalar'ı açıp
   başlığından taşıyın. KEMGU menüsünden Kapat'ı seçip masaüstünü
   yeniden açın. Dosyalar'ın konumunu ve terminalde `pwd` çıktısını
   kontrol edin.
2. Dosyalar'da geçici bir dosyayı seçip Delete'e ve ardından E'ye basın.
   F7 ile çöp kutusunu açıp dosyayı seçin ve F8 ile geri alın.
3. Başka bir geçici dosyayı çöpe taşıyın. F7, ardından F9 ve E ile
   çöpü boşaltın. Onay sırasında Esc işlemi iptal eder.

Çöp kutusu `/ev/.cop` altında saklanır. F7 ile açıldığında RTC'ye göre
30 günden eski öğeler temizlenir. Geçerli zaman damgası olmayan
öğeler geri yüklenebilir durumda kalır.

#### Masaüstünde uygulama alıştırmaları

- Metin tarayıcıda Ctrl+L ile HTTP veya HTTPS adresini girin ve bir bağlantıya
  tıklayın. Geri'yi tıklayıp Alt+Sağ ile ileri gidin. Test imajında
  örnek adres `https://dalga39.test/yon` olur.
- Resim galerisinde Ctrl+L ile `/ev/resimler` dizinine geçin. +
  ile yakınlaştırın ve sağ okla sonraki resmi açın.
- Görev yöneticisinde bir deneme sürecini seçin. Delete ve Esc ile
  isteği iptal edin. Delete ve Enter ile sonlandırın. Her satır süreç
  adını, PID'sini, ayrılmış 4 KiB çerçeve sayısını ve son ölçüm
  aralığındaki CPU payını gösterir. Çekirdek ve masaüstü çerçeve
  sayıları üst satırdadır. Son 60 saniyenin CPU ve bellek değerleri
  grafikte kalır. Görev Yöneticisi'nde F2, bellek grafiğini 10 dakika
  ile 60 saniye arasında değiştirir. Uzun görünümde her sütun
  pencere açıkken alınan 10 saniyelik bir bellek örneğidir.
- Dosyalar'da Ctrl+F ile açık dizinde `RAPOR` adını aratın ve Enter
  ile sonucu açın. F2 ile içerik aramasına geçin. Ad ve içerik
  eşleşmeleri Türkçe büyük ve küçük harf kurallarını kullanır.
- Arşiv yöneticisi ZIP ve sıkıştırılmamış USTAR üyelerini listeler.
  Seçili dosya arşivin yanında kendi adıyla çıkarılır. Hedefte aynı
  adlı bir dosya varsa çıkarma durur. Dosyalar'da bir dosyayı seçip F11'e
  basınca yanında bir ZIP oluşur ve arşiv yöneticisinde açılır.
  Deflate çıktısı daha küçükse sıkıştırılır, aksi durumda Store
  biçimi kullanılır. Tek dosya için sınır 64 KiB'dir.

#### Ekran görüntüsü

PrintScreen, ekranda görünen kareyi PNG olarak yazılabilir `/ev`
bölümüne kaydeder. Dosya adı `ekran_001.png` ile başlar ve mevcut
bir dosya varsa ilk boş numaraya geçer. Sonuç sağ alttaki bildirimde
görünür.

Kaydedilen PNG panoya görüntü olarak alınır. Dosyalar'da hedef
dizine gidip `Ctrl+V` tuşlarına basın. Aynı PNG baytları, dizindeki
ilk boş ekran görüntüsü adıyla yazılır.

#### Aylık takvim

Görev çubuğunun sağındaki saate tıklayın. Takvim RTC saatine ve
ayarlarınızdaki UTC farkına göre geçerli ayı gösterir. Köşeli parantez
bugünü işaretler. Saate tekrar tıklayarak takvimi kapatın.

#### Bildirimler

Terminalde `indir` tamamlanınca, bir USB aygıtı takılınca veya imzalı
güncelleme B yuvasına yazılınca sağ altta üç saniyelik bildirim görünür.
Başarısız işlemler terminal veya seri kabukta hata iletisi gösterir.
Alt+F3, bu oturumdaki son 16 bildirimi en yeniden başlayarak gösterir.
Her bildirimin saati yanında görünür. Oklar bir satır, PgUp ve PgDn
bir sayfa kaydırır. Home en yeni bildirimlere, End listenin sonuna
gider. Esc veya Alt+F3 paneli kapatır.

#### Erişilebilirlik

KEMGU menüsünden Ayarlar'ı açın. F2 pencere içindeki PSF yazısını
1x ve 2x arasında değiştirir. F3 yüksek karşıtlık temasını açıp kapatır.
Ayarlar bölümü yazılabiliyorsa seçim sonraki masaüstü oturumunda da
kullanılır.

#### Dosyalar

Ext2 dizininde liste görünümündeki **İzin** sütunu, üç sekizlik
basamakla sahip, grup ve diğerlerinin okuma, yazma ve çalıştırma
bitlerini gösterir. Örneğin `640`, sahibine okuma ve yazma, grubuna
okuma izni verir.

Dosyalar penceresinin solunda USB ve iç disk bölümleri yer alır.
F2 simge ve liste görünümü arasında geçer. Bir dizini veya dosyayı
çift tıklayarak ya da seçip Enter'a basarak açın. Backspace üst dizine
çıkar. Metin düzenleme dosyaları Düzenle'de, HTML ve resimler
Görüntüleyici'de açılır.

Seçili dosyayı kopyalamak için F5'e, taşımak için F6'ya basın.
Hedef yolu yazıp Enter'la onaylayın. Kurulu sistemde Delete ve E,
seçili dosya veya dizini `/ev/.cop` altına taşır. H ve Esc onayı
iptal eder. F7 çöp kutusunu açar veya dosya listesine döner. Çöpte
seçili öğeyi F8 ile eski konumuna alın. F9 ve ardından E çöpü boşaltır.
Disk dolduğunda taşıma durur ve kaynak konumunda kalır.
Bir metin dosyasını Dosyalar'dan açık bir Düzenle penceresinin içine
sürükleyip bırakmak dosyayı o pencerede açar. Açık belgede kaydedilmemiş
değişiklik varsa önce kaydetmeniz istenir.

#### Son kullanılan dosyalar

Dosyalar veya Düzenle penceresindeyken `Ctrl+Shift+O`, masaüstü
oturumunda kullanılan son 12 dosyayı gösterir. Oklar bir dosya seçer,
Enter dosyayı yeni pencerede açar ve Esc listeyi kapatır. Açılan dosya
listenin başına taşınır. Aynı dosya tek kez görünür.

#### Düzenle ve Görüntüleyici

Dosyalar'dan açılan her düzenleyici penceresi ayrı belge ve imleç tutar.
Menüden Düzenle'yi seçmek boş bir belge açar. Ctrl+S belgeyi kaydeder.
İsimsiz bir belgeyi kaydederken hedef yolunu girin. Home, End ve oklar
imleci hareket ettirir, Page Up ve Page Down satırlar arasında gezinir.
Düzenleyicide açılan metin belgesi en çok 2 MiB olabilir.
`.kem` belgelerinde anahtar sözcükler, sayılar, dizgiler ve yorumlar
ayrı renklerle gösterilir.

Ctrl+F terimi arar ve eşleşeni seçer. Terimi yeniden girerek sıradaki
eşleşmeye geçebilirsiniz. Arama varsayılan olarak `I` ile `ı`, `İ`
ile `i` harflerini eşler. Ctrl+I ile yazımı aynen arayabilirsiniz.
Ctrl+H ile arananı ve yeni metni yazın. Tek eşleşme için 1, tümü
için 2 yazıp Enter'a basın. Ctrl+Z ve Ctrl+Y son 128 değişiklikte
gezinir. Her pencerede değişiklik geçmişi ayrıca tutulur. Ctrl+L
satır numaralarını açar veya kapatır. Ctrl+G birden başlayan satır
numarası ister.

Başlıktaki X veya Alt+F4, değişiklik kaydedilmediyse onay ister.
E pencereyi kapatır. H veya Esc düzenlemeye döner. Güç düğmesi
de açık bir belgede kaydedilmemiş değişiklik varsa bunu bildirir.
H ile kapanışı iptal edip önce belgeyi kaydedebilirsiniz.

Görüntüleyici, HTML etiketlerini ayıklayıp metni kendi penceresinde
gösterir. PNG ve JPEG resimleri pencerenin içerik alanına ölçekler.

#### Terminal

`baslat masaustu terminal` iki kabuk penceresi açar. Her pencere kendi
çalışma dizinini, komut geçmişini ve çıktısını tutar. İsteğe bağlı son
argüman pencere sayısını 1–16 aralığında belirler. Alt tuşunu basılı
tutup Tab tuşuna her basışta geçiş listesindeki sonraki pencereye gidilir.
Alt bırakılınca liste kapanır. Pencere sayısı açıkça verildiğinde tüm
kenarlar ve köşelerden boyutlandırabilirsiniz. Başlığı çift tıklamak
pencereyi büyütür. İkinci çift tıklama önceki konumu ve boyutu geri yükler.
Başlıktaki çizgi düğmesi pencereyi küçültür. Alt+Tab ile geri açabilirsiniz.
Görev çubuğunda odaktaki pencerenin düğmesi pencereyi küçültür. Diğer
açık veya küçültülmüş pencerelerin düğmeleri o pencereyi öne getirir.
Çubuğun sağında disk ve bellek kullanımı, bağlantı durumu ve saat yer alır.
Super+Ok, odaktaki pencereyi ilgili yarıya döşer. Super ile yatay ve dikey oku art arda kullanınca pencere bir çeyreğe yerleşir.

1280×800 GOP kipinde `--tam-ekran` ile sekize kadar terminal tüm
ekranı kullanabilir. Pencere sayısı belirtildiğinde ve otomatik açılan
masaüstünde, her terminal son 64 satırı saklar. Pencere boyutu değiştiğinde
satır ve sütun sayısı güncellenir. Açık SSH oturumuna yeni boyut bildirilir.

<!-- dalga42-kapi: tests/qemu/dalga42_masaustu_kahin.py -->
```text
baslat masaustu terminal 8 --tam-ekran
```

<!-- dalga42-kapi: tests/qemu/dalga42_masaustu_kahin.py -->
```text
baslat masaustu terminal 16
```

`pwd`, `cd` ve
`echo` doğrudan çalışır. `ls [yol]`, dizinleri camgöbeği renkte listeler.
`ssh` ve `indir` terminalde ELF istemcilerini çalıştırır. `dalga42-imaj`
iki istemciyi açılış bölümüne ekler. `indir` HTTPS kullanır. İstemciler
normal ve alternatif ekranlarını ilgili terminalde tutar.
`calistir` bir ELF programı başlatır ve ANSI çıktı akışını çağıran
pencerede işler. Klavye odaktaki pencereye yazar. Çift tıklama sözcüğü, üçlü tıklama satırı seçer. Düzenle, terminal giriş satırı ve tarayıcı adres çubuğunda Shift+Ok seçimi genişletir. Ctrl+Shift+Sol/Sağ sözcük sınırına kadar genişletir. Varsayılan terminal kipi pencere başına son 1.000 satırı saklar. Geçmişte Page Up, Page Down veya fare tekerleğiyle gezinin.
Yeniden boyutlanabilen terminalde metni fareyle seçip Ctrl+C ile panoya
kopyalayın. Düzenleyicide fareyle veya Shift ve oklarla seçim yapabilirsiniz.
Ctrl+V panoyu odaktaki terminale veya düzenleyiciye yapıştırır. Bir seçim
yokken Ctrl+C terminalde kesme işlevini korur. Ctrl+Shift+C/V terminal
kısayolları da aynı panoyu kullanır. Orta düğme son fare seçimini yapıştırır.

<!-- dalga42-kapi: tests/qemu/dalga42_masaustu_kahin.py -->
```text
yardim
```

Çalışan program VT 1000 ve 1006 kiplerini açarsa terminal fare
düğmelerini, tekerleği ve hücre konumunu programa iletir. Program
2004 kipini açtığında Ctrl+Shift+V ile yapıştırılan metin başlangıç
ve bitiş dizileriyle çevrelenir. Program sona erince bu kipler sıfırlanır.

PS/2 ve USB klavyelerde Türkçe Q kullanılır. AltGr ile `@ # { } [ ] \ | ~`
yazılabilir. Seçim yokken penceredeki çalışan programa Ctrl+C, Ctrl+D, Ctrl+Z ve
Ctrl+L denetim baytı olarak iletilir. Ok tuşları, Home, End, Page Up,
Page Down ve F1–F12 standart terminal dizilerini gönderir. Program
çalışırken Ctrl+Shift+Esc masaüstünden çıkış kısayoludur.

<!-- dalga33-kapi: tests/qemu/dalga33_pencere_kahin.py -->
```text
baslat masaustu terminal
cd /diskler
pwd
```

<!-- dalga36-kapi: tests/qemu/dalga36_terminal_kahin.py -->
```text
ls /diskler
```

### Şifreli bölümü açma

`sifreli ac` bir KEMGU şifreli bölümünü açar. Yönetici, gizli parola
istemini klavyeden yanıtlar. `nvme0p1` örnekteki aygıt ve bölüm numarasıdır.
Parola PBKDF2-HMAC-SHA256 ile işlenir. HMAC bölüm başlığının bütünlüğünü
doğrular. AES-128-XTS, bölümün 512 baytlık veri sektörlerinde gizlilik sağlar.
Dosya sistemini açma işleminden sonra `bagla` ile bağlayın.
Konakta `tools/codex/sifreli_imaj.py` aracına kaynak dosya sistemi imajı
ve yeni hedef imaj yolunu verin. Araç parolayı iki kez sorar ve GPT türünü
ve sektör sayısını yazdırır. GPT bölümünü bu tür ve tam sektör sayısıyla
oluşturun. İmajın son sektörü şifreli bölüm başlığına ayrılmıştır.

<!-- dalga33-kapi: tests/qemu/dalga33_sifreli_kahin.py -->
```text
sifreli ac nvme0p1
bagla ext2-rw nvme0p1 /mnt/gizli
cat /mnt/gizli/giris.txt
```

Şifreli FAT32 bağını salt okunur açın. Yazma gerekiyorsa aynı bağlama
noktası için `bagla --yazilabilir` çalıştırın. Yeniden açılışta iki dosya
sistemi için de parolayı tekrar girin.

<!-- dalga33-kapi: tests/qemu/dalga33_sifreli_fat_kahin.py -->
```text
sifreli ac nvme0p1
bagla fat32 nvme0p1 /mnt/gizlifat
cat /mnt/gizlifat/veri/giris.txt
bagla --yazilabilir /mnt/gizlifat
```

Parolayı değiştirmek için kapalı konuğun şifreli **bölüm imajını** konakta
girdi olarak verin. Araç eski parolayı ve yeni parolayı sorar. Yeni parola
için ayrı tuz üretir ve aynı veri anahtarını yeniden sarar. Yeni dosya
yalnızca doğrulama ve kopyalama başarıyla bittikten sonra görünür. Kaynak
imaj ile yeni kopyanın veri sektörleri aynıdır. Eski parola, koruduğunuz
kaynak imajı açmaya devam eder.

<!-- dalga33-kapi: tests/qemu/dalga33_parola_kahin.py -->
```text
python3 tools/codex/sifreli_imaj.py --parola-degistir --tur 100000 eski.img yeni.img
```

### Dosya kilitleri

x86 `kilitle.elf`, dosyaya paylaşımlı veya özel kilit alır ve verilen
milisaniye boyunca tutar. Bir dosyada birden çok paylaşımlı kilit
olabilir. Özel kilit başka süreçlerin kilitleriyle çakışır. Çakışma
çıkış kodu 1 verir. Süreç sonlandığında çekirdek kilitlerini bırakır.

<!-- dalga32-kapi: tests/qemu/dalga32_kilitle_kahin.py -->
```text
kilitle paylasimli deneme.txt 60000 &
kilitle ozel DENEME.TXT 0
```

### ext4 ve disk alanı

x86 `bagla ext4` salt okunur çalışır. `df` toplam, dolu, boş blok
ve blok boyunu gösterir. `du` seyrek veri ve sabit bağların diskte
ayrılmış alanını hesaba katar.

<!-- dalga29-kapi: tests/qemu/dalga29_ext4_kahin.py -->
```text
bagla ext4 nvme0p1 /mnt/deney
ls /mnt/deney/alt
cat /mnt/deney/alt/ad.txt
```

<!-- dalga29-kapi: tests/qemu/dalga29_alan_kahin.py -->
```text
df /mnt/dort
du /mnt/dort/dal
```

İndeksli ext4 dizinleri de salt okunur listelenir.

<!-- dalga29-kapi: tests/qemu/dalga29_htree_kahin.py -->
```text
bagla ext4 nvme0p1 /mnt/dx
ls /mnt/dx/kalabalik
cat /mnt/dx/derin/kisa.txt
```

### Kabuk dili

`>` dosyayı değiştirir, `>>` sonuna ekler, `<` dosyayı girdi
yapar. `2>` hata akışını ayrı bir dosyaya gönderir. `2>&1` hata
akışını o anda bağlı çıktı akışına bağlar. Aşağıdaki `hatucu` programı
kâhinde iki akışa sırayla bayt yazan örnektir. Parantezli grup
değişken ve çalışma dizini değişikliklerini sınırlar. Süslü
parantezli grup çağıranın kapsamında çalışır.

<!-- dalga29-kapi: tests/qemu/dalga29_grup_kahin.py -->
```text
hatucu >ayri.txt 2>hata.txt
hatucu >bir.txt 2>&1
kedi <girdi.txt >>bir.txt
( ayarla AD=alt; cd /ram; pwd; echo $AD )
{ ayarla AD=ust; { cd /ram; }; echo $AD; }
```

`durum` ve `eşleş`, ilk uyan kolu çalıştırır. `|` seçenekleri
ayırır, `*` sıfır veya daha çok karakter, `?` tek UTF-8 karakteri
eşler. `oku` klavyeden veya yönlendirilen girdiden bir satır alır.
`kaynak` bir betiği geçerli oturumda çalıştırır.

<!-- dalga29-kapi: tests/qemu/dalga29_durum_kahin.py -->
```text
ayarla x=b
durum $x { a|b) echo secilen; *) echo varsayilan; }
oku AD <girdi.txt
kaynak ayar.ks
```

### Betik kitaplıkları

`kaynak <betik> [argüman...]` betiğin işlevlerini geçerli kabukta kullanılabilir
kılar. Verilen argümanlar kitaplık yüklenirken `$1` ve sonraki konumlara
yerleşir. Yükleme tamamlanınca çağıranın konumsal argümanları geri gelir.
Kitaplık yükleme hatasında önceki işlev tablosu geri yüklenir.

Her işlev çağrısı `yerel` değerlerini ayrı tutar. Özyineleme art arda sekiz
işlev çağrısına izin verir. Bir sonraki çağrı `islev derinlik siniri` hatası
verir. `don` işlevden bir çıkış koduyla döner.

<!-- dalga33-kapi: tests/qemu/dalga33_kitaplik_kahin.py -->
```text
cd /diskler/usb0p2/veri
kaynak kitap.ks dis iki
sayac 3
durumkod
echo $?
```

### ARM dosya ve bağlantı araçları

`ext2-rw` temiz bölüme yazma açar. `gzip`, `gzip_ac` ve `arsiv`
ARM seri kabuğunda da çalışır. `top` iş başına CPU payını, `ag
istatistik` çerçeve ve bayt sayaçlarını, `ag baglantilar` açık
UDP uçlarını ve TCP durumunu gösterir.

<!-- dalga29-kapi: tests/qemu/dalga29_arm_dosya_kahin.py -->
```text
bagla ext2-rw virtio0p3 /mnt/yaz
gzip_ac girdi.gz /mnt/yaz/alt/veri.txt
gzip /mnt/yaz/alt/veri.txt cikti.gz
arsiv liste girdi.tar.gz
arsiv olustur cikti.tar /mnt/yaz/alt/veri.txt
```

<!-- dalga29-kapi: tests/qemu/dalga28_arm_izleme_kahin.py -->
```text
top
ag istatistik
```

<!-- dalga29-kapi: tests/qemu/dalga29_arm_ag_kahin.py -->
```text
ag yanki
ag tcp dinle
ag baglantilar
```

### ARM ZIP, sembolik bağ ve yerel DNS

Önce `/ev/veri` içindeki iki dosyayı arşivleyin. Sonra iki farklı
arşivi `/ev/acilan` dizinine çıkarın.

<!-- dalga35-kapi: tests/qemu/dalga35_arm_parite_kahin.py -->
```text
zip /ev/yerel.zip /ev/veri/tek.txt /ev/veri/bos.bin
mkdir /ev/acilan
cd /ev/acilan
unzip /ev/veri/girdi.zip
unzip /ev/yerel.zip
```

Üçüncü VirtIO bölümü temiz bir ext2 bölümü ise yazılabilir bağlayın.
`bul` ad, tür ve bayt boyu süzgeçlerini x86_64 ile aynı biçimde kabul eder.
Aşağıdaki göreli bağın hedefi, bağın bulunduğu dizine göre çözülür.

<!-- dalga35-kapi: tests/qemu/dalga35_arm_parite_kahin.py -->
```text
bagla ext2-rw virtio0p3 /mnt/agac
cd /mnt/agac
bag -s alt/veri.txt kisa
okubag kisa
cat kisa
```

Yerel QEMU DNS eşini seçin ve bir IPv4 adresi çözün. Aynı ad TTL
süresince önbellekten gelir. `ag dns tcp kapat` TCP seçimini ve
önbelleği temizler.

<!-- dalga35-kapi: tests/qemu/dalga35_arm_parite_kahin.py -->
```text
ag ayarla 10.0.2.15/24 10.0.2.2
ag dns tcp 10.0.2.100
cozumle cache.test
ag dns tcp kapat
```

## Örneklerin doğrulandığı kapılar

Kapılar için `make -f tests/drivers/Makefile.drivers` önekini
kullanın. `test_dalga35` Dalga 35 QEMU kapılarını, kılavuz
eşlemesini ve kabuk yardım verisini denetler. QEMU kapıları
tabloda belirtilen senaryoyu iki derleyiciyle yürütür.

| Örnek | Kapı | Kâhin |
|---|---|---|
| Yerel DNS ve HTTP | `calistir_dalga35_dns`, `calistir_dalga35_http` | [DNS](../tests/qemu/dalga35_dns_kahin.py), [HTTP](../tests/qemu/dalga35_http_kahin.py) |
| Sembolik bağ, izleme, bulma ve sıralama | `calistir_dalga35_bag`, `calistir_dalga35_izle`, `calistir_dalga35_bul` | [Bağ](../tests/qemu/dalga35_bag_kahin.py), [izleme](../tests/qemu/dalga35_izle_kahin.py), [bulma ve sıralama](../tests/qemu/dalga35_bul_kahin.py) |
| İşler ve Tab | `calistir_dalga35_is`, `calistir_dalga35_tab` | [İşler](../tests/qemu/dalga35_is_kahin.py), [Tab](../tests/qemu/dalga35_tab_kahin.py) |
| Dosya yöneticisi, resim ve metin düzenleme | `calistir_dalga35_gezgin`, `calistir_dalga35_resim`, `calistir_dalga35_duzenle` | [Dosya yöneticisi](../tests/qemu/dalga35_gezgin_kahin.py), [resim](../tests/qemu/dalga35_resim_kahin.py), [düzenleyici](../tests/qemu/dalga35_duzenle_kahin.py) |
| ZIP ve ARM seri kabuğu | `calistir_dalga35_zip`, `calistir_dalga35_arm_parite` | [ZIP](../tests/qemu/dalga35_zip_kahin.py), [ARM](../tests/qemu/dalga35_arm_parite_kahin.py) |
| x86 9P okuma, yazma ve dizin işlemleri | `calistir_dalga33_x86 DALGA33_X86=9p` | [9P](../tests/qemu/dalga33_9p_kahin.py) |
| GOP masaüstü ve iki terminal | `calistir_dalga33_x86 DALGA33_X86=pencere` ve `terminal` | [Masaüstü](../tests/qemu/dalga33_pencere_kahin.py), [terminal oturumları](../tests/qemu/dalga33_terminal_kahin.py) |
| Şifreli ext2 ve FAT32 | `calistir_dalga33_x86 DALGA33_X86=sifreli` ve `sifreli_fat` | [Ext2](../tests/qemu/dalga33_sifreli_kahin.py), [FAT32](../tests/qemu/dalga33_sifreli_fat_kahin.py) |
| İstem ve betik kitaplıkları | `calistir_dalga33_x86 DALGA33_X86=istem` ve `kitaplik` | [İstem](../tests/qemu/dalga33_istem_kahin.py), [kitaplık](../tests/qemu/dalga33_kitaplik_kahin.py) |
| Ondalık hesap ve biçimleme | `calistir_dalga33_x86 DALGA33_X86=bicim` | [Hesap ve biçim](../tests/qemu/dalga33_bicim_kahin.py) |
| Etiketli notlar ve takvim etkinlikleri | `calistir_dalga33_x86 DALGA33_X86=notlar` ve `takvim` | [Notlar](../tests/qemu/dalga33_notlar_kahin.py), [takvim](../tests/qemu/dalga33_takvim_kahin.py) |
| ARM 9P ve çoklu bekleme | `calistir_dalga33_arm DALGA33_ARM=io` | [ARM G/Ç](../tests/qemu/dalga33_arm_io_kahin.py) |
| ARM ext3, kilit ve sinyal | `calistir_dalga33_arm DALGA33_ARM=fs` | [ARM JBD ve EL0](../tests/qemu/dalga33_arm_fs_kahin.py) |
| ARM RAMFB masaüstü | `calistir_dalga33_arm DALGA33_ARM=masaustu` | [ARM ekran ve tablet](../tests/qemu/dalga33_arm_masaustu_kahin.py) |

| Örnek | Kapı | Kâhin |
|---|---|---|
| Oturum, borular, metin araçları, betik koşulları ve argümanlar | `calistir_bm_x86_boru` | [boru_kahin.py](../tests/qemu/boru_kahin.py) |
| Dizin ağacı, Türkçe ad, `find`, `cp -r`, `du`, `df` | `calistir_bm_x86_ramdisk` | [ramdisk_kahin.py](../tests/qemu/ramdisk_kahin.py) |
| Düzenleyicide pano, belgeler, geri alma, kaydetme ve çıkma | `calistir_bm_x86_duzenle` | [duzenle_kahin.py](../tests/qemu/duzenle_kahin.py) |
| Ekran geçmişi ve hata rengi | `calistir_x86_erken_gop` | [gop_konsol_kahin.py](../tests/qemu/gop_konsol_kahin.py) |
| USB ve PS/2 klavyeyle satır düzenleme ve arama | `calistir_x86_kabuk_gecmisi` | [kabuk21_kahin.py](../tests/qemu/kabuk21_kahin.py) |
| Arka plan, iş durumu, ön plan, sonlandırma ve Slirp adresi | `calistir_bm_x86_cok_surec_arka` | [is_kahin.py](../tests/qemu/is_kahin.py) |
| HTTP istemcisi, sunucu, 404 ve Ctrl+C | `calistir_bm_x86_http` | [ag_http_kahin.py](../tests/qemu/ag_http_kahin.py) |
| Yerel paket deposu, SHA-256 ve kaldırma | `calistir_bm_x86_paket` | [ag_paket_kahin.py](../tests/qemu/ag_paket_kahin.py) |
| ARM seri yönlendirme, düzenleyici, betik ve iş denetimi | `calistir_kem_os_arm_ag` | [arm_kabuk_parite.py](../tests/qemu/arm_kabuk_parite.py) |
| FAT32 denetimi ve sahipsiz küme onarımı | `make -f tests/drivers/Makefile.drivers calistir_fsck_qmp` | [fsck_qmp.py](../tests/drivers/fs/fsck_qmp.py) |
| USB seri okuma ve yazma | `make -f tests/drivers/Makefile.drivers calistir_seri_qmp` | [seri_qmp.py](../tests/drivers/usb/seri_qmp.py) |
| Süreç durumu, CPU payı ve bellek | `make -f tests/drivers/Makefile.drivers calistir_ps_qmp` | [ps_qmp.py](../tests/drivers/uygulama/ps_qmp.py) |
| Derin ve uzun yollar, taşıma, ilerleme ve FAT32 damgaları | `calistir_dalga25 DALGA25_KAPI=yol`, `tasi`, `saat` | [dalga25_dosya.py](../tests/drivers/fs/dalga25_dosya.py) |
| USB tekerleği, konsol araması, `.kabukrc` ve ekran kipi | `calistir_dalga25 DALGA25_KAPI=gecmis`, `klavye`, `ekran` | [dalga25_ekran.py](../tests/drivers/ekran/dalga25_ekran.py) |
| DNS önbelleği ve MIME başlıkları | `calistir_dalga25 DALGA25_KAPI=dns`, `http` | [ag_dns_kahin.py](../tests/qemu/ag_dns_kahin.py), [ag_http_kahin.py](../tests/qemu/ag_http_kahin.py) |
| İki konuk arasında aktarım ve disk karşılaştırması | `calistir_bm_x86_ag_iki` | [ag_iki_konuk.py](../tests/qemu/ag_iki_konuk.py) |
| Kalıcı takma ad ve KEMGU anahtar kelime rengi | `calistir_dalga25 DALGA25_KAPI=takma`, `renk` | [dalga25_ekran.py](../tests/drivers/ekran/dalga25_ekran.py) |
| İçerik arama ve sonuç sınırı | `calistir_bm_x86_program15` | [program15_kahin.py](../tests/qemu/program15_kahin.py) |
| ext2 bağlama, listeleme ve okuma | `calistir_ext2_vfs` | [ext2_vfs_kahin.py](../tests/drivers/fs/ext2_vfs_kahin.py) |
| Komut ve aritmetik ikamesi, işlev, zincir ve burada-belge | `calistir_dalga27_kabuk DALGA27_KABUK=ikame`, `islev`, `zincir` | [dalga27_kabuk.py](../tests/drivers/dalga27_kabuk.py) |
| 32 TCP istemcisi ve arayüz sayaçları | `calistir_dalga27_tcp32`, `calistir_dalga27_istatistik` | [dalga27_tcp32_kahin.py](../tests/qemu/dalga27_tcp32_kahin.py), [dalga27_istatistik_kahin.py](../tests/qemu/dalga27_istatistik_kahin.py) |
| İki konukta UDP sohbeti | `calistir_dalga27_sohbet` | [dalga27_sohbet_kahin.py](../tests/qemu/dalga27_sohbet_kahin.py) |
| ARM FAT32 yazma ve salt okunur aygıt | `calistir_dalga27_arm_fat32` | [arm_fat_kahin.py](../tests/qemu/arm_fat_kahin.py) |
| ARM NVMe PCI BAR ve iki sektör DMA okuması | `calistir_dalga27_arm_nvme` | [arm_nvme_kahin.py](../tests/qemu/arm_nvme_kahin.py) |
| GOP açılış evreleri ve kalıcı hata | `calistir_dalga27_acilis_ekran` | [dalga27_acilis_ekran.py](../tests/qemu/dalga27_acilis_ekran.py) |
| ARM ICMP ve HTTP dosya indirme | `calistir_dalga27_arm_ag` | [dalga27_arm_ag_kahin.py](../tests/qemu/dalga27_arm_ag_kahin.py) |
| ext2 yazma ve büyük dosya | `calistir_dalga28_ext2`, `calistir_dalga28_ext2_dizin` | [ext2_yaz_kahin.py](../tests/drivers/fs/ext2_yaz_kahin.py) |
| ARM ext2 ve sembolik bağlantılar | `calistir_dalga28_arm_ext2` | [dalga28_arm_ext2_kahin.py](../tests/qemu/dalga28_arm_ext2_kahin.py) |
| Döngü, koşul ve ortam | `calistir_dalga28_betik`, `calistir_dalga28_ortam` | [dalga28_betik_kahin.py](../tests/qemu/dalga28_betik_kahin.py), [dalga28_ortam_kahin.py](../tests/qemu/dalga28_ortam_kahin.py) |
| USTAR, gzip ve tar.gz | `calistir_dalga28_arsiv`, `calistir_dalga28_gzip`, `calistir_dalga28_targz` | [dalga28_targz_kahin.py](../tests/qemu/dalga28_targz_kahin.py) |
| NTP, HTTP PUT ve TCP/UDP uçları | `calistir_bm_x86_ntp`, `calistir_bm_x86_http`, `calistir_bm_x86_ag_arac` | [ag_ntp_kahin.py](../tests/qemu/ag_ntp_kahin.py), [ag_http_kahin.py](../tests/qemu/ag_http_kahin.py), [ag_arac_es.py](../tests/qemu/ag_arac_es.py) |
| Sayfalayıcı ve CSV | `calistir_dalga28_daha`, `calistir_dalga28_tablo` | [dalga28_daha_kahin.py](../tests/qemu/dalga28_daha_kahin.py), [dalga28_tablo_kahin.py](../tests/qemu/dalga28_tablo_kahin.py) |
| gzip yazma, ext2 sayaç denetimi, ARM izleme | `calistir_dalga28_gzip_yaz`, `calistir_dalga28_ext2_fsck`, `calistir_dalga28_arm_izleme` | [gzip yazma](../tests/qemu/dalga28_gzip_yaz_kahin.py), [ext2 denetimi](../tests/qemu/dalga28_ext2_fsck_kahin.py), [ARM izleme](../tests/qemu/dalga28_arm_izleme_kahin.py) |

Dalga 29 örneklerinin iki derleyicideki QEMU kapılarını ve örnek
denetimini birlikte çalıştırın.

```sh
make -f tests/drivers/Makefile.drivers test_dalga29
```

`calistir_dalga28_*` kapılarını `make -f tests/drivers/Makefile.drivers`
ile çalıştırın.

Dalga 25 kapıları için `make -f tests/drivers/Makefile.drivers`
ile tablodaki `calistir_dalga25 DALGA25_KAPI=...` hedefini
ve senaryoyu seçin.

## Dalga 30 ağ, dosya sistemleri ve kabuk örnekleri

Ağ sunucularını yalıtılmış QEMU Ethernet hattında çalıştırın.
DHCP komutunu ayrı sunucu konuğuna girin. Bu örnekte sekiz
saniyelik kiraların adres havuzu `192.0.2.40` ile başlar.

<!-- dalga30-kapi: tests/qemu/dalga30_dhcp_kahin.py -->
```text
ag dhcp sunucu 192.0.2.40 8
```

DNS kayıt dosyasında her satır `ad A IPv4` veya `ad AAAA IPv6`
biçimindedir. Sunucu dosyadaki adlara yetkili yanıt verir ve
özyinelemeyi kapalı tutar.

<!-- dalga30-kapi: tests/qemu/dalga30_dns_kahin.py -->
```text
ag dns sunucu /diskler/usb0p2/veri/dns.txt
```

`--cgi` ile seçilen dizindeki güvenilir `.ks` dosyaları
`/cgi/<betik>` altında `echo` ve `bekle` çalıştırabilir.
İstek parametreleri betiğe aktarılmaz. Çıktı 4 KiB ve
çalışma süresi bir saniye ile sınırlıdır. CGI kipinde PUT kapalıdır.

<!-- dalga30-kapi: tests/qemu/dalga30_cgi_kahin.py -->
```text
sunucu http /diskler/usb0p2/bin --cgi /diskler/usb0p2/veri
```

Aşağıdaki oturumda QEMU CD-ROM AHCI port 2'ye bağlıdır.
ISO9660 ve küçük FAT imajları salt okunur bağlanır.
`bagla fat` ham FAT12 imajı ve FAT16 bölümü kabul eder.
ZIP okuma saklı ve deflate girdilerinin CRC32 değerini denetler.

<!-- dalga30-kapi: tests/qemu/dalga30_iso_kahin.py -->
```text
bagla iso 2 /mnt/cd
ls /mnt/cd/alt
```

<!-- dalga30-kapi: tests/qemu/dalga30_fat_kahin.py -->
```text
bagla fat usb1 /mnt/fat12
bagla fat nvme0p1 /mnt/fat16
```

<!-- dalga30-kapi: tests/qemu/dalga30_zip_kahin.py -->
```text
arsiv liste girdi.zip
arsiv ac girdi.zip
```

USB CDC-ECM arayüzü DHCP ile adres alır. Aşağıdaki örnekte
eş, QEMU ağındaki yerel HTTP dosyasını sunar.

<!-- dalga30-kapi: tests/qemu/dalga30_usbnet_kahin.py -->
```text
ping 192.0.2.1 1 0 1000
bagla --yazilabilir usb0p2
indir http://192.0.2.1:8016/veri.bin /diskler/usb0p2/veri.bin
```

Alt+F1 ile Alt+F4 arasında dört x86 konsolunu seçin. Her konsol
kendi ortamını, geçmişini ve ekran konumunu saklar.
Shift+PageUp geçmiş ekranı açar. Bu tuşlar sanal konsolun
QMP ekran kâhininde ölçülür.

Diziler sıfırdan başlayan indis kullanır. Aşağıdaki satırları
bir `.ks` dosyasına kaydedin. Döngü, dizi öğelerini sırayla
`x` değişkenine verir.

<!-- dalga30-kapi: tests/qemu/dalga30_dizi_kahin.py -->
```text
d=(a b c)
echo ${d[1]}
echo ${#d[@]}
echo ${d[@]}
için x içinde ${d[@]} { echo dizi-$x }
```

`dön N` işlevi bitirir ve çağıran kabukta `$?` değerini
ayarlar. Ctrl+C tuzağına durum 130 gelir.
`tuzak INT -` INT tuzağını kaldırır.

<!-- dalga30-kapi: tests/qemu/dalga30_tuzak_kahin.py -->
```text
tuzak INT echo kesildi-$?
tuzak INT -
tuzak CIKIS echo dogru-cikis
kapat
```

`iken oku` her giriş satırını değişkene verir. Son satır
satır sonu olmadan da işlenir. Örnekte `parca.txt` önceden
hazırlanmıştır.

<!-- dalga30-kapi: tests/qemu/dalga30_oku_kahin.py -->
```text
iken oku s { echo ok; echo gec } < parca.txt
```

`ozet` SHA-256 ve MD5 özetini dosya adıyla gösterir.
Base64 dönüştürme sonucu bir hedef dosyaya yazılabilir.

<!-- dalga30-kapi: tests/qemu/dalga30_ozet_kahin.py -->
```text
base64 kodla veri.bin kod.b64
base64 coz kod.b64 sonuc.bin
```

`takvim` RTC'nin bulunduğu günü köşeli ayraç içine alır.
`tarih -I` ISO tarih, `tarih +biçim` özel tarih üretir.

<!-- dalga30-kapi: tests/qemu/dalga30_takvim_kahin.py -->
```text
takvim
takvim 2 2100
tarih -I
tarih +%d/%m/%Y %%
```

`takvim etkinlik ekle` RTC takviminde gelecekteki bir tarih, saat ve
başlık alır. `takvim etkinlik listele` bekleyen etkinlikleri gösterir.
Saat gelince `HATIRLATMA` satırı başlığı gösterir ve etkinliği
kuyruktan çıkartır. Etkinlikler kabuk oturumundaki 16 zamanlanmış iş
yuvasını paylaşır. `zamanla iptal` ile numaralı etkinlik silinebilir.

<!-- dalga33-kapi: tests/qemu/dalga33_takvim_kahin.py -->
```text
takvim etkinlik ekle 2024-03-01 08:00:00 Ders
takvim etkinlik listele
zamanla iptal 1
```

`bul` ile ad, tür, boyut ve değiştirme zamanını birlikte süzün.
`-ad` yıldız ve soru işareti desenlerini kabul eder. `-tur f` normal
dosyaları, `-tur d` dizinleri seçer. `+1024`, 1024 bayttan büyük
girdileri seçer. `-yeni` eşikten kesin olarak daha yeni girdileri
döndürür.

<!-- dalga35-kapi: tests/qemu/dalga35_bul_kahin.py -->
```text
bul /mnt/agac -ad *.txt -tur f -boyut +32
bul /mnt/agac -tur d -ad *.txt
```

<!-- dalga30-kapi: tests/qemu/dalga30_bul_kahin.py -->
```text
bul /mnt/a -tip f -boyut +1024 -yeni /mnt/a/esik.txt
```

ARM virtio-net konuğunda `ag adres` IPv6'yı başlatır. Bir
yönlendirici duyurusu gelirse DAD sonrasında SLAAC adresi
görünür. Aşağıdaki `ping6` komutu QEMU eşinin link-local
adresine yönelir.

<!-- dalga30-kapi: tests/qemu/dalga30_arm6_kahin.py -->
```text
ag adres
ping6 fe80::51:59ff:fe17:1
```

ARM TCP, pencere ölçeğini, zaman damgalarını ve seçici onayı
(SACK) eşle bağlantı açılırken anlaşır. Bağlantı kurulunca
eski zaman damgalı veri PAWS denetiminden geçemez.
`ag tcp dinle` yankı portu 9001'i açar. ARM kabuğu bu porttaki
etkin bağlantıyı yuva 1 olarak gösterir. `ag tcp olcek kapat`
ve `ag tcp olcek ac` açılacak bağlantıların ölçek teklifini değiştirir.

<!-- dalga32-kapi: tests/qemu/dalga32_arm_tcp_kahin.py -->
```text
ag tcp dinle
ag tcp liste
ag tcp 1
ag tcp olcek kapat
ag tcp olcek ac
```

ARM RAMFB ile `ekran ciz` x86 çizim örneğinin piksellerini
üretir. `ekran olcek 1` ekranı temizleyip metin ölçeğini sıfırlar.
Bir virtio-sound çıkışı varken `cal` PCM WAV çalar.

<!-- dalga30-kapi: tests/qemu/dalga30_armmedya_kahin.py -->
```text
ekran ciz
ekran olcek 1
cal SES/IYI.WAV 75
```

### Dalga 30 ek işlemler

Statik FAT dosyalarını sunarken `Last-Modified` GMT tarihini
verir. Aynı tarihle yapılan `If-Modified-Since` isteği
gövdesiz 304 alır. ISO9660 bağlama, Joliet tanımlayıcısı
varsa uzun adları kullanır.

<!-- dalga30-kapi: tests/qemu/dalga30_joliet_kahin.py -->
```text
bagla iso 2 /mnt/cd
cat /mnt/cd/Bir_Uzun_Dosya_Adi_Joliet.tar
```

ZIP arşivi varsayılan olarak saklı yazılır. `--deflate`
sabit Huffman sıkıştırmasını seçer.

<!-- dalga30-kapi: tests/qemu/dalga30_zipyaz_kahin.py -->
```text
arsiv olustur sakli.zip --sakli girdi.bin bos.txt
arsiv olustur deflate.zip --deflate girdi.bin bos.txt
arsiv liste deflate.zip
```

Ctrl+Shift+C geçerli giriş satırını kopyalar. Alt+F1–F4
ile başka konsola geçip Ctrl+Shift+V ile imlecin konumuna
ekleyin. QMP pano kâhini Türkçe biçimi ve diğer konsoldaki
imlecin korunduğunu denetler.

`tablo --suz N deger` N numaralı sütunda tam eşleşen
satırları seçer. `--toplam N` filtrelenmiş sayısal sütunu
toplar ve birden çok kez verilebilir. Boş sayısal hücre
sıfır sayılır. Toplamlar üç ondalık basamakla yazılır.

<!-- dalga30-kapi: tests/qemu/dalga30_tablo_kahin.py -->
```text
calistir tablo.elf veri.csv --suz 2 izmir --toplam 3 --toplam 4 --sirala 1
```

### Betik izleme ve hata konumu

`calistir -x` yürütülen kaynak komutlarını fiziksel satır numarasıyla
gösterir. Fiziksel satır numarası boş satırları, yorumları ve
burada belge gövdesini sayar. İç içe betikte hata iç dosyanın
satırına işaret eder. `hata_durdur` çalıştığı betikte ilk hatada
yürütmeyi keser. Hemen sonraki kabuk komutunda `echo $?`
çıkış kodunu gösterir.

<!-- dalga31-kapi: tests/qemu/dalga31_betik_kahin.py -->
```text
calistir -x /ev/veri/iz.ks
calistir -x /ev/veri/dur.ks
calistir -x -e /ev/veri/dis.ks
```

### Düzenleyicide onaylı değiştirme

x86 düzenleyicisinde `Ctrl+H` aranan metni ve yeni metni alır.
`2` bütün eşleşmeleri tek adımda değiştirir. `3` eşleşmeleri
baştan sona gösterir. `E` etkin eşleşmeyi değiştirir, `H`
atlar, Esc kalan eşleşmeleri olduğu gibi bırakır.
Onaylanan her değiştirme ayrı bir geçmiş adımıdır. Esc ile
komut alanını açıp `u 2` ile iki adımı geri alın veya `y 2`
ile iki adımı yineleyin. Ctrl+Z ve Ctrl+Y tek adım işler.

<!-- dalga31-kapi: tests/qemu/dalga31_duzelt_kahin.py -->
```text
calistir /ev/bin/duzenle.elf /ev/veri/duz.txt
```

### Yılan

`/ev/bin/yilan.elf` kuruluysa `yilan` oyunu açar. Enter
başlatır. Yön tuşları yılanı döndürür. Her yem bir puan
kazandırır. Duvara veya gövdeye çarpınca Enter yeni bir oyun
başlatır. Q ve Esc kabuğa döner.
En yüksek skor kullanıcının ev dizininde `.yilan-rekor`
dosyasına yazılır ve sonraki açılışta ekranda gösterilir.

<!-- dalga31-kapi: tests/qemu/dalga31_rekor_kahin.py -->
```text
yilan
```

ARM'da `yilan` RAMFB ekranını ve seri terminalin yön tuşlarını
kullanır. ARM oturumunda da rekor kullanıcının evine yazılır.

<!-- dalga32-kapi: tests/qemu/dalga32_arm_medya_kahin.py -->
```text
yilan
```

### Ses tonu

`ton` 20–10000 Hz aralığında bir sinüs üretir. Süreyi
10–5000 milisaniye arasında verin. x86 AC97, ARM ise
virtio-sound aygıtından çalar.

<!-- dalga31-kapi: tests/qemu/dalga31_ton_kahin.py -->
```text
ton 750 250
```

ARM virtio-sound örneği

<!-- dalga32-kapi: tests/qemu/dalga32_arm_ton_kahin.py -->
```text
ton 750 250
```

### Zamanlanmış işler

`zamanla` komutu verilen dakika geçince bir kez yürütür. Dakika
en çok iki ondalık basamak alır. Komut ilk kaydedildiği dizinde,
oturumun yürütme anındaki ortamıyla çalışır. Oturum kapanınca
bekleyen işler silinir. Aynı oturumda 16 iş bekleyebilir.

<!-- dalga31-kapi: tests/qemu/dalga31_zaman_kahin.py -->
```text
zamanla 0.01 echo vakit
zamanla listele
zamanla iptal 2
```

### Yük altında ölçümlerin okunması

Dalga 50, yerel Spark'ta iki CPU'ya sabitlenmiş kapıları iki TCG yük
konuğuyla gözledi. TCP 1 MiB'lik çift yönlü aktarım, kapanıştan sonra
yeniden pencere ilanı kaldırıldığında 50 turun tamamında geçti.
ARM dosya tanımlayıcıları ana dalın güncel sürümünde yük altında
on tur geçti.

SMP taramasında kayıp sayaç, iş toplamı farkı ve FIFO bozulması doğruluk
hatasıdır. Aşırı abonelikte ilerleme süresi ayrı raporlanır. Normal
koşuda SMP süre sınırları kapıdır. Açılış süresi bir başarım ölçümüdür.
Yük taraması her iki derleyicinin konak ve konuk medyanlarını
karşılaştırılabilir süre olarak yazar. Normal takımın açılış eşiği
ayrıca uygulanır. Ayrıntılar `docs/drivers/codex50_bulgular.md`
ve `docs/drivers/codex50_ilerleme.md` dosyalarındadır.

### x86 hesapları ve disk araçları

Kurulu x86_64 masaüstünde `Super+L` ekranı kilitler.
Kilit ekranında F2, çalışan masaüstünü beklemeye alır ve yerel giriş
ekranını açar. Başka bir hesabın parolasını girerek onun masaüstüne
geçin. İlk hesaba tekrar girince aynı masaüstü kaldığı yerden sürer.
Bekleyen işler başlatıldıkları hesabın kullanıcı kimliğini korur.

Hesap tablosu yokken yerel kabukta ilk hesap eklenebilir.
`kullanici listele` kimlik alanlarını gösterir. Parola
özetleri ve tuzlar sistem veri bölümünde saklanır.
`kullanici ekle ada 1000 100` yazılabilir veri bölümünde
`/ev/ada` oluşturur. Son argümanla mevcut bir dizin seçilebilir.
Hesap silinince ev dizini ve dosyaları korunur.

<!-- dalga31-kapi: tests/qemu/dalga31_kullanici_kahin.py -->
```text
kullanici listele
kullanici sil bora
```

Ext2, dosya sahibini ve okuma, yazma, çalıştırma bitlerini saklar.
Örneğin `600` yalnız sahibine okuma ve yazma verir. Kabuk izin
hatasında `EACCES: izin reddedildi`, Dosyalar uygulaması ise
`İzin reddedildi` gösterir.

`kullanici yonetici ada 1` yerel hesabın yönetici bitini açar.
Aynı komutla `0` vermek kapatır. Altı alanlı eski kayıtlarda GID 0,
yönetici biti açık olarak okunur. Yönetici yetkisi `yonetici`
ile bir komut için kullanılır ve sistem günlüğüne yazılır. Kullanıcıların özel
belgelerini sahibi ve kip bitlerini saklayan ext2'de tutun. FAT veri
bölümü hesapların ev dizinlerini barındırabilir, ancak Unix sahipliği
ve kip bitleri ext2'ye aittir.

<!-- dalga31-kapi: tests/qemu/dalga31_izin_kahin.py -->
```text
kullanici ekle ada 1000 42 /ev
sahiplik 1000:42 /mnt/a/sahip
kip 600 /mnt/a/sahip
```

<!-- dalga31-kapi: tests/qemu/dalga31_giris_kahin.py -->
```text
giris ada
kimlik
cikis
```

`parola` açık hesaptaki parolayı değiştirir. Eski parolayı ve
ardından yeni parolayı iki kez gizli istemde yazın. Ardışık
beş başarısız giriş hesabı 30 saniye kilitler. Süre aynı
açılışta monoton saatle ölçülür ve diğer hesapları etkilemez.

<!-- dalga31-kapi: tests/qemu/dalga31_parola_kahin.py -->
```text
parola
```

<!-- dalga31-kapi: tests/qemu/dalga31_yonetici_kahin.py -->
```text
yonetici kimlik; kimlik
```

Boş QEMU disk imajında `bolumle olustur` 512 baytlık sektör
numarası ile uzunluk çiftlerini alır. Birincil ve yedek GPT
başlıkları ile bölüm tablosunu doğrulamak için `listele`
kullanın. Biçimleme komutları bağlı olmayan veri bölümü ister.

<!-- dalga31-kapi: tests/qemu/dalga31_bolumle_kahin.py -->
```text
bolumle olustur nvme0 2048 65536 131072 98304
bolumle listele nvme0
```

<!-- dalga31-kapi: tests/qemu/dalga31_bicimle_kahin.py -->
```text
bicimle fat32 nvme0p1
bicimle ext2 nvme0p2
```

`bolumle buyut` bölüm numarasını ve 512 baytlık sektör
cinsinden yeni toplam uzunluğu alır. Bölümü ayırdıktan sonra
yöneticinin aşağıdaki iki komutu sırayla çalıştırması, boş
alanı önce GPT bölümüne, sonra ext2'ye ekler. Örnekte bölüm
32.768 sektörden 65.536 sektöre çıkar. Ext2 temiz ve tek
gruplu olmalı. Yeni boyut mevcut grup sınırına sığmalı.

<!-- dalga31-kapi: tests/qemu/dalga31_buyut_kahin.py -->
```text
bolumle buyut nvme0 1 65536
ext2_buyut nvme0 1
```

`ayna kur` eş kapasiteli iki PCI VirtIO blok aygıtında ayna
kurar. İlk üyeden ikinciye kopyalar. `ayna durum` etkin
üyelerin bit maskesini gösterir. Ayrılan ilk üye yeniden
takıldıktan sonra `ayna esitle 0` güncel üyeden geri yükler.
`arka` ile eşitleme kabuk boşta kaldıkça sınırlı gruplar
halinde ilerler. `ayna durum`, hedef üye, kopyalanan sektör
sayısı ve toplam sektör sayısını gösterir. Ayna bu sırada
etkin üyeden okur ve yeni yazımları kabul eder.

<!-- dalga31-kapi: tests/qemu/dalga31_ayna_kahin.py -->
```text
ayna kur
ayna durum
ayna esitle 0
ayna esitle 0 arka
```

Dalga 31 kapılarını iki derleyiciyle çalıştırın.

```bash
make -f tests/drivers/Makefile.drivers test_dalga31
```

## Sistem çağrısı izi ve çekirdek günlüğü

x86 ön plan programının sistem çağrısı adı, üç argümanı ve dönüş
değeri `iz` ile görüntülenir. Örnekteki `izden`, çağrıları bilinen
bir test ELF'sidir.

<!-- dalga34-kapi: tests/qemu/dalga34_iz_kahin.py -->
```text
iz izden
```

`iz -c` her çağrı için adet ve çekirdek içinde harcanan
toplam süreyi mikrosaniye olarak verir. Zaman ölçeği yoksa TSC
çevrimlerini gösterir. 128 kayıt sınırı aşıldığında kayıp sayısı
ayrıca bildirilir.

<!-- dalga34-kapi: tests/qemu/dalga34_iz_kahin.py -->
```text
iz -c izden sayac
```

x86 çekirdek günlüğünde son açılış ve sürücü iletileri tutulur.
`gunluk` bütün düzeyleri, `gunluk uyari` uyarı ve hataları,
`gunluk hata` yalnız hata satırlarını gösterir.

<!-- dalga34-kapi: tests/qemu/dalga34_gunluk_kahin.py -->
```text
gunluk
gunluk uyari
gunluk hata
```

## Masaüstü sistem izleyicisi

x86_64 üzerinde üçüncü masaüstü kipi son 60 saniyeyi gösterir.
CPU etkin tik oranı, yönetilen çerçevelerin doluluk oranı ve ağ
alış/gönderiş toplamı saniyede bir örneklenir. Ağ grafiğinin
tam ölçeği 1 MiB/s'dir. Pencereyi sürükleyebilir, yeniden
boyutlandırabilir ve Esc ile kapatabilirsiniz.

<!-- dalga34-kapi: tests/qemu/dalga34_izleme_kahin.py -->
```text
baslat masaustu izleyici
```

## CSV hesap tablosu

`tablo` bir CSV dosyasını hizalar. `--hesapla` hücreleri
değerlendirir. `=A1+B2` iki hücreyi, `=TOPLA(A1:A5)` belirtilen
dikdörtgeni toplar. Satır numarası birden başlar. Üç ondalık basamak
desteklenir. Döngüsel ve dosya dışındaki başvurular hata verir.

`--kaydet` formülleri yeni CSV'ye yazıp sonucu ekranda gösterir.
Tırnaklı virgül, çift tırnak ve alan içi satır sonu korunur.
Sıralama ve süzme ile kaydetme ayrı komutlardır. En çok 32 sütun,
1.024 satır ve 64 KiB dosya işlenir.

<!-- dalga34-kapi: tests/qemu/dalga34_tablo_kahin.py -->
```text
tablo /ev/veri/hesap.csv --hesapla
tablo /ev/veri/hesap.csv --kaydet /diskler/usb0p2/kopya.csv
tablo /diskler/usb0p2/kopya.csv --hesapla
```

## Kelime avı

`kelime_avi` dört kelimeyi 10×10 harf ızgarasına yerleştirir.
Ok tuşlarıyla hareket edin, boşlukla kelimenin iki ucunu seçin.
Her kelime yalnız ilk kez harf sayısı kadar puan verir. Esc oyunu
kapatır. Aynı tohum aynı ızgarayı açar.

<!-- dalga34-kapi: tests/qemu/dalga34_kelime_kahin.py -->
```text
kelime_avi 5
```

ARM64 RAMFB üzerinde de ilk GIF karesi ve baseline JPEG
görüntülenir. `baslat masaustu izleyici` CPU, dinamik bellek havuzu ve
ağ grafiklerini açar. ARM64'te bellek yüzdesi çekirdeğin heap
bölgesine, CPU etkinliği açılan pencere boyunca bekleme
dışındaki sayaç farkına karşılık gelir. VirtIO tablet
pencereyi hareket ettirir. Seri uçtan Q veya Esc ile çıkılır.

<!-- dalga34-kapi: tests/qemu/dalga34_arm_medya_kahin.py -->
```text
baslat masaustu izleyici
```

### Görüntü biçimi örnekleri

x86_64 GOP ve ARM64 RAMFB görüntüleyicileri dosya imzasından
PNG, GIF87a, GIF89a ve baseline JPEG biçimlerini tanır. GIF'in
ilk karesi açılır. JPEG'de gri, 4:4:4 ve 4:2:0 örnekleri desteklenir.

<!-- dalga34-kapi: tests/qemu/dalga34_resim_kahin.py -->
```text
goster /ev/veri/gecis.gif
goster /ev/veri/renk420.jpg
```

`resim kaydet png` mevcut görüntüyü PNG olarak dışa aktarır.
PNG'nin alfa kanalı korunur. GIF'in ilk karesi görüntüleyicideki
siyah arka planla kaydedilir.

<!-- dalga34-kapi: tests/qemu/dalga34_png_kahin.py -->
```text
resim kaydet png /ev/veri/ham.bmp /diskler/usb0p2/bmp.png
```

`tablo --grafik` sayısal bir sütunun en çok 12 satırını
hesaplayıp sütun grafiği olarak açar. Artı ve eksi değerler
ortak sıfır çizgisinden uzanır. Esc veya Q pencereyi kapatır.

<!-- dalga34-kapi: tests/qemu/dalga34_tablo_grafik_kahin.py -->
```text
tablo /ev/veri/grafik.csv --grafik 2
```

## Gizli Hat ile aktarım

Bu eğitim protokolünde iki uç aynı kipi ve farklı rolleri seçer. Yeni
bir OTP defteri için yazılabilir USB veri bölümünde `gizli defter uret 4`
çalıştırın. A cihazına yalnız A.kgd, B cihazına yalnız B.kgd verin.
İki uç kendi veri bölümünde `/gizli` dizinini kullanır. PSK kipinde
`/gizli/hat.psk` her iki uçta aynı 16 bayt açık kimliği ve ardından
32 rastgele gizli baytı içerir. Anahtarı komut satırına yazmayın.

İmzalı PXE diski varsa FAT32 bölümü hem `/mnt/agram` hem `/ram` ile
erişilir. Gizli Hat kendiliğinden RAM'e geçmez. `gizli kok /ram/gizli`
geçici depoyu, `gizli kok usb` varsayılan veri bölümünü seçer. Her
değişiklikten sonra kipi yeniden seçin. `gizli durum` kökü gösterir.
RAM'de deney için geçici PSK kullanın. TFTP içeriği açık taşır.

Ağ adreslerini ayarladıktan sonra B üzerinde `gizli sec otp b` ve
`gizli dinle 6600` çalıştırın. A üzerinde `gizli sec otp a` ve
`gizli gonder 192.0.2.2 6600 Merhaba` ile bir ileti gönderin. PSK için
iki seçimde de `otp` yerine `psk` kullanın. Her dinleme tek aktarım alır.
`gizli durum` son sıra numarasını, ret sayaçlarını ve OTP'de kalan
yön baytlarını gösterir. İletiler 1–1024 bayt, dosyalar 1 bayt–1 MiB
olabilir. `gizli dosya 192.0.2.2 6600 /ev/ornek.bin` dosyayı gönderir.
Alıcı önceki `/gizli/mesaj.txt` veya `/gizli/alindi.bin` içeriğini
değiştirir. 64 KiB üzeri dosyalarda alindi.bin aynı boyda önceden
ayrılmış olmalıdır. Alıcıda sonucu ayrıca kontrol edin. Kesinti iki
defteri ayırırsa yeni çift üretin. Eski defteri geri yüklemeyin.

PSK ile karşı ucun yalnız son sıra, toplam ret ve son ret nedenini
görmek için B'de `gizli kabuk dinle 6600 durum`, A'da
`gizli kabuk 192.0.2.2 6600 durum` çalıştırın. Dinleme tek sorguya
izin verir. Başka komut, ek bağımsız değişken ve OTP reddedilir.
Sorgu dosyaları değiştirmez.

Hibrit deneyde her diske ayrı bir 32 baytlık ML-DSA-65 kimlik tohumu
`/gizli/kimlik.bin` olarak yerleştirin. Karşı ucun 1952 baytlık ham
açık anahtarını güvenilir bir kanaldan alın. `gizli guven ekle es /ev/es.pub`
tek eş kaydını değiştirir. Ekrandaki SHA-256 parmak izini karşı uçla
karşılaştırın. Her diskte yalnız bir güvenilen eş vardır. Ad 1–32 ASCII
harf, rakam veya kısa çizgiden oluşur. Dinleyicide `gizli --kip hibrit b`,
göndericide `gizli --kip hibrit a` çalıştırıp aynı dinle, gonder ve dosya
komutlarını kullanın. Kimlik denetimi başarısızsa aktarım durur.

## MAVLink yardımcı bilgisayarı

Kapalı QEMU deneyinde ARM64 kabuğunda `mavlink kopru 1 2 --kip psk`
veya `mavlink kopru 1 2 --kip otp` kullanın. İlk numara uçuş
benzeticisi, ikincisi telsizdir. Hatlar 1 ve 2 yer değiştirebilir.
Konsol PL011 üzerinde kalır. Virt makinesinde highmem kapalı ve
00:03.0 konumunda iki çıkışlı pci-serial-2x gerekir. Sistem FAT
bölümünde ayrı 32 rastgele baytlık `/gizli/mav.key` ve yalnız bu
deneye ayrılmış `/gizli/hat.psk` veya `/gizli/B.kgd` gerekir.
İki uçta saatler UTC olmalıdır. MAV UART HAZIR satırı aygıtı bildirir.
Uçuşa yönelik durum değişikliği desteklenmez. Komut yalnız kök
kullanıcı içindir.

x86 yer istasyonunda COM2 telsizdir. Önce usb0p2 veri bölümünü
yazılabilir bağlayın. İmza anahtarı aynı, OTP rolü A'dır. Yardımcı
bilgisayarda her deney için köprüyü yeniden açın. `mavlink izle`
on saniye telemetri gösterir. Tutum miliradyan, konum derecenin
on milyonda biri, yükseklik milimetredir. Son iki sütun sistem ve
bileşen kimliğidir. `mavlink izle --ham` açık baytları da konsola
yazar. Gizli veriyle kullanmayın. `mavlink komut 512 30` tutum
ister. 30 yerine 0, 1, 24, 33 veya 147 de seçilebilir.
`mavlink komut param` parametre listesi ister ve ilk PARAM_VALUE
geldiğinde döner. Seçenek verilmezse PSK kullanılır. OTP için sona
`--kip otp` ekleyin. Üç saniye doğrulanmış kayıt gelmezse köprü
komutları durdurur. Yeniden bağlanınca son telemetri iletilir.

### Birden çok araç ve bileşen

Yer istasyonunda `mavlink komut 512 30 --hedef 2 42` araç 2,
bileşen 42 için tutum ister. `--hedef` parametre okuma için de
geçerlidir. `--kip` en sonda olmalıdır. Varsayılan hedef 1/1'dir.
Köprü aynı uçuş hattından geçerli telemetri gönderen en çok 15
ek araç/bileşen çiftini oturum süresince öğrenir. Hedefin önce
telemetri göndermesi gerekir. Araç 255 yer istasyonuna ayrılmıştır.
Yayın adresi kullanılmaz. Başka bir bileşenin yanıtı isteği bitirmez.

### Şifreli telemetri kaydı

`mavlink izle --kaydet` için telsizden bağımsız, yeni bir defter çifti
hazırlayın. A kopyasını x86 veri bölümünde `/gizli/log.kgd` adıyla
saklayın. B kopyasını kayıt okuyacak kişiye güvenli yoldan verin.
Kayıt için her seferinde ayrı defter gerekir. Telsiz kipini seçmek
için gerekirse sona `--kip otp` ekleyin. Özet konsolda görülebilir.

En çok 60 KiB açık veri bellekte birikir. Dinleme sonunda
`/gizli/ucus.kgl` dosyasına yalnız şifreli KG1 kayıtları yazılır.
Önceki dosya değiştirilmez. Kopma veya kesinti halinde tam günlük
garantisi yoktur. Kayıtların 40 baytlık başlığı ve etiketi doğrulanmalı,
sıraları sıfırdan başlayıp eksiksiz ilerlemelidir. Açılan parçaların
birleşimi MLOG, küçük uçlu iki 32 bit sayı (12 bayt başlık dahil toplam
boy, paket sayısı) ve özgün MAVLink çerçeveleridir. Boy ve adet
uyuşmadan kayıt tam sayılmaz. Kimlik, sıra, şifreli içerik ve defter
tüketimi konakta bağımsız olarak yeniden hesaplanır.

## Kabuk komut başvurusu

`yardim` komut adlarını listeler. `yardim <komut>` aşağıdaki tablodan
üretilen açıklamayı gösterir. `calistir_bm_x86_belge15` tabloyu ve
gerçek QEMU seri çıktısını karşılaştırır.

| Komut | Kabukta gösterilen açıklama |
|---|---|
| `ls` | ls [yol] dizindeki adları gösterir. x86 ekranında ls --renk [yol] tür ve izinleri renklendirir. |
| `cd` | cd [yol] çalışma dizinini değiştirir. |
| `pwd` | pwd çalışma dizinini gösterir. |
| `daha` | daha dosya metni sayfalar. Boşluk ileri, b geri, / arama, n sonraki eşleşme, q çıkış. |
| `kelime_avi` | kelime_avi [tohum] harf ızgarasını açar. Oklar gezinir, boşluk iki ucu seçer, Esc çıkar. |
| `tablo` | tablo dosya.csv CSV sütunlarını hizalar. --hesapla formülleri değerlendirir, --kaydet yeni.csv formülleri CSV olarak korur. --sirala N sıralar. --suz N değer satırları süzer, --toplam N sayısal sütunu toplar. --grafik N sütun grafiğini açar. |
| `gzip` | gzip dosya [hedef] sabit Huffman ile yazar. Hedef verilmezse dosya.gz kullanılır. |
| `gzip_ac` | gzip_ac dosya.gz [hedef] sıkıştırmayı açar ve CRC32 değerini doğrular. |
| `arsiv` | arsiv liste ve arsiv ac tar, tar.gz ve ZIP okur. arsiv olustur hedef.tar kaynak... USTAR, hedef.zip ile saklı veya --deflate ile sabit Huffman ZIP yazar. |
| `zip` | zip [--deflate] &lt;arsiv.zip&gt; &lt;kaynak&gt; ... x86_64 ve ARM64'te dosyaları ZIP arşivine yazar. --deflate sabit Huffman ile sıkıştırır. |
| `unzip` | unzip &lt;arsiv.zip&gt; x86_64 ve ARM64'te saklı veya deflate üyeleri CRC-32 kontrolüyle geçerli dizine çıkarır. |
| `cat` | cat &lt;dosya&gt; içeriği ekrana yazar. |
| `echo` | echo &lt;metin&gt; satırı yazar. |
| `yaz` | yaz &lt;dosya&gt; &lt;metin&gt; dosya içeriğini değiştirir. |
| `cp` | cp [-r] &lt;kaynak&gt; &lt;hedef&gt; dosyayı veya -r ile dizini kopyalar. |
| `rm` | rm -r &lt;yol&gt; açılış verisi veya /ram altında bir ağacı siler. |
| `find` | find [yol] [-name desen] bir ağaçta ada göre arar. |
| `df` | df [yol] toplam, dolu ve boş küme ile küme bayt boyunu gösterir. |
| `du` | du [yol] bir ağacın ayrılmış baytlarını gösterir. |
| `stat` | stat &lt;yol&gt; 9P paylaşımında sekizlik kip, UID, GID, boyut ve üç zaman damgasını gösterir. |
| `dokun` | dokun &lt;unix-saniye&gt; &lt;yol&gt; yazılabilir 9P paylaşımında dosyanın içerik değişikliği zamanını belirtilen saniyeye ayarlar. |
| `mv` | mv &lt;kaynak&gt; &lt;hedef&gt; dosyayı taşır. |
| `sil` | sil &lt;dosya&gt; dosyayı siler. |
| `mkdir` | mkdir &lt;yol&gt; dizin oluşturur. |
| `rmdir` | rmdir &lt;yol&gt; boş dizini kaldırır. |
| `diskler` | diskler aygıtları ve bölümleri listeler. |
| `bagla` | bagla yaz &lt;bölüm&gt; veri bölümünü yazmaya açar. bagla ext2 &lt;bölüm&gt; /mnt/&lt;ad&gt; salt okunur bağlar. ext2-rw x86 ve ARM’da yazar. x86'da bagla fat32 &lt;bölüm&gt; /mnt/&lt;ad&gt; FAT32'yi salt okunur bağlar. x86 ve ARM'da bagla ext3 iç günlüğü oynatıp salt okunur bağlar. ext3-meta, temiz iç JBD günlüğüne kip ve sahiplik değişikliklerini yazar. ext4 ve FAT12/16 x86’da okunur. bagla iso, ISO9660 ve Joliet'i x86'da ATAPI portundan, ARM'da VirtIO bölümünden okur. bagla 9p &lt;etiket&gt; /paylasim x86 UEFI ve ARM virtio-mmio üzerinde paylaşım bağlar. x86 bagla 9p-ayir /paylasim, ARM ayir /paylasim ile ayırır. Konakta yazma açıksa paylaşımda yaz, mv ve sil çalışır. |
| `bag` | bag -s &lt;hedef&gt; &lt;ad&gt; yazılabilir ext2 bölümünde sembolik bağ oluşturur. |
| `okubag` | okubag &lt;ad&gt; ext2 sembolik bağının sakladığı hedefi yazdırır. |
| `izle` | izle &lt;yol&gt; dosyayı veya dizinin doğrudan girişlerini izler. izle -r &lt;dizin&gt; alt dizinleri de izler. izle oku olay kuyruğunu boşaltır, izle durdur izlemeyi bitirir (x86). |
| `konsol` | x86 kabuğunda konsol ara metin ekran geçmişinde arar. ARM'da konsol listele ve konsol sec 1–4 sanal konsolları yönetir. |
| `sync` | sync bekleyen disk yazılarını tamamlar. |
| `saat` | saat yerel saati gösterir. saat esitle [ipv4] NTP ile RTC’yi günceller. baslat saat canlı saati açar. |
| `calistir` | Programı veya .ks betiğini çalıştırır. -x betik adımlarını ve satır numaralarını yazar. -e betiği ilk hatada durdurur. |
| `hata_durdur` | İçinde çalıştığı betiğin kalanını ilk hatada durdurur. |
| `zamanla` | zamanla dakika komut bir iş ekler. zamanla listele bekleyenleri gösterir, zamanla iptal numara işi siler. |
| `ayarla` | ayarla AD=deger bir kabuk değişkeni tanımlar. $AD değerini, $? son çıkış kodunu verir. x86 ekranında ISTEM kabuk istemini belirler. |
| `koşul` | koşul -f ve -d dosya türünü sınar. = ve != metin, -eq -ne -lt -le -gt -ge sayısal karşılaştırma yapar. |
| `kosul` | koşul komutunun ASCII yazımı. |
| `dışa` | dışa AD=değer değişkeni alt süreçlerin ortamına ekler. |
| `disa` | dışa komutunun ASCII yazımı. |
| `ortam` | ortam kabuk değişkenlerini AD=deger biçiminde listeler. |
| `masa` | masa kayit ac veya kapat ile seri yönetici oturumunda oynatmayı yönetin. masa tus kod unicode durum degistirici ve masa fare x y dugme ile olay gönderin. |
| `ekran` | ekran ozet komutuyla çalışan masaüstünün GOP bölgelerini seri hatta ölçün. Yönetici gerekir. |
| `masaustu` | masaustu ac grafik oturumunu başlatır. Terminalde veya seri kabukta masaustu kapat grafik kabuğa döner. Alt+F1 uygulama menüsünü, tek başına Super masaüstü aramasını açar. Dosyalar ve Düzenle içinde Ctrl+Shift+O son dosyaları listeler. Super+F1 Masaüstü Yardım penceresini, Super+V son 20 pano kaydını açar. PrintScreen tam ekranı, Alt+PrintScreen etkin pencereyi kaydeder. Shift+PrintScreen fareyle alan seçer. PNG dosyaları /ev/Resimler altında oluşur. Son PNG panoya alınır ve Dosyalar içinde Ctrl+V ile yapıştırılır. Hesap makinesi ve Görev yöneticisi menüden açılır. Tanı açıkken Günlükler, ESP açılış kayıtlarını ve UDP durumunu gösterir. Görev çubuğundaki saate tıklayarak aylık takvimi açın. Super+Ok, odaktaki pencereyi yarım ekrana döşer. Yatay ve dikey okları birleştirince pencere çeyreğe yerleşir. Dosyalar içinde USB dizininde F3 diski güvenle çıkarır. Ayarlar'da F5 parlaklığı, F6 boşta ekran süresini değiştirir. |
| `kemgu` | kemgu derle [--ayikla] x.kem aynı dizine x.elf yazar. --ayikla işlev adlarını ekler. Var olan x.elf ve x.ll korunur. kemgu --ornekler dizin örnek kaynakları kurar. |
| `baslat` | baslat &lt;ad&gt; [argüman] program arar. Sona & eklenirse arka planda çalışır. baslat masaustu pencereleri, baslat masaustu terminal [1–16] terminal oturumlarını (Alt+Tab ile geçiş, başlığı çift tıklayarak büyütme), baslat masaustu terminal [1–8] --tam-ekran 1280×800 masaüstünü açar, baslat masaustu izleyici sistem grafiğini açar. baslat dosyalar --pencere [yol] dosya yöneticisini açar. Dosyayı dizin satırına sürüklemek taşır. Pencerenin sağ alt köşesi boyutlandırır. x86 görev çubuğu saat, ağ ve ACPI güç durumunu gösterir. ARM’da baslat masaustu oturum, RAMFB ve virtio-tablet ile masaüstünü açar. baslat masaustu ayarlar, RAMFB üzerinde Ayarlar panelini açar. |
| `oncelik` | oncelik &lt;1-16&gt; &lt;program&gt; [argüman] zaman dilimi ağırlığını ayarlar (x86). |
| `bekle` | bekle %N işin çıkış kodunu $? içine koyar. x86 kabuğu bekle &lt;pid&gt; biçimini de kabul eder. |
| `zaman` | zaman &lt;komut&gt; geçen süreyi ve komutun beklediği yeni süreç ağaçlarının kullanıcı süresini mikrosaniye olarak yazar (x86). |
| `isler` | isler arka plandaki işlerin numarasını ve durumunu listeler. x86'da süreç yuvası yeniden kullanılsa da son 16 tamamlanan işi gösterir. |
| `on` | on N işi ön plana alır ve çıkış kodunu toplar. Ctrl+Z ön plan işini duraklatır. |
| `arka` | arka N duraklatılan işi arka planda sürdürür. |
| `onplan` | onplan %N işi ön plana alır ve çıkış kodunu toplar. |
| `ps` | ps süreç durumlarını listeler. ps -kaynak CPU süresini, bellek baytını, açık tanıtıcıları ve ağırlığı ekler (x86). |
| `rota` | rota bağlı arayüzleri ve IPv4 yollarını gösterir. rota bak &lt;hedef&gt; en uzun öneki seçer. |
| `seri` | seri crlf ve seri lf konsol satır sonunu seçer. Konsolda Ctrl+U satırı temizler, Ctrl+C iptal eder, Tab tamamlar. seri USB aygıtını gösterir. seri oku veya seri yaz &lt;metin&gt; USB üzerinden, seri dosya &lt;yol&gt; yerleşik seri konsoldan aktarır. |
| `fsck` | fsck [--onar] &lt;bağlama noktası&gt; FAT32 zincirlerini denetler ve istenirse sahipsiz kümeleri boşaltır. ext2 boş blok ve inode sayaçlarını salt okunur denetler. |
| `dayanim` | x86 seri sayacını dayanim <sn> ile başlatın (1–86400 saniye), dayanim dur ile durdurun. |
| `top` | top yaklaşık 100 ms boyunca süreç başına CPU payını ve ayrılmış bellek baytını ölçer. ARM iş başına CPU payı ve çıktı baytı gösterir. |
| `sonlandir` | sonlandir &lt;pid&#124;%N&gt; süreci veya arka plan işini durdurur. |
| `oldur` | oldur -&lt;sinyal&gt; &lt;pid&gt; kabuk çocuğuna SONLANDIR, DURDUR, SURDUR veya KULLANICI1 gönderir (x86). |
| `sonuc` | sonuc en son toplanan çıkış kodunu gösterir. |
| `temizle` | temizle konsol ekranını siler. |
| `yardim` | yardim &lt;komut&gt; komutun kullanımını gösterir. |
| `kilavuz` | kilavuz konular dizini listeler, kilavuz ara &lt;metin&gt; tam metinde arar, ara --kok &lt;sözcük&gt; yaygın ekleri kırpar, kilavuz konu &lt;ad&gt; seçilen konuyu açar (x86). |
| `kapat` | kapat diskleri eşitler ve sistemi kapatır. x86 açık dosyaları da kapatır. ARM64 için PSCI 0.2 veya 1.0 gerekir. |
| `yeniden_baslat` | yeniden_baslat açık dosyaları kapatır, diskleri eşitler ve x86 sistemi yeniden başlatır. |
| `yenidenbaslat` | yenidenbaslat ve yeniden, yeniden_baslat komutunun önceki yazımlarıdır. |
| `islemci` | islemci: no, APIC, tik, ayrı süreç sayısı, boşta yüzde. |
| `donanim` | donanim rapor --json NVMe, AHCI, HDA ve I219 durumunu gösterir. donanim rapor ayrıntılı aygıt ve firmware bilgilerini listeler, /ev/donanim.txt dosyasına yazar. donanim rapor usb USB veri bölümüne donanim.txt yazar. donanim kaydet &lt;yol&gt; raporu yazar. donanim gonder &lt;ip&gt; &lt;port&gt; kaydı yollar. |
| `gunluk` | gunluk [bilgi&#124;uyari&#124;hata] x86 çekirdek iletilerini belirtilen düzeyden itibaren gösterir. UDP gönderimi için EFI ayarında ag_log_duzey aynı alt sınırı uygular. |
| `log` | log [sayfa] günlük halkasını gösterir. log kaydet &lt;yol&gt; dosyaya yazar. log gonder &lt;ip&gt; &lt;port&gt; bir anlık görüntü yollar. |
| `hassasiyet` | hassasiyet &lt;1..4&gt; fare hızını ayarlar. |
| `ciz` | baslat ciz çizgi, dikdörtgen, daire ve örnek metni çizer. Q ile çıkın. |
| `resim` | resim kucult, kirp, dondur ve aynala görüntüyü .bmp veya .png hedefe yazar. resim kaydet png kaynağı tam boyutlu PNG olarak kaydeder. |
| `goster` | goster &lt;BMP, PNG, GIF veya JPEG&gt; x86_64 üzerinde 24/32 bit BMP, PNG, ilk GIF karesi ve temel JPEG gösterir. BMP oklarla kaydırılır. x86 goster --pencere PNG, GIF ve JPEG için boyutlandırılabilir pencere açar. ARM RAMFB PNG, GIF ilk karesi ve temel JPEG gösterir. Q ile çıkılır. `goster --metin` düz metni, `goster --html` etiketleri ayıklanmış HTML metnini bir pencerede açar. |
| `bul` | bul &lt;yol&gt; -ad, -tur, -boyut ve -yeni ile girdileri süzer. baslat bul [-i veya -E] &lt;desen&gt; [dosya...] eşleşen satırları numaralandırır. |
| `hesapla` | baslat hesapla &lt;ifade&gt; parantez ve işlem önceliğiyle tam sayı hesaplar. |
| `duzenle` | .kem ve .ks sözdizimi renkleri. Ctrl+L satır numaraları, Esc ve n ile satıra git, Ctrl+F/B ara, Ctrl+I harf duyarlılığı, Ctrl+H tek/tümü/onaylı değiştir, Ctrl+G satır, Ctrl+Z/Y geri al/yinele, Esc u/y ile çoklu adım, Ctrl+Insert satırı kopyala, Ctrl+V yapıştır, Ctrl+O belge aç, Ctrl+T belge değiştir, Ctrl+S kaydet, Ctrl+Q çık. |
| `yilan` | Yılan oyununu x86 ve ARM RAMFB üzerinde açar, rekoru kullanıcı evinde saklar. Enter başlatır, oklar yönü değiştirir, Q veya Esc çıkar. |
| `dosyalar` | dosyalar: F5 kopyala, F6 taşı, F7 dizin oluştur, Delete sil, Q çık. |
| `bilgi` | bilgi süreyi, boş belleği, süreçleri, diskleri, kesmeleri ve giriş durumunu gösterir. |
| `kopyala` | kopyala &lt;kaynak&gt; &lt;hedef&gt; dosyayı aynı veya farklı bağlama noktasına kopyalar. |
| `kilitle` | x86 kilitle.elf programı kilitle paylasimli&#124;ozel &lt;yol&gt; &lt;ms&gt; ile dosya kilidini alır, verilen süre tutar ve çıkınca bırakır. Çakışmada çıkış kodu 1 olur. |
| `tasi` | tasi &lt;kaynak&gt; &lt;hedef&gt; dosyayı taşır veya adını değiştirir. |
| `kesme` | kesme sina vektör kayıt çakışmasını sınar. |
| `pci` | pci yapılandırma alanını ve BAR eşlemelerini gösterir. |
| `duzen` | duzen tr&#124;us düzeni seçer. Ctrl+Boşluk düzeni değiştirir. |
| `girdisay` | girdisay 1..20 PS/2 baytlarını sayar. Bu sürede yazılan giriş tüketilir. |
| `ag` | ag adres IPv4 ve IPv6 adreslerini, ag durum kirayı, ag sayac protokol sayaçlarını, ag baglantilar TCP ve UDP uçlarını, ag istatistik arayüz sayaçlarını gösterir. x86 ag phy Intel bağlantı durumunu, hızı ve çift yönlülüğü, RTL8139 için bağlantı durumunu bildirir. ag ntp &lt;ip&gt; saati eşitler. ag dhcp sunucu ve ag dns sunucu yerel ağa hizmet verir. ARM'da ag dhcp istemci kira alır. ag tcp liste x86 ve ARM bağlantı yuvalarını, ag tcp &lt;yuva&gt; Reno pencere ve tekrar değerlerini gösterir. x86 ag tcp nagle ve ag tcp gecikmeli, ac veya kapat ile yeni bağlantıları ayarlar. |
| `ping` | ping &lt;adres&gt; [adet [aralik_ms [zaman_asimi_ms]]] ICMP yanıtlarını ve RTT değerlerini ölçer. |
| `cozumle6` | cozumle6 &lt;ad&gt; &lt;DNS-IPv6&gt; bağlantı-yerel DNS eşinden AAAA kaydı okur. |
| `cozumle` | cozumle &lt;ad&gt; IPv4 adresini çözer ve yanıtı TTL süresince saklar. ag dns tcp &lt;IPv4&gt; çözümleyiciyi seçer, ag dns tcp kapat DHCP çözümleyicisine döner. cozumle --aaaa &lt;ad&gt; ve cozumle --ters &lt;IP&gt; seçilen TCP çözümleyicisinden AAAA ve PTR kaydı alır. |
| `nc` | nc &lt;adres&gt; &lt;port&gt; akışı standart girdiye ve çıktıya bağlar. nc -d &lt;port&gt; dinler. |
| `indir` | indir [--devam] [-k] &lt;url&gt; &lt;dosya&gt; HTTP gövdesini dosyaya yazar. x86_64 ve ARM64 HTTPS ile sertifika doğrulaması yapar. x86_64 aynı kökende kalıcı bağlantı kullanır. -k sertifika doğrulamasını kapatır ve uyarı verir. |
| `sunucu` | sunucu http &lt;dizin&gt; 8080 portunu, sunucu &lt;port&gt; &lt;dizin&gt; seçilen portu kullanır. HTTP/1.1 bağlantısı sonraki isteğe açık kalabilir. HTTP PUT üst sınırı 256 KiB. --cgi &lt;dizin&gt; kısıtlı betik uçlarını açar. Ctrl+C ile kapanır. |
| `guven` | guven ekle &lt;ca.pem&gt; kullanıcı güven deposuna CA sertifikası ekler. guven listele güvenilen CA kayıtlarının SHA-256 parmak izlerini yazar. |
| `tls` | tls dene &lt;ana_makine[:port]&gt; Doğrulanmış TLS sürümünü, şifre takımını, ALPN'yi ve sunucunun sunduğu sertifikaların ayrıntılarını gösterir. |
| `tftp` | tftp al &lt;ip&gt; &lt;uzak&gt; &lt;yerel&gt; indirir. tftp gonder &lt;ip&gt; &lt;yerel&gt; &lt;uzak&gt; gönderir. |
| `paket` | paket guncelle &lt;url veya dizin&gt; depoyu okur. liste, bilgi, kur ve kaldir paketleri yönetir. |
| `aktar` | aktar al &lt;URL&gt; &lt;dosya&gt; indirir. aktar ver &lt;port&gt; &lt;dizin&gt; HTTP sunar. |
| `takma` | takma ad=komut bir komut kısaltması tanımlar. $1–$9 argümanlara, $# argüman sayısına açılır. Argümansız çağrı kısaltmaları listeler. |
| `klavye` | klavye tr-q&#124;tr-f&#124;us düzeni seçer. Kurulu masaüstünde Ctrl+Alt+Boşluk düzeni değiştirir. |
| `profil` | profil baslat örneklemeyi açar. profil durdur ve profil oku örnekleri raporlar. |
| `geçmiş` | geçmiş komut geçmişini listeler. geçmiş ara metin eşleşen kayıtları gösterir. !n baştan, !-n sondan n. komutu yürütür. |
| `islev` | islev ad { ile işlevi tanımlayın. Ayrı satırdaki } gövdeyi kapatır. |
| `durum` | durum $x { a&#124;b) komut; *) komut; } ilk eşleşen kolu çalıştırır. |
| `eşleş` | durum komutunun diğer yazımı. |
| `oku` | oku AD klavyeden veya oku AD &lt; dosya ilk satırı okuyup AD değişkenine yazar. iken oku AD { komut } &lt; dosya satırları döngüde işler. |
| `kaynak` | kaynak betik.ks [argüman...] betiği geçerli ortamda çalıştırır ve işlevlerini kabuğa yükler. |
| `yerel` | yerel AD=deger bir işlevin yerel kabuk değişkenini atar. |
| `notlar` | notlar ekle &lt;başlık&gt; &lt;etiket&gt; &lt;metin&gt; bir not kaydeder. notlar listele [--markdown] [etiket] süzer ve isteğe bağlı olarak Markdown biçimlerini gösterir. notlar ara &lt;metin&gt; başlık, etiket ve içerikte arar. Uzun sorgularda .notlar.idx dizinini kullanır. |
| `hesap` | hesap &lt;ifade&gt; üç basamaklı sabit noktalı ondalık hesaplar. hesap --kayan &lt;ifade&gt; dokuz anlamlı basamaklı kayan nokta kullanır. |
| `kedi` | kedi [dosya] dosyayı veya standart girdiyi standart çıktıya kopyalar. |
| `say` | say [-lwc] [dosya] satır, kelime ve bayt sayılarını gösterir. |
| `ping6` | ping6 &lt;IPv6-adresi&gt; bağlantı-yerel eşi sınar. |
| `mavlink` | mavlink kopru 1 2 --kip psk veya otp ile ARM yardımcı bilgisayarını başlatır. Uçuş ve telsiz için farklı UART seçin. x86 üzerinde mavlink izle, mavlink komut 512 30 veya mavlink komut param kullanın. Hedef için --hedef 2 42 eklenebilir. mavlink izle --kaydet ayrı OTP defteriyle ucus.kgl yazar. |
| `gizli` | gizli kok /ram/gizli geçici diski, gizli kok usb varsayılanı seçer. gizli rastgele rapor ile güçlü kaynağı denetler. x86 üzerinde RDSEED veya RDRAND, ARM üzerinde RNDR veya virtio-rng kullanılır. Kaynak yoksa anahtar üretilmez. x86 üzerinde gizli defter uret &lt;MiB&gt; yeni USB veri dizininde /gizli/A.kgd ve B.kgd oluşturur. 1..63 MiB iki yön toplamıdır. Eksik çifti kullanmayın. gizli guven ekle &lt;ad&gt; &lt;pk-dosya&gt; tek eş kaydını değiştirir ve SHA-256 izini gösterir. gizli --kip hibrit a, gizli sec otp a veya gizli sec psk b ile kip ve taraf seçin. gizli dinle &lt;port&gt;, gizli gonder &lt;ip&gt; &lt;port&gt; &lt;metin&gt;, gizli dosya &lt;ip&gt; &lt;port&gt; &lt;yol&gt; ve gizli durum desteklenir. PSK ile tek sorgu için gizli kabuk dinle &lt;port&gt; durum ve gizli kabuk &lt;ip&gt; &lt;port&gt; durum kullanılır. |
| `ses` | ses cal &lt;wav&gt; ve ses ton &lt;hz&gt; &lt;ms&gt; HDA çıkışına çalar. ses dur seri konsoldan durdurur. ses seviye 0..100 düzeyi seçer. ses rapor her HDA kodeğinin adresini, yanıt durumunu, varsa satıcı ve ürün kimliğini ve seçilen çıkışı gösterir. ses dene AC97 veya HDA aygıtında 1 kHz sınama tonu çalar. ses kaydet &lt;dosya.wav&gt; &lt;100..2000 ms&gt; HDA girişini WAV olarak kaydeder. |
| `cal` | cal &lt;dosya.wav&gt; [0..100] bir PCM WAV dosyasını çalar. |
| `ton` | ton frekans süre, frekansı Hz, süreyi milisaniye olarak alır ve x86 AC97/HDA veya ARM virtio-sound çıkışında çalar. |
| `wc` | wc [-lwc] satır, kelime veya bayt sayar. |
| `head` | head [-n sayı] girdinin başındaki satırları gösterir. |
| `tail` | tail [-n sayı] girdinin sonundaki satırları gösterir. |
| `bas` | bas [-n sayı] [dosya] girdinin başındaki satırları gösterir. |
| `son` | son [-n sayı] [dosya] girdinin sonundaki satırları gösterir. |
| `kes` | kes [-d ayırıcı] -f alanlar [dosya] belirtilen alanları yazar. |
| `cevir` | cevir kaynak hedef standart girdideki baytları iki küme arasında eşler. |
| `sort` | sort (sirala) [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir. |
| `sirala` | sirala [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir. |
| `uniq` | uniq (tekil) [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir. |
| `tekil` | tekil [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir. |
| `tee` | tee [-a] [dosya...] standart girdiyi dosyalara ve standart çıktıya yazar. |
| `herbiri` | herbiri [-n adet] komut [argüman...] girdiyi gruplar halinde komutun argümanlarına aktarır. |
| `degistir` | degistir ifade veya degistir -f ifade_dosyasi [dosya] düzenli ifadeyle satır içi değiştirme yapar. Yedekte yakalama grubu numaralarını açar. |
| `alanla` | alanla [-F ayırıcı] -f ifade_dosyasi [dosya] bir alanı yazdırır veya sütunu toplar. |
| `iz` | iz [-c] komut [argüman...] x86_64 ön plan programının biten sistem çağrılarını, argümanlarını ve dönüş değerlerini yazar. |
| `grep` | grep &lt;desen&gt; düzenli ifadeyle eşleşen satırları gösterir. |
| `diff` | diff [-u] &lt;ilk&gt; &lt;ikinci&gt; iki dosyadaki satır farklarını gösterir. |
| `fark` | fark [-r] &lt;ilk&gt; &lt;ikinci&gt; birleşik farkı, -r ile alt dizinleri gösterir. |
| `ara` | ara [-niv] &lt;desen&gt; [dosya] eşleşen satırları gösterir. |
| `teshis` | teshis kabuk ve aygıt tanı bilgilerini işler. |
| `merhaba` | merhaba uygulaması ELF yürütme örneğidir. |
| `sohbet` | sohbet gonder/dinle &lt;yerel port&gt; &lt;eş IPv4&gt; &lt;eş port&gt; &lt;metin&gt; UDP ile bir mesaj çifti aktarır. |
| `dön` | dön N işlevi bitirir ve $? durumunu N olarak ayarlar. |
| `don` | dön komutunun ASCII yazımı. |
| `tuzak` | tuzak INT komut Ctrl+C işleyicisini, tuzak CIKIS komut kapanış işleyicisini kurar. - işleyiciyi kaldırır. |
| `ozet` | ozet sha256 veya ozet md5 dosya özetini gösterir. |
| `giris` | giris &lt;ad&gt; parolayı gizli istemde okuyup x86 veya ARM oturumu açar. |
| `parola` | Açık oturumun parolasını değiştirir. Eski parola ve yeni parolanın tekrarı gerekir. |
| `sifreli` | sifreli ac &lt;bölüm&gt; bir KEMGU şifreli bölümünü gizli parola ile açar. |
| `bildir` | bildir metin komutu, kabuk betiğinden aynı kullanıcının masaüstüne en çok 96 UTF-8 bayt gönderir. |
| `cikis` | Açık oturumu kilitler ve kabuk geçmişini, ortamını ve panosunu temizler. |
| `kimlik` | Geçerli hesap adı ile uid ve gid değerlerini gösterir. |
| `sahiplik` | sahiplik &lt;uid:gid&gt; &lt;yol&gt; yazılabilir ext2 dosyasının sahibini ve grubunu değiştirir. |
| `kip` | kip &lt;000-777&gt; &lt;yol&gt; yazılabilir ext2, ext3-meta veya 9P yolunun sekizlik erişim kipini değiştirir. |
| `yonetici` | Grup 0 üyeleri için tek yerleşik komutu yükseltir ve /sistem/yonetici.log dosyasına kaydeder. |
| `ayna` | İki PCI VirtIO diskinde ayna kurar. ayna durum etkin üyeleri ve arka plan ilerlemesini gösterir. ayna esitle numara arka, üyeyi arka planda günceller. |
| `bicimle` | bicimle fat32 veya ext2, bağlı olmayan veri bölümüne yeni dosya sistemi yazar. 4 KiB bloklu ext2 üst sınırı 128 MiB'dır. bicimle --metin &lt;biçim&gt; [değer...] metin ve sayıları biçimler. |
| `bolum` | bolum durum doğrulanmış KEMGU bölümünün yolunu, GUID değerini, boş ve dolu küme sayılarını gösterir. İç disklerde yalnız bu bölümün veri alanına yazılır. Kabul ve ret sayaçları tüm iç diskler içindir. Son boşaltma başarılı olduğunda o andaki kabul sayısını, hata durumunda -1 gösterir. |
| `bolumle` | bolumle listele &lt;aygıt&gt; GPT kopyalarını doğrular. bolumle olustur &lt;aygıt&gt; &lt;ilk LBA&gt; &lt;sektör&gt; çiftleriyle yeni GPT yazar. bolumle buyut &lt;aygıt&gt; &lt;no&gt; &lt;sektör&gt; bağlı olmayan veri bölümünün toplam uzunluğunu artırır. |
| `sistem` | sistem durum çalışma süresini, boş ve kullanılan 4 KiB sayfaları, komut sınırlarında görülen tepeyi, süreç, dosya tanıtıcısı, soket, ağ ve son çökme bilgilerini gösterir. sistem saat ilk örnekten beri TSC, HPET ve RTC sürelerini ve RTC’ye göre önerilen düzeltmeyi ms olarak verir. Saati değiştirmez. |
| `cokme` | cokme rapor tanı ESP’sinde saklanan son panik nedenini, yazmaçları ve günlük sonunu yöneticiye gösterir. |
| `kur` | kur dogrula kurulu EFI, ayar ve çekirdek imzalarını denetler. kur --liste iç disk adlarını ve 512 baytlık sektör sayılarını gösterir. kur [--sifreli] &lt;nvmeN veya sataN&gt; --evet USB veya ağ kurulum ortamından iç diske kurar. --sil mevcut bölümleri kaldırmadan önce SIL ve diskin adını girmenizi ister. --sifreli veri bölümü için parola ister. |
| `yedekle` | yedekle [--deflate] [--artimli USB-taban.zip] USB-yeni.zip [/ev/dizin ...] ile yedekler. --deflate sıkıştırma oranını ve süreyi bildirir. |
| `yedek_liste` | yedek_liste USB-yedek.zip arşivin CRC'sini denetler ve üyeleri gösterir. |
| `yedek_zamanla` | yedek_zamanla gunluk veya haftalik USB-dizini YYYY-AA-GG SS:DD:SN ya da iptal. |
| `geri_yukle` | geri_yukle [--degistir] USB-yedek.zip [/ev/dosya ...] seçilen veya tüm arşiv üyelerini yazar. |
| `ayarlar` | ayarlar [pencere veya yaz anahtar=deger ...] kurulum ayarlarını listeler ve geçerli değişiklikleri hemen uygular. |
| `guncelle` | guncelle http://ana_makine/paket imzalı ESP paketini boş yuvaya yazar. HTTPS de kullanılabilir. Ham disk bölümlü kurulumlar HTTPS kullanır. guncelle --denetle https://ana_makine/bildirim kanal ve sürüm bilgisini gösterir. |
| `ext2_buyut` | ext2_buyut &lt;aygıt&gt; &lt;no&gt; bağlı olmayan temiz ext2'yi mevcut grup sınırı içinde bölüm boyutuna büyütür. |
| `kullanici` | kullanici ekle &lt;ad&gt; &lt;uid&gt; &lt;gid&gt; &lt;ev&gt;, kullanici sil &lt;ad&gt; ve kullanici listele. Parola ayrı bir istemde yazılır. |
| `base64` | base64 kodla veya base64 coz bir dosyayı Base64 ile dönüştürür. |
| `takvim` | takvim [ay yıl] bir ayı gösterir. takvim etkinlik ekle YYYY-AA-GG SS:DD:SN &lt;başlık&gt; hatırlatma kurar. takvim etkinlik listele bekleyenleri gösterir. |
| `tarih` | tarih -I ISO tarih, tarih +biçim özel tarih gösterir. |
| `ssh` | ssh [-i özel_anahtar] [-e AD=değer] kullanici@ana_makine[:port] [komut] SSH oturumu açar. ssh kopyala [-i özel_anahtar] al veya gonder ile SFTP üzerinden tek dosya aktarır. --yeniden kopan etkileşimli oturumu bir kez yeniden açar. -L yerel_port:uzak_ad:uzak_port tek TCP bağlantısını döngü arayüzünden yönlendirir. |
| `ssh-anahtar` | ssh-anahtar uret [dosya] parolasız Ed25519 anahtarı ve .pub dosyasını oluşturur. |
