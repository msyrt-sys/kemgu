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
