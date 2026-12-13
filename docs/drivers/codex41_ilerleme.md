# Dalga 41 ilerlemesi

## 1 — Boş iç diske kurulum

- `kur nvme0` USB'den açılmış konukta GPT, FAT32 ESP, ELF sistem bölümü ve FAT32 veri bölümü oluşturdu. Açılış diski ve küçük hedef açık hatayla reddedildi. Dolu hedef bu bölümde yazılmadan bırakılıyor.
- `make -f tests/drivers/Makefile.drivers dalga41-kur` x86_64 QEMU/OVMF üzerinde C ve öz derleyiciyle geçti. Konak iki GPT kopyasını ve CRC'lerini, ESP'deki EFI/ELF dosyalarını ve sistem bölümü ELF'sini doğruladı. USB'siz ikincil açılışta kabuk hazır işareti alındı.
- Sistem bölümüne aktarımda ELF'nin ilk baytını sıfırlayan C mutasyonu derlendi ve bağımsız sistem bölümü karşılaştırması başarısız oldu. Temiz kaynakla iki derleyici geçti. Günlükler `build/dalga41/mut1-c.log` ve `build/dalga41/kur-tekkez.log` altında.
- GPT yazımının mevcut kapısı iki derleyicide ve sürücü lint hedefi geçti. LLVM araçları ve mevcut kök derleme hedefleri kullanıldı.

## 2 — Kurulumun yeniden denenmesi

- Hedefte CRC32 korumalı kurulum kaydı ilk kalıcı yazımdır. Yeniden deneme hedef geometrisini ve kaynak ESP kimliğini eşleştirir. ESP, sistem ve veri yazımları kalıcı olduktan sonra iki GPT kopyası, ardından koruyucu MBR yayımlanır.
- `make -f tests/drivers/Makefile.drivers dalga41-kur-saglamlik` C ve öz derleyicide sistem, ESP ve veri aşamalarında QMP `quit` uyguladı. Altı kesintide MBR yayımlanmamıştı. Her yeniden deneme üç bölümü doğrulanabilir durumda bıraktı. Bozuk GPT, EROFS döndüren sanal aygıt ve içinde tanık verisi bulunan disk yazılmadan kaldı.
- Kurulum kaydını sıfırlayan C mutasyonu ilk kesintide kayıt imzası/CRC denetimine takıldı. Normal günlük `build/dalga41/kur-saglamlik.log`, mutasyon günlüğü `build/dalga41/mut2-c.log` altında.

## 3 — Firmware açılış sırası

- ESP, standart `\EFI\BOOT\BOOTX64.EFI` ve üretici yolu `\EFI\KEMGU\KEMGU.EFI` içerir. İlk iç disk açılışında EFI köprüsü kurulum işaretini okur, GPT bölüm kimliğine bağlı bir `Boot####` girdisi ekler ve `BootOrder` başına taşır.
- İki derleyicide USB'siz ilk açılış ve aynı OVMF değişken kopyasıyla USB takılı ikinci açılış iç NVMe diske ulaştı. Konak kâhini `BootOrder`, `Boot####`, bileşen yolu, uç düğümü ve GPT kimliğini değişken dosyasından bağımsız okudu. İkinci açılış değişkeni yeniden yazmadı.
- `BootOrder` yazımını çıkaran EFI mutasyonu derlendi. Konuk kabuğa ulaştı ama kapı beklenen firmware sıra kaydının bulunmadığını bildirdi. Normal günlük `build/dalga41/kur-3.log`, mutasyon günlüğü `build/dalga41/mut3-c.log` altında.

## 4 — Kalıcı ayar dosyası

