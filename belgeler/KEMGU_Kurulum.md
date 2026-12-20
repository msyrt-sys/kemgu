# KEMGU'yu QEMU diskine kurma

Bu tarif x86_64, UEFI ve 512 baytlık mantıksal sektörler içindir. Aşağıdaki
sınama her seferinde `build/` altında boş bir NVMe imajı oluşturur. USB
kurulum ortamını ve ikinci bir SATA imajını da kendisi hazırlar.

```sh
make -f tests/drivers/Makefile.drivers test-dalga68 BOLUM="kur yuva dogrula"
```

## Seri konsolda kurulum

1. KEMGU kurulum ortamını açın. `diskler` ile bağlı bölümleri,
   `kur --liste` ile iç disk adlarını ve sektör sayılarını okuyun.
   Algılama sırası değişebilir. Ad ile kapasiteyi eşleştiremezseniz durun.
2. Bu sınamada boş imajın adı `nvme0`. `kur nvme0` yalnız onay ister.
   Hedefi doğruladıktan sonra `kur nvme0 --evet` yazın. Açılış diski
   ve bağlı bölümü olan disk reddedilir. Eski `--onayla` biçimi de
   desteklenir. Veri silme kipini kullanmayın.
3. `KUR TAMAM` görülünce kapatıp USB'yi çıkarın. Kurulu NVMe'den
   yeniden açın. `/ev` ayrı FAT32 veri bölümündedir.
4. `kur dogrula` çalıştırın. İmzalı test ortamı için beklenen sonuç
   `KUR DOGRULA OK`. Eksik anahtar, eksik imza ve içerik uyuşmazlığı
   birer hatadır. Bu durumda imajı güvenilir kurulum ortamıyla karşılaştırın.

## Kesinti, imza ve geri dönüş

Kurucu EFI dizinindeki adı kopyalarken geçici olarak `KEMGU.TMP` yapar.
ESP yazıları diske iletildikten sonra aynı dizin sektörüne kalıcı adı
yazar ve yeniden eşitler. Bölüm tablosu en son yayımlanır. Sınama veri
aşamasında QEMU'yu kapatıp hedefteki ESP'yi konaktan okur. Ardından
kurulumu yineler, koruyucu MBR'yi, GPT denetim toplamlarını ve iki FAT32
bölümünü doğrular. Bu deney her olası güç kesintisini kapsamaz.

Sınama imajında `/EFI/KEMGU/KUR.IMZ` üç imzalı KEMUPD1 başlığı içerir.
Sırasıyla EFI yükleyicisi, `AYAR.TXT` ve temel `CEKIRDEK.ELF` için
boy ve SHA-256 denetlenir. `BOOTX64.EFI` de ilk başlıkla eşleşmelidir.
Ed25519 doğrulaması ortamdaki `/KEMGU/YAYINCI.PUB` anahtarına dayanır.
Bu nedenle ortamın ve anahtarın güvenilirliği ayrıca sağlanmalıdır.
Eski imzasız ortamların kopyalanması imza üretmez. Deneme için üretilen
geçici anahtarlar yalnız ilgili QEMU koşumunda kullanılır.

A/B güncellemesi ayrı bir yoldur. Yerel sınama sunucusundan alınan
imzalı aday B'ye yerleşir. Sağlıklı açılış durum kaydını onaylar.
Bozuk adayla iki denemeden sonra EFI, A'ya dönüşü kaydeder. Kâhin
`YUVA-B.DAT` ve iki çekirdeği imajdan okuyarak sonucu sınar.

## Gelecekte HP G6

Yalnız plan. Mevcut Linux koşucu diski korunacak. Kurulum için ayrı,
boş ve kimliği doğrulanmış bir disk gerekecek. Linux diskini kurulum
sırasında ayırmayı, seri konsolun giriş ve çıkışını sınamayı ve güvenilir
imzalı ortamı hazırlamayı planlayın. Önce eski koşucu diski olmadan
UEFI'nin yeni diski tanıdığını doğrulayın. Yukarıdaki adımlardan sonra
USB'siz açılışı, `kur dogrula` sonucunu ve yeniden başlatmada veri
kalıcılığını seri konsoldan kaydedin. Bu dalgada fiziksel G6 denenmedi.
