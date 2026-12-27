# Dalga 107 ölçümleri

## A — Ağdan açılan sistem

Q35, TCG, 512 MiB, e1000e, OVMF, GOP 1280×800. Açılış, durdurulmuş
konuğu başlatma ile ilk seri `KABUK_HAZIR` arasındaki konak süresidir.
Önceki imajda yalnız masaüstü vardı. Sonraki imaj ayrıca üç ELF ve iki
betik taşır. Aynı makinedeki tekil sürelerden hızlanma sonucu çıkarılamaz.

| İmaj | KEMGU.RD bayt | Açılış sn |
|---|---:|---:|
| Önce, 8042 kapalı | 2.414.961 | 21,32 |
| Sonra, 8042 kapalı | 3.001.201 | 28,69 |
| Sonra, uzun koşu | 3.001.201 | 21,62 |

İmzalı FAT'ta BIN dizini varsa VFS kökü ve /ev aynı salt okunur bağa
gider. Bağ kaydının yazma hakkı veren kök biti kapalıdır. /ram başka
bir geçici dosya sistemidir. Eski BIN içermeyen imajlarda /mnt/agram
yazılabilir kalır. İmzalı sistemde kısa program adları yalnız /ev/bin
içinde çözülür. USB'den çalıştırma açık yol gerektirir.

Eski çekirdekte aynı USB ELF'i ve DHCP kirasıyla 8042 varken HTTP 200
alındı. `q35,i8042=off` ile seri bekleme döngüsü ağ paketlerini işliyor,
hazır çocuğa dilim vermiyordu. PID 1 sekiz saniye sonra hâlâ hazır,
0 dilim, 0 FD ve 0 soket gösterdi. Bağlantı kapandı. Onarımdan sonra aynı
döngü zamanlayıcıyı da ilerletiyor. İlk dilimden sonra 1 FD ve 1 soket
görüldü. Donanımdaki olayla aynı neden olduğu fiziksel olarak doğrulanmadı.

Aralıksız 33. bağlantı 32 kayıtlı TCP tablosunun TIME_WAIT sınırına
geldi. Kapı her 25 istekten sonra `ag tcp liste` ile kapanışı bekliyor.
200 ayrı bağlantının hiçbiri tekrarlanmıyor. Konak durum satırını,
başlık sırasını, satır sonlarını ve gövdeyi tek bayt dizisiyle denetliyor.

## B — PS/2 masaüstü turu

105'in 1280×800 kurulu imajında menü aç, ikinci terminali aç, Alt+F4
ile kapat. Her aşamada aynı PSF hücreleri QMP görüntüsünde aranıyor.
İlk ölçümde sondasız 23 turun ortancası 511,86 ms, p99 değeri 862,74 ms.
Görevdeki 460 ms farklı yükte alınmış bir başvuru değeridir.

Geçici çekirdek TSC farklarını kendi açılışındaki çevrim/ms katsayısına
böler. Her satır bağımsız ortancadır. Tur dışındaki ısınma ve sayaç okuması
hariçtir. Konuk dilimlerinin dışında kalan süreye olay bekleme, QMP
girdi ve ekran okuması, konak zamanlaması dahildir. Bir GOP kopyası
iki kez sayılmasın diye doğrudan yazım süresi aktarım çağrısından çıkarılır.

| Kalem (ms) | Önce, 8 tur | Sonra, 120 tur |
|---|---:|---:|
| Olay bekleme ve konak | 243,52 | 67,81 |
| Kullanıcı süreci, çizim ve olay işleme | 53,80 | 49,87 |
| Hücre çizimi | 88,56 | 6,46 |
| Satır ve dikdörtgen aktarım hazırlığı | 0,30 | 0,18 |
| Çerçeve tamponuna yazım | 2,92 | 2,73 |
| Süreç geçişi ve dilim yönetimi | 1,32 | 0,70 |
| Diğer sistem çağrıları | 7,07 | 0,97 |
| Tur ortancası | 408,96 | 137,78 |
| Tur p99 | 530,12 | 242,48 |

İki ayrı değişiklik yapıldı. Konuk daha önce fare her oynadığında menüyü
baştan çiziyordu. Artık alttan yenilenen alanların örttüğü satırları çizer.
İlk açılış, konum değişimi ve klavye seçiminde tamamını yeniler. Konakta
90 birimlik hareketler ayrı QMP komutları olarak en çok dörderli gider.
Son konum okunmadan sonraki grup gönderilmez. Tuş basma ve bırakma
kesmelerinin de tüketilmesi beklenir. Bu ikinci kazanım QEMU sürücüsüne
aittir, fiziksel makine hızlanması olarak yorumlanamaz.