- Kurulu x86 sistem açılışta veri bölümünden `/ayarlar/sistem.cfg` okur. Tuş düzeni, sabit saat farkı, ekran kipi, DHCP/sabit IPv4 ve DNS seçimi doğrulanır. Bozuk alan tüm dosyayı varsayılanlara döndürür ve uyarı verir.
- `make -f tests/drivers/Makefile.drivers dalga41-ayarlar` iki derleyicide ayrıştırıcıyı ve gerçek QEMU'da US tuş dizilimini, +03:00 saat farkını, 800×600 ekran kipini, sabit IPv4 adresini ve DNS seçimini doğruladı. FAT okuyucu SSH ve TLS yollarındaki tanık dosyalarının `/ayarlar` altında olduğunu gördü. Yinelenen anahtarla yeniden açılışta varsayılanlar yüklendi.
- Yinelenen anahtarı kabul eden mutasyon birim kapısında çıkış 4 verdi. Normal günlük `build/dalga41/ayarlar.log`, mutasyon günlüğü `build/dalga41/mut4.log` altında. Lint, kapı-yüzey ve seçici kapısı geçti.

## 5 — Kurulu diskte `/ev` kalıcılığı

- `make -f tests/drivers/Makefile.drivers dalga41-kalici` C ve öz derleyiciyle boş NVMe ve AHCI disklerine kurulum yaptı. USB çıkarıldıktan sonra `/ev` içinde yazılan dosya S5 ile kapatılıp açılan konukta aynı baytları verdi.
- Dört hücrede konuk ve bağımsız FAT okuyucusu SHA-256 değerini `2ed8d234e67e6a713370d5782aa0e65f02d65ccc549758e8f12e0810301d4297` olarak ölçtü. Ana/yedek FAT ve FSInfo eşleşti, sekiz `fsck.fat -n` denetimi temiz çıktı.
- Veriye bir bayt ekleyen C mutasyonu konuk özetinde `659d74ea84d2a670bbf9a77fec8fd065c2b84ee8ae6a04ff06e12a85a2e88ab5` ile yakalandı. Günlükler `build/dalga41/kalici.log` ve `build/dalga41/mut5-c.log` altında.

## Ara tam takım 5

`make -k -j10 --output-sync=target test_tumu_hizli` temiz `fe2b87a4` üzerinde yerel makine ve yapılandırılmış ağ koşucusuyla tamamlandı. Duvar süresi 20 dk 32 sn, birleşik çıkış 0. Zaman raporu 263 ölçülen kapı bildirdi. Yerel disk denetiminde geçici dizin kalmadı. En uzun ölçüm düzenleyici kapısında 12 dk 17 sn sürdü ve süre bütçesi uyarısı verdi. Günlük `build/dalga41/ara5.log`, rapor `build/dalga41/ara5.rapor.txt` altında.

## 6 — FAT32 güç kesintisi

- `make -f tests/drivers/Makefile.drivers dalga41-guc-kes` USB'den gerçekten kurulmuş NVMe'nin bağımsız kopyalarında 100 güç kesintisi uyguladı. C tohumları 410600–410649 ve öz derleyici tohumları 410650–410699. USB, kesinti ve onarım açılışlarında yoktu.
- Tüm konuklar yeniden kabuğa ulaştı. FAT kopyaları, FSInfo, iki temiz bit ve `fsck.fat -n` doğrulandı. Yazılan dosya eski veya tamamlanmış yeni baytlarını verdi ve kardeş dosya değişmedi. İki FAT kopyasına kasıtlı olarak bozuk zincir yazıldığında dosya okuması `HATA fat bozuk zincir` verdi, kardeş dosya okunabildi.
- Etkin günlüğün yeniden oynatılmasını atlayan mutasyon iki derleyicide de FAT kopyası farkı ve 25 sahipsiz küme üretti. Günlükler `build/dalga41/guc-kes.log`, `build/dalga41/mut6-c.log` ve `build/dalga41/mut6-self.log` altında.

## 7 — Ayarları düzenleme

- `ayarlar` değerleri listeler. `ayarlar yaz` birden fazla alanı birlikte doğrular ve FAT günlüğüyle sakladıktan sonra uygular. Masaüstü penceresi listeyi ve komut girdisini gösterir, Esc ile kapanır.
- `make -f tests/drivers/Makefile.drivers dalga41-ayar-duzenle` iki derleyicide pencereyi QMP piksel örneğiyle, +02:00 saat farkını ve 800×600 ekran kipini canlı ve yeniden açılışta doğruladı. Yinelenen ayar reddedildi. Konak FAT okuyucusu son değerleri gördü. Yardım tablosu ve kılavuz örnekleri aynı commit'te güncellendi.
- Ayarları saklayıp canlı uygulamayı atlayan C mutasyonu beklenen `EKRAN 800x600` çıktısını vermedi. `build/dalga41/ayar-duzenle.log` ve `build/dalga41/mut7-c.log` sonuçları içerir.

