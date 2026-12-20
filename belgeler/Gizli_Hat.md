# Gizli Hat

Gizli Hat, iki KEMGU kabuğu arasında tek bir ileti veya dosya taşıyan
deneysel bir UDP protokolüdür. Gerçek sırlar için bağımsız inceleme ve
üretim ortamına uygun anahtar yönetimi gerekir. Deneyde yalnız geçici
anahtarlar ve boş disk imajları kullanın.

## Hangi kipi seçmeliyim?

| Özellik | OTP | PSK |
|---|---|---|
| Başlangıç | Aynı defterin farklı rollü iki kopyası | Aynı 16 bayt kimlik ve 32 bayt rastgele anahtar |
| Gizlilik | Bağımsız, eş olasılıklı, gizli ve tek kullanımlık baytlar varsayılır | ChaCha20-Poly1305 ve HKDF-SHA256'nın hesaplama güvenliğine dayanır |
| Sınır | Her yönün bütçesi ayrı, bitince aktarım durur | Her aktarımda iki yeni rastgele katkı şarttır |
| Anahtar sonradan çalınırsa | Sağlam biçimde silinmiş ve kopyası kalmamış geçmiş malzeme defterde bulunmaz | Kayıtlı geçmiş oturumların gizliliği de kaybedilebilir |

İdeal tek kullanımlık dizinin bilgi kuramsal gizliliği, donanımın veya
işletim sisteminin ürettiği her dizinin bu koşulları sağladığını göstermez.
Kaynak raporu yalnız erişilebilirliği sınar. Etiket sonlu uzunluktadır.
PSK kipinde açık anahtarlı anahtar değişimi gerekmez. Bu gözlemler bütün
uygulamanın kuantuma dayanıklılığına ilişkin bir kanıt sağlamaz.

## İki uçla deneme

1. İki ayrı FAT32 test bölümünü hazırlayın. x86 kabuğunda veri bölümü
   olarak yazılabilir usb0p2, ARM'da kök FAT32 kullanılır. İki uçta
   da `gizli rastgele rapor` çalıştırın.
2. OTP için yeni bir dizinde `python3 tools/gizli/defter_uret.py build/deney66 4`
   çalıştırın veya x86'da boş USB veri bölümünde `gizli defter uret 4`
   kullanın. 4 MiB iki yönün toplamıdır. A'ya yalnız `/gizli/A.kgd`,
   B'ye yalnız `/gizli/B.kgd` yerleştirin. Artık kopya tutmayın.
   PSK kullanıyorsanız her iki diskte `/gizli/hat.psk` tam 48 ham bayttır.
   İlk 16 bayt kimlik, son 32 bayt anahtardır. Parola kullanmayın.
3. A ve B için sırasıyla `192.0.2.1` ve `192.0.2.2` yapılandırılmış
   kapalı deney ağında B'de `gizli sec otp b`, sonra `gizli dinle 6600`
   çalıştırın. A'da `gizli sec otp a`, sonra
   `gizli gonder 192.0.2.2 6600 Merhaba` çalıştırın. PSK için iki uçta
   da `otp` yerine `psk` seçin. Her aktarımda yeniden dinleyin.
4. Dosya için `gizli dosya 192.0.2.2 6600 /diskler/usb0p2/veri/ornek.bin`
   kullanın. Alıcıda `/gizli/mesaj.txt` veya `/gizli/alindi.bin` değişir.
   İleti en çok 1024 bayt, dosya en çok 1 MiB olabilir. Boş veri reddedilir.
   64 KiB üzerindeki dosya için alıcıda aynı boyda yer önceden ayrılmalıdır.
   Hedef dosya adları sabittir. Önceki çıktı üzerine yazılır.
5. Her iki uçta `gizli durum` okuyun. Sonraki sıra numarası, toplam ret,
   son ret kodu, nedene göre sayılar ve OTP'de kalan A→B ve B→A gösterilir.

