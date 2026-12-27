# Dalga 108 bulguları

## H6 seri masaüstü

İmzalı ağ imajına örnek bir 4×1 PNG eklendi. `python3 tools/yuk/masa108.py --seri unix:build/seri.sock --sure 3600`
açık seri kabuk, boş /ram, boş süreç tablosu ve bu imajı bekler. Fiziksel seri uç
için yalnızca `--seri` değeri değişir. `--sure 0` tek turdur. Diğer süreler
en az üç tam dakikadır. `--gunluk` ham seri kaydının yolunu belirler.
İki ısınma turundan sonra dakikada bir altı uygulama ve iki ayrı pencere
yönetimi turu yapılır. Her kontrolde konuk RGB bölgelerinin SHA-256
özetlerini seriye yazar. Beklenen değerler PSF yazı tipi ve konak çizim
modelinden üretilir. Görev yöneticisinde değişen CPU satırı yerine sütun
başlıkları örneklenir. İşin bitişi PID ve bekleme sonucuyla da sınanır.
PID sarımından sonra sunucu ilk yuvayı alabildiği için satır seçimi
`ps` çıktısında PID ve program adına göre yapılır.

Hat kopunca yeni uçta yarım komut silinir ve her defasında farklı bir
yankı doğrulanır. Masaüstünün yarım turu temizlenerek baştan oynatılır.
Eksik dakika, konuk saatinin geri gitmesi, yeniden açılış ve panik
başarısızlıktır. QEMU'da yalnızca aygıt sayaçları ile port eşlemesi QMP'den
okunur. Gerçek donanıma bağlanılmadı.

[Dakika tablosunda](codex108_dakika.tsv) ilk 60 tur önceki ELF önbelleğiyle,
tekrar 60 tur büyük önbellekle yapıldı. İki koşum 1024×768 çözünürlükte.
Kısa kapı ayrıca 1920×1080 kullanır. `sn` konakta ısınmadan beri geçen
saniye, `ms` konuk saati, `gecikme_ms` tüm tur süresidir. Yığın bayt
cinsinden ham değerden geçici bölge çıkarılarak ölçülür. `kopma` birikimli
sayaçtır. İki kesinti de ilk örnekten önce oluşturuldu. İlkinde dinleyici
aynı PID ile kaldı. İkinci koşumda masaüstü kopyalama sırasında kesildi.

| Koşum | Yığın | Boş çerçeve | FD / soket | Tur ortancası ms | En uzun ms |
|---|---:|---:|---:|---:|---:|
| İlk | 8.278.336 | 93.900 | 0 / 0 | 10.544,38 | 16.024,93 |
| Tekrar | 9.851.216 | 93.899 | 0 / 0 | 9.808,04 | 14.704,09 |

Dört kaynağın her iki koşumdaki Newey–West eğimi sıfır. Her on turda
1 KiB eklenen dizide eğim 101,12 bayt/dakika, sınır 10,73 ve karar
kırmızı. İkinci koşumda iç disk 5 ve USB 28 okuma bildirdi. İkisinde
de yazma sıfır.

## H5 ve H7 süreçler

Eski çekirdekte B çıkınca C'nin dosyası bulunamadı (iki yapılandırmada da
−2). Artık öksüzler kabuğun her turunda birer dilim alır. Ebeveynin geçici
ekran ve boru adresleri bırakılır. Sonraki kabuk kullanıcısının yetkileri
devralınmaz. Oturum kapanışında durdurulanlar da toplanır. Zincir her tur
yeni bayt, açıktan bırakılan dosya, tekrar bağlanılabilen TCP kapısı, son
süreç tablosu, soket yuvaları ve 3584 boş çerçeveyle sınandı.

| Deney | vCPU | Eski iç / dış ms | Yeni iç / dış ms |
|---|---:|---:|---:|
| TCP kabul | 1 | 1145 / 3001 | 100 / 1500 |
| TCP kabul | 4 | 1112 / 3005 | 102 / 1500 |
| Ekran | 1 | 1154 / 3001 | 100 / 1501 |
| Ekran | 4 | 1152 / 3017 | 100 / 1504 |

D-1130'un iki yolu da kusurluydu. Zaman aşımı ayarı sokette kalır.
Mutlak sınır, sinyal tesliminde saklanan çağrı alanına taşındı.
Dışa verilen boş ve boşluklu değerler çocukta da görünür, yerel değer
görünmez. D-1131 zaten doğruydu. Çocuk yaşarken −16, çıkışı ile beklenmesi
arasında 0 görülmesi gerekir.

## H6 ilk pencere