## 8 — İmzalı sistem paketi

- Ed25519 imzalı başlık sürümü, hedef mimariyi, imaj uzunluğunu ve SHA-256 özetini bağlar. Paket aracı yerel test anahtarlarını `build/` altında üretti. `/KEMGU/YAYINCI.PUB` açık anahtarı kurulu ESP'ye taşındı.
- `make -f tests/drivers/Makefile.drivers dalga41-paket dalga41-yayinci-esp` iki derleyicide olumlu paketi, eski sürümü, yanlış mimariyi, yanlış anahtarı, bozuk imza ve özeti, geçersiz uzunlukları ve kurulumdan sonraki ESP içeriğini doğruladı.
- SHA-256 farkını kabul eden C mutasyonu ilk değiştirilmiş imajda çıkış 4 verdi. Günlükler `build/dalga41/paket.log`, `build/dalga41/yayinci-esp.log` ve `build/dalga41/mut8.log` altında.

## 9 — HTTPS güncellemesi ve B bölümü

- `guncelle` HTTPS paketini kurulu sistemin 16 MiB `/ram` alanına alır. ESP'deki indirme aracı TLS sertifikasını doğrular. Yayıncı imzası, sürüm ve imaj özeti denetlendikten sonra B bölümü yazılır ve açılış kaydı son yazımla yayımlanır.
- `make -f tests/drivers/Makefile.drivers dalga41-guncelle` iki derleyicide yalnız geri döngüye bağlı HTTPS kâhinini, geçersiz imza ve özette tüm disk SHA-256 değerinin korunmasını, eski sürüm reddini ve A baytları değişmeden B'den açılışı doğruladı.
- B'nin açılış kaydını sıfırlayan C mutasyonunda indirme ve veri aktarımı başarılıydı. Bağımsız sektör kâhini yayımlanan kaydı bulamadı. Günlükler `build/dalga41/guncelle.log` ve `build/dalga41/mut9-c.log` altında.

## 10 — A/B sağlık ve geri dönüş

- UEFI deneme sayısını çekirdeğe geçmeden önce B'nin kontrol sektöründe azaltır ve diske aktarır. Kabuk hazır olduğunda çekirdek aynı bölüm ve sürüm için sağlıklı kaydını yazar. Sonraki açılışlar sağlıklı B'yi kullanır.
- `make -f Makefile -f tests/drivers/Makefile.drivers -j2 --output-sync=target _dalga41-guncelle _dalga41-ab` iki derleyicide B'nin sağlık kaydını iki açılışta doğruladı. İmzalı, girişte duran ELF üç ayrı QEMU açılışında 2, 1, 0 sayacını bıraktı. Dördüncü açılış ham A bölümünden kabuğa ulaştı. A'nın baytları korundu, B durumu 3 oldu.
- EFI'nin denemeyi azaltmasını atlayan mutasyon, ilk başarısız açılıştan sonra kalan deneme sayısı denetiminde yakalandı. Günlükler `build/dalga41/guncel10.log` ve `build/dalga41/mut10.log` altında. Tamamen duran konukta bir sonraki açılışı sıfırlama veya güç çevrimi başlatır.

## Ara tam takım 10

`make -k -j10 --output-sync=target test_tumu_hizli` temiz `da6ebbbc` üzerinde `KOSUCU=yerel` ile çıkış 0 verdi. Duvar süresi 22 dk 03 sn, ölçülen kapı sayısı 262. Disk denetiminde geçici dizin kalmadı. Ana günlük `build/dalga41/ara10.log`, zaman raporu `build/dalga41/ara10.rapor.txt` altında.