| Kod | Neden | Kod | Neden |
|---|---|---|---|
| 1 | Biçim veya boy | 5 | Sıra dışı |
| 2 | Kip veya oturum açılışı | 6 | Defter konumu |
| 3 | Kimlik veya yön | 7 | Defter ayırma veya tükenme |
| 4 | Tekrar | 8 | Etiket doğrulaması |

Sayaçlar kabuk ömrü boyunca birikir. Zaman aşımı bir kısa okuma olarak
görünebilir. Son ret kodu, araya başarılı aktarım girse de saklanır.

## Disk ve aktarım sırası

KGDEFTER1'in ilk 512 baytında sihirli dizi, sürüm, rol, ayrılmış bayt,
16 bayt kimlik, toplam malzeme boyu, A→B ve B→A başlangıçları ve iki
kullanım imleci vardır. Boy ve başlangıçlar 28, 32, 36 konumlarında,
imleçler 40 ve 44 konumlarında küçük uçlu 32 bit alanlardır. İlk 508
baytın CRC32 değeri son dört bayttadır. CRC kazara bozulmayı yakalar.
Kötü niyetli değişikliğe ve eski imaj yüklemeye karşı koruma sağlamaz.

Tek yazıcı, önce yeni imleci içeren sektörü yazıp eşitler. Ardından
ayrılmış malzemeyi okur, dosyadaki aralığı sıfırlar ve tekrar eşitler.
Bu sıra üstbilgi ve gövde için ayrı uygulanır. Kayıt sonrası kesintide
harcanmamış malzeme de kaybedilebilir. Eşitlemeyi gerçekten uygulayan
bir sürücü ve geriye alınmayan disk varsayılır. Flash denetleyicisi,
anlık görüntüler ve yedekler yüzünden fiziksel silme garanti edilemez.
**İmleci geri almayın.** Uçlar ayrışırsa, yazma yarıda kalırsa veya
kopyalardan biri kaybolursa yeni çift hazırlayın. Yüzde on uyarısı ve
tükenme yalnız seçilen yöne aittir. Otomatik kip değişimi yoktur.

## Tel biçimi

40 bayt açık başlığın ilk sekiz baytı KG, sürüm, kip, yön, tür ve iki
sıfır baytıdır. Sonrasında 16 bayt kimlik, 64 bit sıra, 32 bit defter
konumu ve 32 bit yük boyu gelir. Sayılar küçük uçludur. Şifreli yükü
16 bayt etiket izler. Başlık doğrulama kapsamındadır. İlk şifreli
çerçeve bir bayt dosya işareti ve dört bayt toplam boy taşır. Gövde
en çok 1024 baytlık parçalara bölünür. Kabuk ardışık teslim bekler.
Alt katman PSK'da en çok 63 eksik sıra üzerinden ileri atlayabilir.
Geç gelen çerçeve kabul edilmez.

- OTP her çerçeve için önce 32 bayt Poly1305 anahtarı, ardından yük
  kadar gizli malzeme ayırır. Şifreli yük ve başlık birlikte doğrulanır.
  Geçersiz bir etiket de ayrılmış aralığın kaybına neden olabilir.
- PSK'da iki uç 32'şer bayt yeni katkı gönderir. KGN1 selamı rol ve
  kimliği taşır. HKDF-SHA256 tuzu gönderici ve alıcı katkılarının
  birleşimidir. KG1-PSK ve kimlik kök türetimine, KG1-CONFIRM yanıt
  doğrulamasına ayrılmıştır. Dinleyicinin kanıtı doğrulanmadan veri
  gönderilmez. Dinleyici ilk doğrulanmış üstbilgiyi bekler. KG1-DATA,
  yön ve büyük uçlu dört bayt dönem numarası ile her 1024 çerçevede
  trafik anahtarı yenilenir. RFC 8439 nonce alanı yön, üç sıfır bayt
  ve sekiz bayt küçük uçlu sıra numarasıdır. Dönem değişiminde sıra
  sıfırlanmaz.