`make -j1 calistir_ilk108` x86_64 TCG, 1280×800, tek vCPU ve 20 açılış
kullanır. 104'ün seri Enter, canlı PID ve PSF başlık gözlemine, yalnız
geçici çekirdekte ve kullanıcı ELF'inde TSC sondaları eklendi. Konak
süresi QMP gözlem gecikmesini de içerir. Sondalar farklı sınırları ölçer.
Ayrı ortancalar toplanarak konak süresi elde edilemez.

| Ortanca ms | Önce | Sonra |
|---|---:|---:|
| PID → başlık, konak | 376,18 | 143,27 |
| ELF aktarımı | 269,68 | 19,45 |
| Sıra | 0,11 | 0,11 |
| Başlangıç | 0,21 | 0,19 |
| Giriş | 0,28 | 0,26 |
| Terminal | 43,73 | 47,64 |
| Ayar | 18,95 | 20,26 |
| Tampon | 0,10 | 0,10 |
| Temizleme | 12,64 | 14,39 |
| Çizim | 43,16 | 39,86 |
| Çubuk | 8,97 | 10,23 |
| Sunum | 12,95 | 10,64 |

Son programın 32 KiB segment önbelleği büyük ELF gerektiğinde 1,5 MiB'ye
büyür. Ek bellek maliyeti en çok 1504 KiB. Daha büyük program veya yetersiz
bellek durumunda disk yolu korunur. Soğuk okuma sınırı 16 KiB olarak kalır.
İçerik nesli, çalışma dizini veya program değişince plan geçersizleşir.
İlk açılış soğuk, sonraki 19'u sayaçla doğrulanan isabettir.

Üretim ELF'iyle `olcum104_iki_mimari` bağımsız olarak çalıştırıldı.
Her örnekte ilk başlıktan PID süresi çıkarıldı. 20 farkın ortancası
x86_64 için 162,00 ms, aarch64 için 25,00 ms. Üç aşamalı 107 turu ayrı
bir ölçümdür. 107'nin yedi tam GOP bölgesi karşılaştırması da geçti.

## H5–H7 tekil kapılar

[İlk ölçüm tablosu](codex108_olcum.tsv) hiçbir tekrar sonucu ile
değiştirilmedi. 300 kapı geçti, 19 kapı rc 2 döndürdü ve bir kapı
900 saniyede kesildi. İki çalışanın toplam kapı süresi 16.636,37 sn,
duvar süresi 10.246 sn. Son satırda konak çalışma dizini öneki ve
make dizin çıkış mesajı atlanır. Sessiz kapı (çıktı yok) olarak yazılır.

Aynı commit'in kendi Git dizini ve başlangıç ana dal referansı bulunan
iki kopyasında önce `python3 tools/kosucu/genis108.py`, ardından diğer
kopyada `python3 tools/kosucu/genis108.py --diger ../g/build/genis108`
çalıştırılabilir. İkinci çalışan sondan başlar. Tek çalışan da kullanılabilir.
Bitişten sonra `--birlestir` ile her iki `build/genis108/olcum.tsv` yolu
verilince eksik ve çift kapı denetlenir. Tekil make işlemi kendi içinde
birden çok QEMU açabilen bir hedef çalıştırabilir. Paylaşımlı konakta
iki konuk gerektiren testler için yer ayırmak gerekir.

Ölçüm için a38e78d6 kaynakları iki ayrı derleme dizinine açıldı.
Ortak bitiş zamanı 16.49.09, kapı başına tavan 900 saniye. Her süreç
kendi `make -j1` çağrısını yapar. Üst hedef çalıştırılmadı. Görevdeki
280 hedefe `D84_KUR` listesindeki 8 hedef eklendi. 31 kök kapısıyla
birlikte ayrıca `olcum104_iki_mimari` ölçüldü. Son satır tek başına
başarı ölçütü olamaz. Örneğin `calistir_x86_sabotaj100` son karşı
örneğin yakalandığını KIRMIZI ile bildiriyor ve 0 dönüyor.

- **Eski beklenti** — `dalga41-ayarlar`. Kurulu sistemde bozuk ayar
  dosyasının yedeği ve yeni varsayılan ayarlar artık diskte. Eski test
  ayrıştırıcı metnini arıyordu. Yeni test tek bir kurtarma bildirimi,
  ilk yedek yolu, bozuk dosyayla bayt eşitliği, tek varsayılan klavye
  satırı, UTC ve sıfır DNS denetliyor. Tekil yeniden koşum geçti.