İlk bölünmüş koşumda kapı haritası ve SNTP kırmızıydı. Harita yenilendi, SNTP iki derleyiciyle üç ayrı yerel koşumda geçti. Sonraki iki bölünmüş koşumun yerel parçaları yeşildi. Ağ koşucusunda sırasıyla ayrıştırıcı klavye beklemesi ve `program15` USB okuması hata verdi. Bu kapılar da üçer yerel tekrarda, iki derleyiciyle yeşildi. Ayrıntılar C41-003 altında.

## 11 — İsteğe bağlı oturum geri yükleme

- `ayarlar yaz oturum=acik` seçiliyken temiz kapanış, etkin sanal terminali, çalışma dizinlerini ve Ayarlar penceresinin durumunu veri bölümüne kaydeder. Açılışta yalnız var olan dizinler uygulanır. Bozuk kayıt uyarıyla geçilir. Kimlik doğrulanan sistemde kayıt kök kullanıcının oturumuna girince uygulanır.
- Masaüstü uygulaması Esc ile kapanırken açık pencere kümesini, önden arkaya sıralamayı, konumları, boyutları ve terminal dizinlerini saklar. Sonraki başlatmada yerleşimi yükler.
- `make -f tests/drivers/Makefile.drivers dalga41-oturum` iki derleyicide iki terminal dizinini, ekran pikselinden Ayarlar penceresini, kapalı seçeneği, bozuk kayıt reddini ve masaüstünde kapalı pencerenin durumunu doğruladı. Ayarlar penceresini geri yüklemeyen mutasyonu iki derleyicide QMP piksel kâhini yakaladı. Günlükler `build/dalga41/oturum-tam.log`, `build/dalga41/mut11-c.log` ve `build/dalga41/mut11-self.log` altında.

## 12 — Masaüstü durum çubuğu

- Kurulu masaüstü saat dilimini uygular, bağlantı durumunu gösterir ve veri bölümünün doluluğu ile kullanılan fiziksel çerçeve oranını yazdırır. Disk ölçümü geçerli FAT32 FSInfo sayacından, bellek ölçümü fiziksel çerçeve ayırıcısından gelir.
- `make -f tests/drivers/Makefile.drivers dalga41-durum` iki derleyicide toplam 128 zaman damgalı ekran örneğini doğruladı. QMP RTC yerel saat için +02:00 ile karşılaştırıldı ve ağ bağlantısı her örnekte değiştirildi. FAT zincirlerini sayan konak okuyucusu boş imajda yüzde 0, dolu imajda C için yüzde 38 ve öz derleyici için yüzde 39 ölçtü. Bağımsız QMP çerçeve bit haritası iki derleyicide de yüzde 32 bellek kullanımı verdi.
- Disk yüzdesini 99'a sabitleyen mutasyonu ekran kâhini reddetti. Günlükler `build/dalga41/durum12.log`, `build/dalga41/mut12.log` ve `build/dalga41/mut12-self.log` altında.

## 13 — Güvenli kapanış ve yeniden başlatma

- `kapat` ve `yeniden_baslat` açık süreç kaynaklarını mevcut tanıtıcı kapatma yoluyla bırakır. FAT32 günlük ve kirli bit işlemleri tamamlanınca ACPI S5 veya donanım sıfırlama yolu çalışır. Eski yeniden başlatma yazımları kabul edilir.
- `make -f tests/drivers/Makefile.drivers dalga41-kapanis` iki derleyicide yazılabilir dosyası açık, uyuyan bir kullanıcı süreciyle başladı. QMP konuk kaynaklı S5 ve RESET olaylarını gördü. S5 sonrasında sürecin tüm fiziksel çerçeveleri geri dönmüştü. Her işlemden sonra iki FAT kopyası, temiz bit, temiz günlük, dosya içeriği ve `fsck.fat -n` doğrulandı.
- Açık süreçleri kapatmayı atlayan mutasyonda QMP çerçeve sayacı 3.594 çerçeve eksik kaldığını gösterdi. Günlükler `build/dalga41/kapanis13.log` ve `build/dalga41/mut13.log` altında.

## 14 — Hızlandırılmış uzun koşum

