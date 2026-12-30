# Dalga 207 · x86-64 süreç ve ağ yolu

Taban ccfc445e2. [PC tabanı](codex207_ilk.tsv) ve [ARM64](codex207_arm.tsv)
aynı işlerde ölçüldü. Her satırda pencere başına çekirdek ve kullanıcı
komutları, iş başına toplam ve en pahalı beş simge var. Beşten az
simge çalıştıysa yalnız gözlenenler yazıldı. Derleyicinin içe açtığı
iş, çağıranın hanesinde. Çocuk ve ebeveyn aynı sanal adresleri kullandığı
için süreç ve boru işlerinde sıralama yalnız çekirdek simgelerini içeriyor.
Kullanıcı toplamına her iki ELF de dahil.

Tek vCPU, QEMU 8 TCG, ilk komut adresine göre çeviri bloğu sayımı.
ELF saat okumasının arkasındaki komutlar sınırda düzeltilir. Kesilen
bloklar ve kesmeler sayımı değiştirir. QEMU aynı REP komutunun her
yinelemesini sayabilir. Tablolar donanım süresi vermez. 20 pencere için
40 sınır, doğru çıktı sırası ve dört bağımsız piksel özeti aranır.

* Boş çağrı tanımsız 999 için -38 dönüşü. FD işi aynı süreçte tek bayt
  boru yazma ve okuma. PID, süreç başlatma, tek bayt ve akış, çizim ve
  UDP için [200'ün tanımı](codex200_bulgular.md) geçerli. Geçiş tek
  bayt gidiş dönüşünün yarısıdır, salt yazmaç maliyeti değildir.
* 4 ve 64 KiB işlerinde önce tamamı gider, sonra tamamı döner. Yön
  başına 1 ve 16 çağrı. Son yankı bütünüyle karşılaştırılır. Çocuk
  çıkış için EOF bekler. TCP, [199](codex199_bulgular.md) gönderiminde
  olduğu gibi 17 yankı, 32 KiB ve 4 MiB. Bağlantı ölçüm dışında,
  her yükün son baytına kadar denetim ve yanıt pencere içinde.
  PC E1000, ARM VirtIO. Sunucu yalnız 127.0.0.1'e bağlıdır.

## Mimari karşılaştırması

| Önceki iş | x86 tabanındaki karşılığı ve eksik kalan |
|---|---|
| 199 TX | Intel DD denetimi, bariyer ve toplu kapı bildirimi var. Kullanıcı soketinde tur başına tek kesit. ARM'ın ayrık başlık, uçuş ödüncü, grup gönderimi ve TSO pazarlığı yok. |
| 199 RX | Intel aygıt halkası ayrı. ARM'daki son okumaya kadar RX ödüncü, büyük RX ve used kesme yönetimi yok. |
| 200 yüzey | Dolgu, kaydırma, glif tablosu ve değişmeyen şerit aynı kullanıcı kaynağından geliyor. |
| 200 kopya | PC borusu her baytta halka indisi hesaplıyor. ARM'daki sözcük grupları yok. |
| 200 süreç | PC eşlenen öbek ve yığını önceden sıfırlıyor. ARM ilk dokunuşta çerçeve açabiliyor. |
| 203 giriş | PC'de COM1/2 kesmesi ve dolu halka maskesi var. PL011 ve GIC yerine IOAPIC, LAPIC ve HLT var. Desteklenmeyen portta yoklama kalıyor. |
| 203 çağrı | PID ek VFS vekiline gitmiyor ama genel dağıtıcı çalışıyor. Boruda geçici bölge, UDP'de genel ağ dağıtımı var. |
| 203 geçiş | PC her adımda aygıtları yokluyor, büyük bağlamı birkaç kez kopyalıyor ve bekleyeni tekrar deniyor. ARM uç başına bekleme maskesi kullanıyor. |

## Komut sayısı ve hedefler

[Son ölçüm](codex207_son.tsv) üç ayrı PC açılışının iş başına ortanca
satırıdır. İki kipin sayıları ve ilk beş işlev aynı açılıştan alınır.
İlk PC ve ARM64 birer açılıştır. TSV'de her kipin iş başına değeri
ilgili sütunun adede bölümüdür. Çok süreçli pencerelerde beşinci
çekirdek simgesi bile kullanıcı toplamından büyük çıktı.

| İş | x86 önce | x86 sonra | Önce / sonra | ARM64 | Sonra / ARM64 |
|---|---:|---:|---:|---:|---:|
| `bos` | 261,02 | 224,02 | 1,17 | 786,14 | 0,285 |
| `yaz` | 685,02 | 397,05 | 1,73 | 1051,54 | 0,378 |
| `oku` | 679,05 | 398,05 | 1,71 | 1232,52 | 0,323 |
| `pid` | 189,06 | 157,60 | 1,20 | 125,10 | 1,260 |
| `sayfa` | 4,55 | 4,55 | 1,00 | 1838,97 | 0,002 |
| `surec` | 2140212,12 | 2134079,12 | 1,00 | 439647,50 | 4,854 |
| `boru` | 15012,25 | 4950,20 | 3,03 | 5529,23 | 0,895 |
| `boru_akis` | 10575847,00 | 339673,00 | 31,14 | 1630488,00 | 0,208 |
| `dort` | 318107,12 | 7195,12 | 44,21 | 52994,75 | 0,136 |
| `altmisdort` | 5274269,00 | 165688,50 | 31,83 | 825553,00 | 0,201 |
| `ayir` | 32,09 | 32,09 | 1,00 | 28,08 | 1,143 |
| `iade` | 9,09 | 9,09 | 1,00 | 11,09 | 0,820 |
| `bilesik` | 25194,17 | 25194,17 | 1,00 | 26265,08 | 0,959 |
| `yazi` | 7671,02 | 7639,76 | 1,00 | 6088,08 | 1,255 |
| `kaydir` | 28843,09 | 28843,09 | 1,00 | 32133,61 | 0,898 |
| `sabit` | 24405,03 | 24342,52 | 1,00 | 28473,05 | 0,855 |
| `cift` | 1526,17 | 956,17 | 1,60 | 2557,23 | 0,374 |
| `tcp` | 25790,06 | 17068,19 | 1,51 | 36356,69 | 0,469 |
| `tcp_akis` | 1862741,00 | 264263,00 | 7,05 | 334789,00 | 0,789 |
| `buyuk` | 428863685,00 | 35576494,00 | 12,05 | 39254242,00 | 0,906 |
| `gecis` | 7506,12 | 2475,10 | 3,03 | 2764,62 | 0,895 |

20 bağımsız pencereden 19'u ARM64'ün 1,3 katını aşmadı. Altısı iki
hedefi de karşıladı. Bunlar dört boru işi ile 32 KiB ve 4 MiB TCP.
Türetilen geçiş de iki eşiği geçti. Diğer işlerde üç kat kazanım yok.

* **Süreç** iki hedefi de kaçırdı. Sekiz başlatmada `kxs_hazirla`
  9,49 milyon komut tutuyor. PC eşlediği kullanıcı sayfalarını başta
  temizliyor. Yalnız çerçeve ayırıcısındaki üç simgenin 6,52 milyon
  komutu bile ARM64 için hesaplanan 4,57 milyonluk pencere sınırını
  aşıyor. Ayırıcı kapsam dışında. Sayfa izinleri ve temizleme korundu.
  Bu fark aynı zamanda PC'de ilk dokunuşun neden ucuz olduğunu açıklar.
* **Çağrı** ölçümünde PID başına giriş koçanı ve `kdl_syscall_isle`
  toplam 93 komut. İz ve süre hesabı korunuyor. Üç kat hedefi iş
  başına 63 komut gerektirirdi. Boş çağrı, tek süreç FD, UDP ve kısa
  TCP işlerinde de dağıtım maliyeti kalıyor.
* **Çizim** kullanıcı ELF'si aynı. Kesmenin bir pencereye rastlaması
  çizim kazancı sayılmıyor. Ayırma ve iade de kullanıcı kodunda.
  ARM çalıştırılabilir kodu ve ortak ağ sürücüsü değişmedi.

## Uygulama ve ara ölçümler

1. `kxs_hizmet_olc` PID'yi doğrudan döndürüyor. `ks_ilet` yalnız
   etkin sürecin açık FD'sini, türünü ve yönünü doğruladıktan sonra
   geçici bölgeyi atlıyor. Boy ve adres sınamaları korunuyor.
   Boru sarımında en çok iki bitişik kopya, her birinde tam sözcükler
   ve kalan baytlar taşınıyor. 4 KiB tur ilk adımda 16.595 komuta indi.
2. BSP her boru için sekiz bekleyen bitini yönetiyor. Veri ve yer
   bildirimleri o borunun maskesini açıyor. Kapanış, ölüm, sinyal ve
   eski yönlendirme yolunda sayaçlar tekrar inceleniyor. Sırası gelen
   aday hazır oluşu yeniden doğruluyor. Böylece ilk okuyucunun tükettiği
   veri ikinciye verilmez. Büyük bağlam her taramada kopyalanmıyor.
   Kesme bildiren boş ağ kartı aynı tıkta yeniden yoklanmıyor.
   Tek bayt tur ara ölçümde 14.346'dan 4.848 komuta indi.
3. UDP geri döngü kuyruğunda kaynak, hedef, doluluk ve kısaltma korunuyor.
   TCP'de yalnız sahibinin halkasına ve boş alana yazılıyor. Pencere,
   yeniden gönderim ve sıra kararları ortak `tcp_ayrik_cikar` ve
   `tcp_cikar` yolunda. Gönderim reddedilince önceki durum geri yükleniyor.
   4 MiB için toplu gönderim 114.905.277, ayrık başlık 110.944.886
   komut tuttu. Uzak IPv4 uygulama soketindeki dört baytlık ara düzen
   kaldırıldı. Tek baytlık TX halkası, hizasız sözcük toplamı ve
   sıkışık çerçeveyle son değer 35.576.494 oldu. Yerel, IPv6 ve
   dahili bağlantılar eski gösterimle açılır. Yuva yeniden kullanılırken
   genişlik her defasında kurulur.

## Yeniden ölçme

Depo kökünde `tests/cekirdek207/olc207.py` PC imajını hazırlar.
`--pc build/onbellek197_pc` hazır imajı seçer. ARM için önce
`make -j1 calistir_kem_os_arm`, ardından `tests/cekirdek207/olc207.py --arm`.
Gerçek x86 Linux konağında tek komut aşağıdadır.

```sh
tests/cekirdek207/olc207.py --kvm
```

KVM erişimi ve etkinliği zorunlu. Çıktı TSC/µs, iş başına TSC farkı
ve konuğun PIT kalibrasyonundan yaklaşık ns verir. TSC farkı kesme ve
konak beklemelerini içerir. Bu ARM64 konakta x86 KVM ölçülmedi.

## Doğruluk ve bozma kapısı

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_ipc207
```

Kapı tek seferde bir QEMU açar. İlk açılışta 20 pencerenin sayıları
[kapıdaki tavanlarla](../../tests/cekirdek207/kapi207.py) karşılaştırılır.
Her pencereyi sıfıra indiren ve tam tavana çıkaran 40 olumsuz örnek de
reddedilmelidir. Tavanlar kesme ve TCP zamanlaması için pay içerir.
Performans hedefleri yukarıda ayrıca raporlanmıştır.

* QMP ile 2 ve 4 vCPU doğrulanır. Her açılışta 12 kez boru ve çocuk
  kaydı alınır. Çocuk durum 8'e geçmeden veri, kapatma veya sinyal
  verilmez. İkinci kez beklemenin reddi, son okuyucuda EPIPE, son
  yazıcıda EOF ve işlem sonunda boş havuz denetlenir.
* Ters yön, geçersiz FD, boy ve adres önceliği, hizasız sarma, iki
  bekleyenin birer bayt alması, dolu halkada yeterli yer bekleme,
  UDP kaynak bilgisi, paket kaybı ve kısaltma ayrı işlerdir.
  Ctrl+C bekleyen ön plan sürecine gönderilir. Kabuk sonuç 143 vermeli.
  Önceden saklanan taban çekirdeğinde aynı ELF sınamaları
  `python3 -B tests/cekirdek207/sira207.py --taban build/d207/taban`
  ile yinelenebilir. Bu yol eski maskesiz çekirdekte sürecin durumunu okur.
* [Bozma aracı](../../tests/cekirdek207/boz207.py) her denemede
  üretim ELF'sinin ayrı geçici kopyasında tek makine komutunu değiştirir.
  Hedef simge, tekil eşleşme, yürütülebilir kesim ve yüklenen baytlar
  doğrulanır. Kalıcı ESP ve çekirdek değişmez.

| Bozulan kural | Zorunlu gözlem |
|---|---|
| Veri bildirimini kaldır | Bir bayt hazır, ebeveyn durum 6, çocuk 8 ve bekleyen biti dört tık sonra da dolu |
| Kapanış bildirimini kaldır | Yazıcı sayısı sıfır, boş boruda aynı bekleme sürüyor |
| FD yönü denetimini değiştir | Okuyucu ucundan yazma hatalı kabul edilir, test 42 döner |
| Halka başının düşük bitini sil | Eski ve yeni verinin sınırı kayar, test 54 döner |

Zaman aşımı, önyükleme hatası veya başka bir çıkış kodu bozma kanıtı
sayılmaz. Belge envanteri yalnız kök ve `belgeler/` altındaki Markdown
dosyalarını kapsar. Bu dalgada bu kümeye yeni belge eklenmedi.