- **Eski beklenti (ölçüm ortamı)** — `dalga63-konak` ve `dalga43-envanter`. Arşiv kopyasında `git ls-files`
  boş döndüğü için yüzey haritası karşılaştırması yanıltıcıydı. Görev
  commit'inin dizini ve Git indeksi aynı hale getirildi. Envanterin
  kullandığı `origin/main` referansı da kopyaya eklendi. Kaynak veya
  üretilmiş tablo değişmeden ikinci ölçüm geçti.
- **Eski beklenti (ölçüm ortamı)** — `dalga73-hat`. Tek konuk için konan yerel kilit
  eşzamanlı ikinci konuğun QMP soketini engelledi. İki konuklu kapılara
  iki yer ayrıldı.
- **Eski beklenti** — `dalga42-saglamlik` çalıştırıcısı varsayılan
  1800 saniye ister. 900 saniyelik ölçüm penceresine sığmaz. 877,5 sn
  sonunda son örnek alındı. Bu kesit üzerinden bellek kararı verilmedi.
  Öneri bu deneyi dayanıklılık sınıfında kendi süresiyle değerlendirmek.
- **Ürün kusuru** — `dalga42-ssh`. Tuşlara başlarken yukarı ok PTY'ye
  ulaşıyordu. Seçimsiz Ctrl+C ise istemciyi kapatıyordu. SSH komutunda
  artık 03 baytı boruya yazılır. Seçimin kopyalanması önceliklidir.
- **Eski beklenti** — `dalga62-duzen`. İlk başlığın çizilmiş olması
  listenin bittiğini göstermiyordu. Son Şule satırını bekledikten sonra
  aynı 128×80 alanın bütün pikselleri sınanır.
- **Ürün kusuru** — `dalga43-tarayici` ile bunu çalıştıran
  `dalga43-kapilari`, `dalga43-kilavuz`, `dalga60-masa`, `dalga61-qemu`, `dalga62-etkilesim`,
  `dalga62-qemu` ve `dalga63-okuyucu`. Alt+Sol,
  geri gidilecek sayfa yerine odaktaki okuyucuyu taşıyordu. Oturumda
  yatay Alt oklarını yalnız tarayıcı ve okuyucuya bırakmak kılavuzdaki
  gezinmeyi geri getirir. Diğer pencereler ve Alt+Shift korunur.
- **Eski beklenti** — `dalga43-etki-olcum`. Geçici `golgeli.kem` adına
  karşılık gelen mimari parça yok. Ad `masaustu.kem` olarak korununca
  `term_duzen_cagir` tanımı da geliyor. İki ELF eşitse ölçüm reddedilir.
- **Eski beklenti** — `dalga44-ekran`. Kurulu oturumda ekran ayarı artık
  kalıcı. İkinci açılışta %75 ve 5 saniye 1× ve 2× ölçekte sınanır.
  Kapanışta FAT üzerindeki ekran kaydı 75 ve 1 baytlarını taşımalıdır.
- **Eski beklenti** — `dalga46-arm-tani`. Echo artık tırnakları açıyor.
  Geçici panik çağrısı için bağımsız değişkenin eski yazımına bağlı
  kalmadan tek komut dalı seçilir.
- **Eski beklenti** — `dalga52-yedek`. Tanı yolunun günlükle birleştirdiği
  FLUSH koşulu değişmiş. Kesinti yalnız `kd_yaz_adimlari` içindeki
  başarıyla biten ilk USB veri FLUSH'ından sonra tetiklenir. Sınama FAT
  dizininde ve yeniden başlatılmış kabukta yarım arşivi kabul etmez.
- **Tekrarlanan tarif** — `tests/drivers/mk/44-dalga62.mk` içinde
  `dalga62-qemu` varsayılan kipte yalnız `dalga62-duzen`,
  `dalga62-etkilesim`, `dalga62-belge` önkoşullarından oluşuyor.
  `Makefile` içindeki `calistir_bm_x86_rtc_stres` de yalnız on RTC
  kapısına bağlı. Tekil ölçümde alt kapılar zaten sayılıyorsa bu iki
  üst adın ikinci kez ölçülmemesi önerilir. Hedefler kaldırılmadı.

### Tekrarların sonucu

İlk 20 kırmızının 18'i geçti. Dokuz hedefte ürün düzeltmesi gerekliydi
(uzak Ctrl+C ve yatay Alt okları), altısında eski test beklentisi ve
üçünde ölçüm ortamı düzeltildi. Bir kapının başka bir tekil kapının
birebir kopyası olduğu kanıtlanmadı. Yukarıdaki iki öneri yalnız alt
hedeflerin tekrarını önlemeye yöneliktir. Açık kalanlar 30 dakikalık
`dalga42-saglamlik` ve aşağıdaki derleme süresi deneyidir.