- `make -j2 --output-sync=target -f tests/drivers/Makefile.drivers dalga41-uzun` iki derleyicide ayrı kurulu NVMe konuklarıyla çıkış 0 verdi. Her konukta 10.000 UART kabuk komutu, 200 Ed25519 doğrulamalı SSH exec oturumu, 500 HTTPS indirmesi ve 1.073.741.824 bayt FAT32 okuması doğrulandı. Sunucular geri döngüye bağlıydı. Var olan 64 MiB dosya akış sınırıyla 16 okuma yapıldı. Konuk her parçayı denetledi, QMP NVMe sayaçları toplam aktarımı doğruladı.
- Ölçülen büyüklük `kem_heap_kullanimi` işlevinin verdiği `kem_bump - __heap_start` sınırıdır. İlk büyümeden sonra her iş yükünün son örnekleri sabit kaldı. Boş fiziksel çerçeve sayısı tüm koşum boyunca C'de 41.090, öz derleyicide 40.900 idi. Tüm ölçüm noktalarında açık kullanıcı sürecinin yuva maskesi sıfırdı.

| İş yükü | C başlangıç → son, bayt | Öz başlangıç → son, bayt |
| --- | ---: | ---: |
| Kabuk | 1.836.944 → 2.296.032 | 2.876.032 → 2.876.032 |
| SSH | 2.623.952 → 13.510.896 | 4.056.544 → 4.712.384 |
| HTTPS | 13.510.896 → 14.625.824 | 4.712.384 → 4.909.136 |
| FAT32 okuma | 14.625.824 → 14.625.824 | 4.909.136 → 4.909.136 |

- C'de son sabit ayırıcı sınırı 500. kabuk komutunda, 110. SSH oturumunda ve 50. HTTPS isteğinde görüldü. Öz derleyicide kabuk başlangıçtan itibaren sabitti. SSH 10. oturumda ve HTTPS 25. istekte son sınırına oturdu. Son sabit aralıklarda artış tur başına sıfır bayt olarak ölçüldü.
- Disk okumadan başarı çıktısı üreten konuk mutasyonu her iki derleyicide gerçek QMP byte sayımında reddedildi. Günlük `build/dalga41/uzun14.log`, ham sayaçlar `build/dalga41/uzun14-c.jsonl` ve `build/dalga41/uzun14-self.jsonl` altında.

## 15 — Altı saatlik gerçek zamanlı koşum

`make -j2 --output-sync=target -f tests/drivers/Makefile.drivers dalga41-bosta`, C ve öz derleyiciyle oluşturulan iki kurulu NVMe konuğunu altı saat çalıştırdı. Her 60 saniyede QMP çalışma durumu, konuk zamanlayıcısının ilerleyişi ve bellek sayaçları ölçüldü. Her on dakikada FAT32’ye tanık yazıldı, her yarım saatte masaüstü açılıp saat, disk ve bellek durumu denetlendi. S5 sonrasında FAT32 günlüğü, iki FAT kopyası, FSInfo, son tanık baytları ve `fsck.fat -n` doğrulandı.

| Derleyici | Gerçek süre, sn | Örnek | Kabuk kullanımı | Masaüstü kullanımı | Heap ilk → son, bayt | Boş çerçeve en az → en çok |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 21600,894 | 361 | 36 | 12 | 2.492.784 → 3.607.712 | 43.478 → 43.478 |
| Öz | 21602,826 | 361 | 36 | 12 | 3.990.960 → 3.990.960 | 43.288 → 43.288 |

Ayırıcı sınırı son değerine C’de 20.400. saniyede, öz derleyicide 0. saniyede ulaştı. Tüm örneklerde açık kullanıcı süreci sayısı sıfırdı. QMP ile duraklatılan iki mutasyon ilk örnekte reddedildi. Günlük `build/dalga41/bosta15.log`, örnekler `build/dalga41/bosta15-c.jsonl` ve `build/dalga41/bosta15-self.jsonl` altında.