## Tehdit modeli

Yoldaki gözlemci adres, zaman, boy, kip ve kimliği görebilir. Trafik
analizi ve hizmet engelleme kapsam dışındadır. Etiket yankısı yalnız
akış denetimidir. Gönderici çıktısı kalıcı teslimi kanıtlamaz. Kaybolan
datagramlar yeniden gönderilmez. Çok sektörlü çıktı yazımı atomik
değildir. Sonucu alıcıdan doğrulayın.

Uç cihazı denetleyen kişi açık metne, komut geçmişine, belleğe ve
gelecek anahtarlara erişebilir. Çalınan defterin kalan iki yönü de
tehlikededir. Paylaşım kanalı tarafların kimliğini doğrulamalıdır.
XOR tabanlı üç geçişli “iki kilitli sandık” bu protokolde kullanılmaz.
Bağımsız bir güvenlik kanıtı ve taraf doğrulaması olmayan bu benzetmeye
güvenerek anahtar paylaşmayın.

## Tekrarlanabilir denetim

`make -f tests/drivers/Makefile.drivers test-dalga66` iki derleyiciyle
vektörleri, donanım kaynaklarını, USB imajını, iki QEMU arasındaki
aktarımları ve geçici ARM çekirdeğinde ret ve kesinti örneklerini sınar.
Konak kayıtlı UDP yüklerini test girdilerinden yeniden üretir ve
alıcıdaki baytları FAT üzerinden okur. Girdi olarak ekran görüntüsü
veya önceki koşunun şifreli çıktısı kullanılmaz.

## Yerel hibrit PSK deneyi

`make -f tests/drivers/Makefile.drivers dalga66-hibrit` için JDK 25
ve keytool gerekir. İki süreç yalnız 127.0.0.1 üzerinde TLS 1.3 ve
X25519MLKEM768 ile anlaşır. Geçici PKCS12 kimlikleri ve önceden
doğrulanmış karşılıklı sertifikalar kullanılır. TLS oturumundan
`EXPORTER-KEMGU-Gizli-Hat-v1` etiketiyle 48 bayt alınır. İki çıktı da
`hat.psk` biçimindedir. Dosyalar karşılaştırıldıktan sonra deneme
dizini silinir. Bu deney yüz yüze PSK taşımayı gerektirmez. Sertifikaları
doğru uçlarla ilişkilendirme gereği devam eder.

Bu bir konak uygulamasıdır. KEMGU konuğunda hibrit TLS yoktur.
Örnek sertifikalar klasik EC imzalıdır. Kuantuma dayanıklı kimlik
doğrulaması veya FIPS 203 uygunluğu gösterilmemiştir.

## İzinli durum sorgusu

B'de `gizli kabuk dinle 6600 durum`, A'da
`gizli kabuk 192.0.2.2 6600 durum` kullanın. Yalnız PSK kipinde,
yeni oturum başına tek bir `durum` isteği kabul edilir. İki yönde
tür 3 çerçeveleri, ayrı trafik anahtarları ve sıfırıncı sıra kullanılır.
Yanıtta yalnız son aktarımın sıra bilgisi, ret toplamı ve son neden
yer alır. Örneğin `GIZLI es sira ret neden 1025 0 0`. İzin listesinde
başka bir komut yoktur. Gelen metin yerel komut yorumlayıcısına verilmez.

## Aktarım başına OTP maliyeti

n baytlık gövde için üstbilgi dahil çerçeve sayısı
`c = 1 + tavan(n / 1024)`. Bir yönde tüketilen defter
`n + 5 + 32 × c` bayttır. Her çerçevede yeni 32 bayt Poly1305
anahtarı kullanılır. 16 baytlık etiket defterden tüketilmez.
İki yöndeki UDP yüklerinin toplamı, 40 bayt başlık, 16 bayt etiket
ve 16 bayt akış yanıtıyla `n + 5 + 72 × c` olur. Ethernet, IP ve UDP
başlıkları sayılmadı. PSK'da bu veri trafiğine ayrıca 53 ve 85 bayt
oturum açılışı eklenir. PSK defter tüketmez.