### Süre sınırları ve açık bulgu

`dalga56-oz` ilk ölçümde ve güncel çekirdekle yeniden koşulduğunda
`ir_elf.kem` derlemesinin 88,5 vCPU saniyesi sınırında durdu. Geçici
tanı kopyasında sessizlik denetimini duvar tavanına kadar gözledim.
`calistir /ev/bin/olc.elf alt` 42 döndürdü. `calistir /ev/bin/olc.elf tek`
218,58 vCPU saniyesinde beklenen tanıyla bitti. Sonraki `tam` girdisi
618,97 vCPU saniyesinde hâlâ yanıtsızdı. İşlem 648 saniyelik ikinci
duvar tavanında, tam deney 890 saniyede durdu. Önceki kalibrasyonun
ilk girdisi 32,71 vCPU saniyesiydi. Bu konakta ilk girdi süre
beklentisini aşıyor. Tam girdinin son durumu doğrulanamadı. İki
bütçe de asıl kapıda korundu. Bu bir performans bulgusudur. Yeni bir
derleyici veya ayırıcı kusuru kanıtlanmadı.

### 1.0 sonrası

Bu dalgada H5–H7 dışında bir özellik eklenmedi.

## Ek havuz · G76

Bilet sayacı ilerlemediğinde geçen 20 saniye artık BSP'nin 100 Hz
`kem_tik` değerinden gelir. Her CPU'nun kesmesini toplayıp süreyi
CPU sayısıyla çarpmıyoruz. Donmuş konuk için 80 saniyelik konak tavanı,
konuk içindeki 12 saniyelik ikinci aşama ve FIFO denetimleri korundu.
Sahte saatlerle 30 konak saniyesinde yalnız birkaç tık alan deney
geçiyor. İlerleme olmadan 2.000 tık veya durmuş konukla 80 konak
saniyesi dolduğunda deney reddediliyor.

TCG 2/4/8 ve KVM 2/4/8 vCPU sayıları 4.096, 8.192, 16.384 oldu.
İlk 8 CPU TCG denemesi konakta 80,017 sn, konukta 33,90 sn sonunda
14.238 bilete ulaştı. Çekişme kuralının verdiği ikinci turda konakta
32,208 sn, konukta 18,43 sn sonunda 16.384 biletin tamamı alındı.
İki fiziksel işlemciye sabitlenen 8 vCPU KVM deneyi 20 turu tamamladı.

## Ek havuz · sürekli PS/2 turu

`tests/qemu/omur105.py build/codegen x86_64 --sure 90 --aralik 0 --girdi qmp`
ile başlangıçtaki altı iş ve on ısınma turu sonrasında elde edilen
sonuçlar aşağıda. Kısa koşumdan sızıntı kararı çıkarılmadı.

| Yol | Tur | Ortanca ms | p99 ms |
|---|---:|---:|---:|
| İlk | 541 | 158,69 | 296,55 |
| Halka başı ve sonu birlikte | 543 | 157,78 | 314,53 |
| İki koordinat birlikte | 522 | 165,59 | 288,80 |
| Ayrıca yalnız başlığın 16 GOP satırı | 629 | 136,93 | 246,26 |

Son koşumun ilk dakikasında ortanca 136,57 ms. Serbest çerçeve 37.083,
açık FD 0. Aynı 58 hareket ve 4 düğme olayı ayrı ayrı gönderilir.
Gruplar en çok dört hareket içerir. Bir sonraki gruptan önce iki
koordinat doğrulanır. Her tuş ve düğme kenarının tüketilmesi beklenir.
Görüntüdeki üç başlık için gerçek GOP belleğinin ilgili 16 satırı
QMP ile okunur. Bağımsız PSF modelinin her BGR baytı karşılaştırılır.
Görüntüde kullanılmayan X baytı hesaba katılmaz.

`tests/qemu/gecikme107.py build/codegen --tur 50` aynı başlıkları
ayrıca QMP ekran görüntüsünde denetler. Yedi 1280×776 piksel özeti
ve tur başına olay sayısı korunur. Sondalı son 50 turda ortanca
130,00 ms, p99 176,00 ms, QMP yanıtlarını okurken geçen sürenin
ortancası 97,98 ms. Bu süre konuk çalışmasıyla örtüşür. QMP'nin
hesaplama maliyetini tek başına göstermez. Makine paylaşımlı olduğu
için bu sayılar fiziksel aygıt veya her yük için bir üst sınır vermez.