Her tur 58 hareket ve dört fare düğmesi olayı verdi. Ortanca hücre çağrısı
391'den 34'e, süreç dilimi 70'ten 33'e indi. 120 turda 234.472–265.192
piksel aktarıldı. Kapı 62 olay, en çok 124 dilim, 360.000 piksel ve
olay başına en çok beş çizim çağrısı arıyor. Süre tanı amaçlıdır.
Eski ELF ile çıkarılan yedi 1280×776 RGB görüntüsünün SHA-256 özetleriyle
birebir eşitlik aranır. Değişken saat ve CPU şeridi dışarıdadır. PXE
seri kapısı ayrıca çubuğun sabit kısmını bağımsız PSF modeliyle sınar.

105'in sondasız tam giriş ve uygulama senaryosu sonrasında 90 saniyede
500 turda 163,91/308,34 ms ölçüldü. Hedefleri 13,91/8,34 ms aştı.
Bu koşu sondalı tablodan farklıdır. İlk dakikasında 154,49/298,82 ms,
üç turluk son kısa sayaç kapısında 160,00/162,37 ms görüldü. O kapıda
geçiş 0,93, kullanıcı 62,24, hücre 9,74, aktarım 0,26, GOP 3,32,
diğer sistem 1,31 ve dilim dışında 76,00 ms kaldı. Toplam sürenin
yaklaşık yarısı hâlâ konuk dilimlerinin dışında geçiyor.

## C — Tekrarlama

Depo kökünde `python3 -B tools/yuk/pxe107.py build/pxe107-kok` yeni
bir FAT kaynak dizini üretir. Kapıdaki paketleyici bu dizini test anahtarı
ile imzalar. Anahtarlar her konuğa özeldir. Örnekteki üç programın
yanında masaüstü ELF'i ve iki betik vardır. Açılış sonrası yönetici
kabuğu hazır ve DHCP bağlı olmalıdır.

`make -j1 calistir_pxe107 D105_GIRDI=seri` hem HTTP hem seri masaüstünü
aynı açılışta sınar. Hazır bir kabuğu yalnız seri yoldan sürmek için
`python3 -B tools/yuk/masa107.py --seri unix:build/seri.sock --gunluk build/masa.jsonl --tur 2`
kullanılır. Seri yol yerine yerel TTY de verilebilir. Bu sürücü ilk
pencere, ikinci terminal ve kapanışta duvarı, çubuğu, başlığı ve
içeriği konuk çözünürlüğünde bağımsız PSF modeliyle karşılaştırır.
Kayıt girişi açılır, her olayın işlendiği görülür ve kayıt kapatılır.
Seri oturum denetimi için QMP gerekmez.

Aynı hazır kabukta başka dinleyici yokken 24 saatlik sürücü örneği
`python3 -B tools/yuk/uzun107.py --seri unix:build/seri.sock --konak 127.0.0.1 --port 8080 --gunluk build/seri107.jsonl >build/kabul107.jsonl`.
Seri günlük yeni bir dosya olmalıdır. HTTP yönlendirme portu konaktan
konuğa 8080'e gider. Kısa QEMU kapısı boş bir yerel port seçer.
Her dakika HTTP yanıtı ile PID, ham yığın, geçici kapasite, net yığın,
boş çerçeve, FD ve soketler kaydedilir. Her onuncu dakika ayrıca çocuk
süreç, geçici dosya ve betik çalışır. Dakika kaçması, bozuk yanıt,
yeniden açılış veya panik koşuyu keser. Newey–West standart hatasının
dört katını aşan kaynak büyümesi veya boş çerçeve kaybı kırmızıdır.

## B — Teslim ölçümü ve kalan süre

`python3 -u tests/qemu/omur105.py build/codegen x86_64 --sure 180 --aralik 0`
son kılavuz üretiminden sonra 1.054 tur tamamladı. Ortanca 159,76 ms
(hedefin 9,76 ms üstü), p99 296,50 ms (sınırın 3,50 ms altı).
Boş 37.084 çerçeve ve 0 FD korundu.

