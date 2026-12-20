# KEMGU kararlılık sınamaları

Sınamalar x86_64 QEMU ve OVMF kullanır. İmajlar `build/` altında geçicidir.
C bootstrap ve kendi kendini derleyen derleyici için ayrı çekirdekler kullanılır.
Bütün Dalga 68 sınamalarını çalıştırmak için aşağıdaki komutu kullanın.

```sh
make -f tests/drivers/Makefile.drivers test-dalga68
```

Tek bir deneyi çalıştırmak için komuta örneğin `BOLUM=cokme` ekleyin.
Kurulum deneyleri [kurulum kılavuzunda](KEMGU_Kurulum.md) anlatılıyor.

## Çökmeden sonra

Tanı ESP'sinde boş `EFI/KEMGU/TANI.AC` işareti ve önceden ayrılmış,
bitişik sekiz sektörlük `EFI/KEMGU/PANIK.TXT` bulunmalı. Mevcut panik
yazıcısı USB ve AHCI yollarını destekler. NVMe üzerinde panik yazımı
bu sınamanın dışında. Panik anında FAT zinciri büyütülmez. Dosya yoksa
veya alan uygun değilse yazıcı devreye girmez.

`cokme` deneyi yalnız sınama çekirdeğinde kasıtlı panik üretir. Konak
4096 baytlık kayıtta nedeni, yazmaçları ve son günlük satırlarını arar.
Sonraki açılışta **KABUK UYARI önceki açılış çöktü** satırının ardından
`cokme rapor` yazın. Bildirim işareti son sektörde temizlenir. Döküm
bir sonraki panik yazana kadar kalır. Bildirim temizlenemezse uyarı
tekrarlanabilir.

`gozet` deneyindeki yazılım gözetçisi konakta çalışır. QMP ile kabuk
turunu ve zamanlayıcıyı okur. Kabuk turu durursa iki zamanlayıcı örneğini
ve son turu yazdırır, ardından QMP ile bir kez yeniden başlatır.
Duraklatılan sanal makineyi donmuş saymaz. Sınamada eşik iki saniyedir.
Gerçek kullanımda uzun süren ön plan işlemleri için daha geniş bir eşik
gerekir. Gözetçi fiziksel makinede otomatik olarak başlamaz.

## Kaynaklar ve zaman

```sh
make calistir_bm_x86_dayaniklilik
make dayaniklilik_uzun SURE=3600
```

Kısa kapı, ısınmadan sonra en az 2000 komut işler. Her turda süreçler,
dosya işlemleri ve yerel TCP soketleri de sınanır. Konuk boşta dururken
canlı heap, boş çerçeve, süreç, dosya tanıtıcısı ve soket sayıları başlangıçla
aynı olmalıdır. Uzun sürümde `SURE` her derleyici için ısınma sonrasındaki
asgari saniye sayısıdır. Kısa kapı günler süren bir koşumun yerini tutmaz.

| Komut | Okuma |
|---|---|
| `sistem durum` | Çalışma süresi ms, 4 KiB sayfa sayıları, etkin süreçler, açık tanıtıcılar ve soketler, alınan, gönderilen ve düşen paketler, son çökme |
| `sistem saat` | İlk çağrıdan bu yana TSC, HPET ve RTC süreleri ile RTC eksi TSC farkı, ms |
| `ag durum` | Bağlantı, DHCP durumu, IP ve DNS |

Bellek tepe değeri komut sınırlarında örneklenir. İki örnek arasındaki
kısa tahsisler görünmeyebilir. Saat kaymasını görmek için `sistem saat`
komutunu aralıklı tekrarlayın. RTC saniye çözünürlüğündedir. Pozitif
fark TSC'ye göre ileri düzeltme önerir. Komut saati değiştirmez ve NTP
kullanmaz. 32 bit HPET'in güvenilir örnek aralığı aşılırsa hata verir.

## Yerel ağ

Ağ eşleri yalnız konakta 127.0.0.1 üzerinde çalışır. Sanal Ethernet'te
belgeleme adresleri kullanılır. Üç deney de e1000 ve VirtIO ile tekrarlanır.

- `kira` önce T1 yenilemesine yanıt verir. Daha sonra sunucu susar.
  T2 yayını, kira bitiminde adres kaybı, yaklaşık bir ve iki saniye
  aralıklı keşifler ve yeni kira sınanır.
- `baglanti` DNS yanıtını üç saniye önbelleğe alır. Süre dolduktan
  sonra yeni istek görür. QMP bağlantıyı kestiğinde TCP hata sayısı
  artmalı, adres ve DNS önbelleği temizlenmelidir. Bağlantı döndüğünde
  DHCP ve ad çözümü yeniden çalışmalıdır. Statik IP kullanan e1000
  için iki saniyelik tolerans vardır. Kalıcı kopmada oturum kapanır.
- `canlilik` sessiz TCP oturumunda ikinci yoklamayı yanıtlar.
  Sonraki üç yoklamayı yanıtsız bırakır. Yalnız bu oturum hata ile
  kapanmalı, arayüz bağlı kalmalıdır.

## Kalıcılık ve disk alanı

`hesap` sınaması kendi boş NVMe imajına kurar. Örnek hesap açar,
ikinci açılışta `parola` ile değişiklik yapar, üçüncü açılışta yeni
parolayla oturum açıp kimliği ve ev yolunu denetler. Konak, kullanıcı
kaydının değiştiğini ve parolanın açık olarak saklanmadığını kontrol eder.

`gunluk` deneyi tanı ESP'sini beş kez açar. `EFI/KEMGU/GUNLUK.TXT`
son dört açılışı tutar. Beşinci açılışta yalnız ilk kayıt düşer. FAT
yazıcısı yeni zinciri ayırdıktan sonra eski zinciri serbest bırakır.
Bu yüzden geçici olarak yeni kaydın tamamına yetecek boş alan gerekir.
`ESP GUNLUK disk dolu` görülürse tanı dosyalarını başka bir ortama
yedekleyip yer açın. Bu durumda kabuk çalışmaya devam eder.