| Gövde (B) | Çerçeve | Defter (B) | İleri etiketler (B) | Toplam UDP yükü (B) |
|---:|---:|---:|---:|---:|
| 1 | 2 | 70 | 32 | 150 |
| 7 | 2 | 76 | 32 | 156 |
| 1024 | 2 | 1093 | 32 | 1173 |
| 1025 | 3 | 1126 | 48 | 1246 |
| 65536 | 65 | 67621 | 1040 | 70221 |
| 1048576 | 1025 | 1081381 | 16400 | 1122381 |

İki QEMU testinde 7 bayt ve 1 MiB satırları için gerçek imleç farkı
ve her UDP yükü ölçülür. Diğer satırlar aynı tel biçiminden hesaplanır.

## Hibrit kip (KGH1)

KGH1 bir laboratuvar protokolüdür. TLS ile tel uyumluluğu yoktur.
Önceden ortak bir sır dağıtılmaz. Her uç kendi ML-DSA-65 tohumunu ve
karşı ucun doğrulanmış açık anahtarını saklar. Anahtarları güvenilir
bir kanaldan dağıtın. Bu sürüm tek eş saklar. Dosya sistemi,
önyükleme zinciri ve anahtar kaynağı güvenilir kabul edilir. Dosyaları
okuyan veya değiştiren bir yerel kullanıcı bu varsayımı bozar.

1. İki ayrı test diskinde `/gizli/kimlik.bin` dosyasına farklı 32 baytlık
   kimlik tohumları koyun. Eşin 1952 baytlık ham açık anahtarını
   `/gizli/es.pub` olarak yerleştirin. Özel tohumu eşe göndermeyin.