| Derleyici | Örnek, sn | Heap farkı, bayt | Örnek öncesindeki kullanım |
| --- | ---: | ---: | --- |
| C | 1.800 | 131.168 | Kabuk ve masaüstü |
| C | 3.600 | 196.752 | Kabuk ve masaüstü |
| C | 16.200 | 196.752 | Kabuk ve masaüstü |
| C | 19.200 | 131.168 | Kabuk |
| C | 19.800 | 393.504 | Kabuk ve masaüstü |
| C | 20.400 | 65.584 | Kabuk |

## Ara tam takım 15

`make -k -j10 --output-sync=target test_tumu_hizli`, `0e3189e6` üzerinde yerel makine ve ağ koşucusuyla ikinci denemede çıkış 0 verdi. Duvar süresi 15 dk 24 sn, zaman raporunda 262 ölçülen kapı vardı. İlk denemede ağdaki `calistir_bm_x86_kaynak_cocuk_bolum_self_6` kırmızıydı. Yalıtılmış üç tekrar ve ikinci bölünmüş koşum geçti. Ana günlük `build/dalga41/ara15-ikinci.log`, tekrar günlükleri `build/dalga41/ara15-kaynak-tekrar-*.log` altında.

## 16 — Kullanıcı kılavuzu

- Diske kurulum bölümü NVMe ve AHCI örneklerini, boş hedef koşulunu ve kesintiden sonra yeniden denemeyi açıklar. Ayarlar bölümü kalıcı metin dosyasını, canlı düzenlemeyi ve oturum seçimini kapsar. Güncelleme bölümü HTTPS örneğini, imza ve özet denetimini ve A/B geri dönüşünü açıklar.
- Kılavuz örnekleri mevcut QEMU kapılarıyla eşleşti. `make -f tests/drivers/Makefile.drivers lint` 183 örnek, 491 komut ve 150 kâhini doğruladı. Konuk kılavuzu dizini 74 konuyla yeniden üretildi.
- AHCI örneğini bellekte `kur sata99` olarak değiştiren mutasyonu kılavuz denetimi reddetti. Günlükler `build/dalga41/kilavuz16-lint.log` ve `build/dalga41/mut16.log` altında.

## Ek 3 — Güncelleme kanalı

- `guncelle --denetle` yayıncı anahtarıyla imzalanmış 128 baytlık kanal bildirimini okur ve çalışan sürümü adayla karşılaştırır. Kararlı ve deneme kanalları tanınır. Bildirim türü sistem paketi başlığından ayrıdır.
- `make -f tests/drivers/Makefile.drivers dalga41-kanal` iki derleyicide daha yeni ve eşit sürümü, bozuk imza ve yanlış başlık reddini, yalnız bildirim URL’lerine erişildiğini ve tüm iç disk özetinin korunduğunu doğruladı. Eşit sürümü yeni sayan C mutasyonu QEMU çıktı denetiminde yakalandı. Günlükler `build/dalga41/ek3.log` ve `build/dalga41/ek3-mut.log` altında.

## Ek 2 — Ağdan kurulum

- Tek ESP içeren kurulum kaynağı EFI imajına seyrek sayfalar halinde eklenir. TFTP veya HTTP ile açılan konuk RAM’deki ESP’yi aynı kurucuya kaynak olarak verir.
- `make -f tests/drivers/Makefile.drivers dalga41-ag-kur` C ve öz derleyicide iki protokolle USB olmadan kurdu. Konak GPT’yi, ESP’yi, A imajını ve veri bölümünü ayrı ayrı doğruladı. Dört imaj da ağ olmadan iç NVMe’den açıldı. Kurulum kaynağı içermeyen ağ imajı hedefi değiştirmeden reddedildi.
- RAM kaynağını bağlama ad alanına yayımlamayan C mutasyonunu QEMU kapısı yakaladı. Günlükler `build/dalga41/ek2.log` ve `build/dalga41/ek2-mut.log` altında.

## Ek 1 — Şifreli veri bölümü