Ayrı bir 318 turluk tanıda aynı çağrılara konak monoton saatiyle giriş ve
çıkış zamanı koydum. Aşağıdaki dilimler konuk süresini de kapsar, önceki
TSC tablosuna eklenmez. Üç PSF denetiminin 24,34 ms'si QMP görüntüsü,
1,21 ms'si yazı tipi okumasıydı. Basma ve bırakmayı birlikte gönderen
ikinci sürücü 445 turda 178,38 ms ortanca verdi. Bu denemeyi almadım.

| Konak çağrısı | Tur içi ortanca ms |
|---|---:|
| Fareyi hedefe ve park konumuna götürme | 83,02 |
| Düğme kesmelerini gönderme ve tüketimi bekleme | 33,09 |
| Alt+F4 tuşlarını gönderme ve tüketimi bekleme | 30,11 |
| Üç hücre alanını görüntüden doğrulama | 27,08 |
| Tanı koşusunun tamamı, tur başına | 174,34 |

104 ölçümünde ilk pencere ARM64'te 237,00 ms ve x86_64'te 621,60 ms
(her mimaride 20 örnek). Bu ölçüm oturum içindeki pencere turundan ayrıdır.

## A — Gerçek zamanlı QEMU kabulü

Son dakikanın bitişi 3.600,67 sn. 60 dakikada altı iş yüküyle kesinti
ve panik görülmedi. Ham yığın 8.495.696–8.954.784 bayt, kabuk bölgesi
65.584–524.672 bayt aralığındaydı. Geçici blokların gerçek kapasitesi
ile ham yığın aynı anda örneklendi. Sabit kalan net değer, bölge
kapasitesini dışarıda tutar. Bu yüzden iki ham sayaç da günlükte kalır.

| Kaynak | 60 örneğin her birindeki değer | Dakika başına eğim |
|---|---:|---:|
| Net yığın (bayt) | 8.430.112 | 0 |
| Boş çerçeve | 90.306 | 0 |
| Açık FD | 1 | 0 |
| Soket | 1 | 0 |

Aynı kayıtta her onuncu dakikadan itibaren birikimli 1.024 bayt
eklenince eğim 101,12 bayt/dk oldu. Newey–West standart hatası 2,68
ve eşik 10,73 bayt/dk. Kaynak denetimi bu seriyi reddetti. Bu deney
24 saatlik fiziksel makine kabulünün yerine geçmez.

## C — Sekiz saatlik oturum

Teslimden sonra bitti (26.12, 15.30–23.30, entegrasyonda okundu). `make calistir_omur105_8s`,
QEMU, iki mimari, her birinde 28.800 sn ve 1.921 tur, rc=0.

| Kaynak | x86_64 eğim | ARM64 eğim |
|---|---:|---:|
| Çekirdek yığını (bayt/sn) | 0 | -0,68 ± 0,26 (sınır 1,05) |
| Kullanıcı yığını | 0 | 0 |
| Boş çerçeve | 0 | 0 |
| Açık FD | 0 | 0 |

Saatlik tur ortancası x86_64'te 194 ms'den 114 ms'ye, ARM64'te 77 ms'den 62 ms'ye indi. İlk
saatlerde makinede başka işler vardı, fark bu yüzden ürüne bağlanamaz. Fiziksel makinede
sekiz saatlik koşu yapılmadı.

## Ek havuz

İlk pencere için 104 kapısının 20'şer örneğini iki aşamaya ayırdım.
Süreç kimliği yayımlanana kadarki ortanca ARM64'te 200,26 ms,
x86_64'te 225,70 ms. Her örnekte PID ile ilk pencere arasındaki süreyi
hesaplayıp ortancasını alınca 29,39 ve 402,37 ms çıktı. Farkın büyük
bölümü PID sonrasında. Karşılaştırma KVM ve TCG'yi de içeriyor.
İlk pencere farkı kapanmadı. Ana turdaki 150 ms hedefi sürekli ölçümde
sağlanamadığı için ek havuzda üretim kodu değiştirmedim.

## 1.0 sonrası

Ortak panik ekranı açık kaldı. x86_64 yolu önceden hazırlanan bir
kayıttan ekrana çiziyor. ARM64 tanı kancası ise diskteki tanı kaydı
için kuruluyor. Mevcut H5 ve H6 kabulünde iki mimaride aynı panik
ekranı koşulu yok. Yeni bir panik yazma yolu eklenmedi.

Doğrulanmış derleyici veya ayırıcı hatası yok. C107 numarası ayrılmadı.