2. x86'da yazılabilir veri bölümünü bağlayın. `gizli guven ekle es
   /diskler/usb0p2/gizli/es.pub` çalıştırın. ARM'da kaynak yolu
   `/gizli/es.pub` olur. Komut mevcut `/gizli/guven.bin` dosyasını
   değiştirir. Dosyada açık anahtarı 1–32 baytlık eş adı izler.
   Ekrandaki SHA-256 izini güvenilir kanaldan doğrulamadan devam etmeyin.
3. Alıcıda `gizli --kip hibrit b` ve `gizli dinle 6600`, göndericide
   `gizli --kip hibrit a` ve `gizli gonder 192.0.2.2 6600 Merhaba`
   kullanın. Her aktarımda yeni katkılar alınır. Dosya ve durum komutları
   yukarıdaki gibidir. PSK durum sorgusu hibrit kipte kullanılamaz.

### Tel ve oturum

İlk selam 1253, yanıt 1157 bayttır. Başta KGH1, bir bayt rol (A=0,
B=1) ve imza açık anahtarının SHA-256 karması yer alır. İlk selamın
geri kalanı ML-KEM-768 ek ve X25519 açık anahtarıdır. Yanıtta kapsül
ve X25519 açık anahtarı gelir. Hatalı boy, eş, rol, kip veya sıfır
X25519 sonucu reddedilir. Güven kaydı ağdan güncellenmez.

T, ilk selam ile yanıtın sırayla birleştirilmiş halinin SHA-256
karmasıdır. HKDF-SHA256 girdisi ML-KEM ortak sırrı ve ardından X25519
ortak sırrıdır. Tuz T, bilgi alanı ASCII `KGH1-X25519MLKEM768` ve T'dir.
Çıktının 32'şer baytlık üç parçası trafik kökü, A onayı ve B onayıdır.
Her uç `KGH1-SIG`, kendi rol baytı ve T birleşimini boş bağlamlı
ML-DSA-65 ile imzalar. İmzayı kendi onay değeri izler. Önce dinleyici
gönderir. 3341 bayt üç UDP parçasına ayrılır (1200, 1200, 941).
Her parçanın başında KGP1 ve bir baytlık 0–2 parça sırası vardır.
Bu beş baytlık başlığın yankısı yalnız akış kontrolüne yarar.

Her uç eşin imzası ve onayı doğrulanınca kendi trafik kökünü kullanır.
Tekrar denemesinde yeni el sıkışması gerekir. PSK'ya geri dönüş yoktur.
Veri yolunda Dalga 66'nın kip 2 çerçeveleri, T'nin ilk 16 baytı, yön
ve sıra numarası kullanılır. Anahtar 1024 çerçevede yenilenir. Son veri
yankısı karşı uçta kalıcı yazma kanıtı vermez.

### Sınama ve sınırlar

`make -f tests/drivers/Makefile.drivers test-dalga70` yerel JDK 25
ve iki derleyiciyi kullanır. `qemu-dalga70` geçici disklerle iki gerçek
konuğu kapalı bir soket çifti üzerinden bağlar. `tools/gizli/Hibrit.java`
içindeki `--kip hibrit` standart giriş ve çıkışı kullanan test eşidir.
`ornek-kimlik` geçici test diski hazırlayan betiğe özel tohum da verir.
Bu çıktıyı günlüğe veya kalıcı bir kimlik deposuna yönlendirmeyin.

Bu uygulama bağımsız güvenlik incelemesinden geçmedi. Derleyicinin tüm
hedeflerde zamanlama özelliklerini koruduğu, bellek kopyalarının silindiği
veya donanım rastgeleliğinin yeterli olduğu garanti edilmez. Deneysel
disklere gerçek sır koymayın. Testlerdeki sabit tohumları kullanmayın.

### Ölçümler

`make -f tests/drivers/Makefile.drivers olcum-dalga70` geçici çekirdekte
sabit test girdisiyle altı işlemi ayrı zamanlar. Aşağıdaki süreler
mikrosaniye cinsinden tek örnektir. Konuk saatini, derleyici çıktısını
ve QEMU hızlandırıcısını yansıtır. Gerçek donanım tahmini veya en kötü
durum sınırı vermez.

| Konuk | Derleyici | KEM üret | Kapsülle | Aç | DSA üret | İmzala | Doğrula |
|---|---|---:|---:|---:|---:|---:|---:|
| x86 TCG | C | 10349 | 10749 | 13512 | 107646 | 269016 | 31434 |
| x86 TCG | self | 10770 | 10998 | 14004 | 108581 | 282807 | 31788 |
| ARM TCG | C | 25470 | 24640 | 23641 | 51913 | 589068 | 44166 |
| ARM TCG | self | 23431 | 21900 | 22871 | 49794 | 573626 | 41719 |
| ARM KVM | C | 2523 | 3296 | 4519 | 9512 | 84718 | 5446 |
| ARM KVM | self | 2539 | 3320 | 4536 | 9813 | 86694 | 5469 |

Aynı sırayla Clang `-O2 -fstack-usage` çerçevelerinin doğrudan kripto
çağrı yollarındaki en yüksek toplamları bayt cinsinden aşağıdadır.

| Hedef | Derleyici | KEM üret | Kapsülle | Aç | DSA üret | İmzala | Doğrula |
|---|---|---:|---:|---:|---:|---:|---:|
| x86_64 | C | 584 | 656 | 656 | 568 | 616 | 600 |
| x86_64 | self | 632 | 720 | 720 | 632 | 664 | 648 |
| ARM64 | C | 576 | 672 | 688 | 624 | 784 | 656 |
| ARM64 | self | 640 | 720 | 720 | 656 | 784 | 704 |

Dinamik alan, dolaylı çağrılar, kesmeler ve çalışma zamanı dahil
değildir. Özellikle self çıktısında doğrulama dışındaki beş giriş
dinamik işaretlendi. Bu nedenle toplam yığın için üst sınır verilmez.

`tests/drivers/d70/yapi.py` seçili kaynak kalıplarını denetler.
Örtük ret iki adayı da hesaplar. X25519 skaler biti yalnız maske
seçimine girer. ExpandS her polinom için 544 bayt okur ve her adayda
256 konumu tarar. Önek yetmezse anahtar üretimi hata verir. İmza
ret kararı bütün normlar ve ipucu sayısı birleştirildikten sonra
verilir. İpucu indisleri yalnız kabul edilen imzada paketlenir.
İmza üretimindeki ret sayısı değişkendir ve 512 denemeyle sınırlıdır.
SampleInBall için sınama karmasından türetilen indisler kullanılır.
Kaynak kontrolü bütün imzalayıcı için sabit süre garantisi sağlamaz.

## PXE ve geçici kök

Ağdan imzalı FAT32 bağlandığında `gizli kok /ram/gizli` ile açıkça
seçin. İki ad da aynı bölüme gider (`/ram`, `/mnt/agram`). Varsayılan
x86 veri bölümüne `gizli kok usb` ile dönülür. Seçim değişikliği kipi
kapatır. Hibrit güven kaydı kalıcı kök gerektirir. PSK için taze
rastgele katkı şartı değişmez. TFTP şifreli değildir. Dinleyen biri
defteri de PSK'yı da görebilir. Yalnız yalıtılmış deneyde geçici veri
kullanın. EFI girişinin kendisi güvenilir kaynaktan gelmelidir.

İmajı aynen yüklemek imleci ve RAM'e yazılmış her mührü geri alır.
Bu yüzden x86 EFI, imzası doğrulanmış imajda sektör başında bulunan
tek işaretli A defterinin kimliğini **ilk açılışta** harcar. KGDEFTER1
bayt 48–55 `KGRAM73!`, 56 seçim biti, 12–27 çift kimliğidir. EFI,
kimliği kalıcı `KemguRamOtp1` UEFI değişkenine kaydettikten sonra
tek seçime izin verir. Değişken 64 kimlikle sınırlıdır. Yazma hatası,
dolu kayıt, eksik işaret veya tekrar durumunda OTP reddedilir. PSK
etkilenmez. Bu işlem NVMe veya USB'ye yazmaz ancak firmware'in
kalıcı değişken deposunu değiştirir. Deneme yarıda kalsa dahi çifti
yenileyin. İşaretsiz defteri RAM'e kopyalamayın.

Kabuk ilk seçimde uyarır, kimliği ve sıfır imleçleri denetler, seçim
bitini ve CRC'yi kaydeder. Her aktarımda imleç malzeme okunmadan
önce yazılır. Aynı OVMF değişken dosyasıyla ikinci açılış eski imajı
tanır. Farklı bir makine, silinmiş veya geri alınmış UEFI deposu,
yeniden kimliklendirilmiş kopya ve tüm sanal makinenin eski anlık
görüntüsü bu korumanın dışındadır. İki uçtaki tüm kopyaları kaldırın.

### ARM64 deney kökü

VirtIO blok diskinizde kökün yanında ayrı bir test bölümü hazırlayın.
`python3 tools/g6/ramdisk.py build/deney73/cift/es build/deney73/arm.fat --arm`
64 MiB FAT32 üretir. `KEMRAM73` OEM alanlı bu ek bölümün kaynağı
yalnız okunur. Değişen en fazla 4096 sektör (2 MiB) RAM'de saklanır.
Ana FAT32 kökü ayrıca gereklidir. Kaynak bölümünü çalışma sırasında
değiştirmeyin. `gizli kok /ram/gizli` ve `gizli sec psk b` ile seçin.
`gizli kok usb` ARM'da varsayılan FAT köküne döner. Kalıcı EFI tanığı
olmayan bu yolda OTP kapalıdır. Sınama QEMU virt üzerinde yapılır.
Pi'de bu yol aynı VirtIO blok desteği varsa kullanılabilir.