- `kur --sifreli` açılış ve sistem bölümlerini ortak kurulum yoluyla yazar. Veri bölümünde parola anahtarı PBKDF2-HMAC-SHA256 ile türetilir. ChaCha20-Poly1305 her yayımlanmış sektörün adresini ve sıra numarasını bağlar. Eski yuva, yeni yuva başlığı kalıcı olana kadar korunur. `sifreli ac` doğru parolayla `/ev` ve `/ayarlar` bağlarını açar.
- `make -f tests/drivers/Makefile.drivers dalga41-sifreli-kur` iki derleyicide parola tekrarını, QMP kesintisi sonrası koruyucu MBR’nin yayımlanmadığını, yanlış parolanın diski değiştirmediğini ve kurulumun doğru parolayla sürdüğünü ölçtü. Konak Python AEAD uygulaması veri sektörlerini açtı, dosyayı ve FAT32’yi doğruladı. Bir şifreli sektörün baytı değiştirilince konuk açık doğrulama hatası verdi.
- FAT geometrisini bir sektör kısaltan C mutasyonu bağımsız BPB boyutu denetiminde yakalandı. Günlükler `build/dalga41/ek1-kesinti.log` ve `build/dalga41/ek1-mut.log` altında.

## Ek 4 — USB yedekleme ve geri yükleme

- `yedekle` kullanıcı dosyalarını ve ayarları, önceden yazılabilir bağlanmış USB veri bölümüne tek ZIP olarak kaydeder. `geri_yukle` kökleri, üye CRC’lerini ve hedef çakışmalarını ilk yazımdan önce denetler. Daha önce geri yüklenmiş aynı içerik atlanır.
- `make -f tests/drivers/Makefile.drivers dalga41-yedek` iki derleyicide iki ayrı kurulu disk ve tek USB ile geçti. Konak ZIP okuyucusu hem ev dosyasını hem ayar baytlarını ölçtü. Geçersiz köklü arşiv ve farklı hedef dosyası, hedef disk özeti değişmeden reddedildi. Çift geri yükleme ve USB’siz yeniden açılışta dosya ile oturum ayarı doğrulandı. Konak `fsck.fat -n` denetimleri geçti.
- Ayar ağacını dışarıda bırakan C mutasyonu bağımsız ZIP okuyucusunda `ayarlar/sistem.cfg` eksikliğine takıldı. Günlükler `build/dalga41/ek4.log` ve `build/dalga41/ek4-mut.log` altında.

## 17 — Teslim

- [Mutasyon envanteri](codex41_mutasyon.md), 16 ana bölüm ve dört ek için ölçülen hata enjeksiyonlarını toplar. [Bulgular](codex41_bulgular.md) önceki hedef sınırını, aralıklı koşucu hatalarını ve bellek örneklerini içerir.
- Son kod ağacı `9746881b` üzerinde 13 hedefli kapı, `test-drivers` ve `lint` geçti. Sürücü hedefi dört ek QEMU kapısını da çalıştırdı. Altı saatlik kapı tam takımdan ayrı tutuldu.
- İki ardışık `make -k -j10 --output-sync=target test_tumu_hizli` koşumu çıkış 0 verdi.

| Koşum | Kip | Süre | Ölçülen kapı |
| --- | --- | ---: | ---: |
| 1 | bölünmüş | 14 dk 57 sn | 262 |
| 2 | bölünmüş | 14 dk 53 sn | 262 |

Günlükler `build/dalga41/son-hedefli.log`, `build/dalga41/son-test-drivers.log`, `build/dalga41/son-lint.log` ve `build/dalga41/son-takim-{1,2}.log` altında.

Ağ koşucusundaki klavye zaman aşımının ardından `calistir_bm_x86_v1_kesinti` üç yalıtılmış yerel tekrarda geçti. Ayrıntılar C41-008 ve `build/dalga41/son-v1-tekrar-*.log` altında.

Güncel kod ağacındaki hızlandırılmış tekrar da iki derleyicide geçti. Son ayırıcı sınırı C’de 14.756.992 bayt, öz derleyicide 5.040.304 bayttı. Boş fiziksel çerçeve sayıları sırasıyla 41.064 ve 40.870 olarak kaldı. 120 saniyelik son kâhin kontrolü de iki derleyicide geçti. Günlükler `build/dalga41/son-uzun-*.log` ve `build/dalga41/son-bosta-duman-*.log` altında.
