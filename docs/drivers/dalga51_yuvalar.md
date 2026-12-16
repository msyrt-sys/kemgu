# ESP çekirdek yuvaları

`/EFI/KEMGU/AYAR.TXT` içindeki `cekirdek_yuvasi=A` veya `cekirdek_yuvasi=B`
ilk bakılacak yuvayı seçer. `cekirdek_yuvasi=otomatik` geçerli kayıtlardaki
en büyük sürümü seçer. `KERN-A.ELF` ve `KERN-B.ELF` aynı dizindedir.
Seçilen yuva açılamazsa UEFI diğer yuvanın iyi kaydını dener. Geçerli
bir ESP çekirdeği bulunamazsa kurulumun başlangıç çekirdeği yüklenir.
Seçim satırı eksikse varsa Dalga 41'in ham A/B disk bölümleri kullanılır.

`YUVA-A.DAT` ve `YUVA-B.DAT` birbirinden bağımsız 512 baytlık kayıtlardır.
Dalga 41 ile aynı `KEMAB41` biçimini kullanırlar. Little-endian sürüm `8`,
ELF boyu `16`, kalan deneme `20`, durum `24` ofsetindedir. Son dört bayt
önceki 508 baytın CRC32 değerini içerir. Yayımlanmış yeni yuvada durum
`1` ve kalan deneme `2` olur. İyi yuva `2`, reddedilen yuva `3` durumundadır.

UEFI deneme sayacını çekirdeğe geçmeden önce diske aktarır. Erken açılış
hatası kayıt kesinleşmeden gerçekleşirse sayaç tüketilmiş kalır. Dalga
48'in `MASAUSTU` aşamasına ulaşan normal açılış, yalnız UEFI'nin bildirdiği
yuva ve sürümün kaydını iyi olarak işaretler. Sayaç sıfırken başlayan
bir sonraki açılış yuvayı reddeder. Seçilen ELF biçim denetiminden
geçemezse aynı açılışta iyi yuva devreye girer.

ARM64 QEMU `virt`, aynı ESP biçimini `BOOTAA64.EFI` ile kullanır.
256 MiB'lık EDK2 testinde KEMGU, DTB'yi ve seçilen yuvayı firmware'den
alır. Sağlık kaydı RAMFB masaüstü çizildikten sonra yazılır. Bu
mimaride yuvalar konakta hazırlanır. Aşağıdaki ağdan kurulum menüsü ve
komut x86_64 kurulumuna aittir.

## İmzalı dosya paketi

`KEMUPD2` paketi 128 baytlık Dalga 41 imzalı başlık yapısını kullanır.
İlk 64 bayt sürümü, mimariyi, gövde boyunu ve SHA-256 özetini taşır.
Son 64 bayt bu alanların Ed25519 imzasıdır. Gövde en fazla
`16 MiB − 4 KiB` olabilir. Uygulama en çok 15 kullanıcı ELF'i alır.

Gövde başında dört bayt dosya sayısı, ardından dosya başına 52 baytlık
kayıt vardır. Kayıt 16 bayt NUL dolgulu üst düzey 8.3 ELF adı, dört
bayt LE dosya boyu ve 32 bayt SHA-256 özeti içerir. İlk kayıt
`CEKIRDEK.ELF` olmalıdır. Dizin girdilerini aynı sıradaki dosya baytları
izler. Konuk imzayı, gövde uzunluğunu ve özetini, dosya adlarını, ELF
sınıfını ve makine kodunu, her dosyanın boyunu ve özetini doğrular.

## M900 için ilk ESP hazırlığı

Kurulu sistemin ESP'sini ve `/ev` verisini yedekleyin. Başlangıç yuvalarını,
M900'de iyi açıldığı bilinen çekirdekten ve ESP seçimli UEFI yükleyicisinden
geliştirme makinesinde hazırlayın. Örnekte `build/onceki-ayar.txt` mevcut
`/EFI/KEMGU/AYAR.TXT` dosyasının kopyasıdır. Dosya yoksa `--ayar` seçeneğini
çıkarın.

```sh
python3 tools/guncelleme/esp_hazirla.py \
  --efi build/uefi/esp/EFI/BOOT/BOOTX64.EFI \
  --cekirdek build/bilinen-iyi.elf \
  --ayar build/onceki-ayar.txt \
  --yer MASAUSTU.ELF:2097152 \
  build/m900-esp
```

Hazırlanan `EFI` ağacını M900'ün ESP'sindeki aynı yollara kopyalayın.
Mevcut ESP'deki `/KEMGU/CEKIRDEK.ELF`, `/KEMGU/INDIR.ELF` ve
`/KEMGU/MASAUSTU.ELF` dosyaları başlangıç sistemini ve kurtarma yolunu sağlar.
Yayıncının 32 baytlık açık anahtarı `/KEMGU/YAYINCI.PUB` yolunda olmalıdır.
İlk açılışta UEFI `KEMGU EFI ESP A IMI` satırını bildirir. Her çekirdek
dosyası için varsayılan ayrılmış alan 4 MiB'dir. 64 KiB'den büyük kullanıcı
ELF'leri için iki yuvada `--yer` ile alan ayırın. Her dosyanın boyu ayrılan
alana sığmalıdır. Paket listesine alınan uygulamalar, yalnız o paketle
açılan yuvada sistem uygulamalarının önüne geçer.

## Paketi yerel ağda sunma

```sh
mkdir -p build/sunum
python3 tools/guncelleme/paketle.py \
  --anahtar build/yayinci.key --mimari x86_64 --surum 2 \
  --cekirdek build/yeni.elf --uygulama build/masaustu.elf \
  build/sunum/kemgu-2.kgu
python3 -m http.server 8080 --bind 192.168.1.20 --directory build/sunum
```

Örnekteki `192.168.1.20` adresini geliştirme makinesinin yerel IPv4 adresiyle
değiştirin. Sunum dizinine yalnız paketleri koyun. M900'ün kabuğunda
`guncelle http://192.168.1.20:8080/kemgu-2.kgu` çalıştırın veya aynı adresi
**Ayarlar → Ağ → Güncelle** alanına girin. `GUNCELLE ESP HAZIR` sonucunu
gördüğünüzde yeniden başlatın. `GUNCELLE ESP SAGLIKLI` yeni sürümün onayını
bildirir. Yeni bir paket için daha yüksek sürüm numarası seçin.

İlk açılışlar ilerlemezse iki denemenin ardından yeniden başlatın. UEFI
önceki iyi yuvayı seçer. Elle seçim için ESP'de `cekirdek_yuvasi=A` veya
`cekirdek_yuvasi=B` değerini ve açılış izini kontrol edin. Bir sonraki
ağ güncellemesinden önce `cekirdek_yuvasi=otomatik` değerini geri yükleyip
sistemi bu kipte açın.
