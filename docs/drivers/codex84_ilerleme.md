# Dalga 84 ilerleme kaydı

## A · Takım dışı ölçümler

Başlangıç `36287d06`, Dalga 83 sonu `33abe9de`. ARM64 konakta kök ve
sürücü make veritabanlarını ayrı okudum. Kökten erişilmeyen, yalnız
sürücü dosyalarında tarifli 132 `calistir_*` ve ayrıca kaydın bakmadığı
299 `dalgaNN-*` adı çıktı. Her adı ayrı make sürecinde, aynı makinede
eşzamanlı işlerle ölçtüm. GNU time kullanıcı ve sistem sürelerini topladım.
Süreler tek işin süreç ağacına ait, makine yalıtılmış değil.

### Kopyalama ve silme sırasında kabuk belleği

İlk QMP ölçümünde pencere turunda 0, kopyala ve sil adımında +13.152 bayt
gördüm. Bölge dökümündeki yinelenen GUID metinlerini kaldırınca artış 5.184
bayta indi. Sistem ölçümünün FAT FSInfo okumalarını geçici bölgede tutunca
artış 0 oldu. Kullanıcıya yalnız tampon içeriği kopyalanıyor.

- `bash otomasyon/chatgpt/dogrula.sh tests/drivers/disk/kemgu_kimlik_test.kem`
  geçti. Boy, on altı ayrı bayt ve doğru kimlik sınandı. Yalıtılmış kopyada
  son dört baytın karşılaştırması çıkarılınca test 10 ile durdu.
- `make -f Makefile -f tests/drivers/Makefile.drivers dalga47-dayanik-kisa`
  ve `dalga48-dayanik-kisa` geçti. Dört turda kabuk 81.168 ve 81.152 bayt,
  iki blok, 41.292 boş çerçeve. Önceki çekirdekli uzun denemeyi 16. turda
  296.392 baytta sonlandırdım. Düzeltilmiş çekirdekle ayrı ölçüm başlattım.

### İç disk izni ve ext2

Korumalı SATA bölümünde `bagla ext2-rw` başarı dönüyordu. Sembolik bağ
oluşturma ve geri alma aynı LBA'da reddediliyor, yazı almamış bölüm
kesik sayılıyor, S5 kapanamıyordu. x86 bağlama işlemi şimdi alt katmanın
izin verdiği aralığı bölümün tamamı için denetliyor. Fiziksel yazı
sırasındaki denetimler aynen kaldı.

- `calistir_dalga28_ext2`, `calistir_dalga28_ext2_dizin` ve
  `calistir_dalga35_bag` SATA ret satırını ve disk özetini doğruladı.
  Aynı ext2 içeriği ikinci QEMU USB imajında oluşturma, taşıma, sembolik
  bağ ve e2fsprogs denetimlerini geçti.
- `calistir_dalga28_ext2_dolu` ile blok ve inode tükenmesi geçti.
  `calistir_dalga31_x86 DALGA31_X86=bicimle` NVMe retlerini, imaj
  eşitliğini ve USB'de FAT32 ve ext2 sınırlarını doğruladı.
- Kılavuz kâhini 200 örneği, 520 satırı ve 161 kâhini doğruladı.
  Kılavuzdaki iç disk örnekleri artık ret durumunu gösteriyor. Metnin
  olumlu anlatımı için üretilen `boot/kilavuz.dat` kapsam dışında.

### Masaüstü kalıcı bölgesi

QMP ile her eylemden önce bölge bloklarını okuyarak tur başına 576 bayt
artışı ayırdım. Birim doluluğu karşılaştırması için yol kurmak 480 bayt,
WAV parçasının yolunu yeniden kurmak 64 bayt, boş liste 32 bayt tutuyordu.
İlk iki düzeltmeden sonra 363.600 → 363.632 → 363.664 ölçtüm. Listeyi de
pencerenin kendi bölgesine alınca 28,3, 59,6 ve 89,9 saniyedeki ölçümlerin
üçü de 363.568 bayt oldu. Boş çerçeve 41.292, kabuk belleği 81.200 bayt.
Önceki sürümün uzun koşusunu 32. dakikada kestim. İki ve altı saatlik
ölçümleri düzeltilmiş sürümle baştan başlattım.

- `dalga45-muzik` 26,89 sn, `dalga47-dayanik-kisa` 119,42 sn ve
  `dalga48-dayanik-kisa` 118,40 sn geçti. İki ısınma turundan sonra
  kalıcı bölge farkı sıfır olmak zorunda. Önceki 32 baytlık artış da
  bu denetimden geçemiyor.

### İç disk korumasıyla uyumlu imajlar

- `dalga41-guc-kes` 100 tohumla 571,92 sn geçti. Önceki 90 IOPS
  düzeninde 410611 numaralı denemede hedef 80 iken 87. yazıya
  yetişilmişti. Son yazıları yavaşlatıp daha sık örnekledim.
- `dalga41-kanal`, `dalga41-guncelle`, `dalga41-ab` ve
  `dalga42-guncel-bildirim` sırasıyla 20,27, 62,54, 73,35 ve 79,29 sn
  geçti. QEMU USB imajının dört bölümü çevrimdışı hazırlandı. Bağımsız
  GPT okuyucusu, B içeriği, A bütünlüğü, deneme sayacı (2, 1, 0),
  geri dönüş ve sağlıklı açılış denetimleri çalıştı.
- `dalga47-nvme`, `dalga46-panik`, `dalga46-m900-kurulu` geçti.
  İç ESP baytları sabit kaldı. M900'de iki çözünürlükte SATA ve USB
  ile ses, indirme, FAT, USB'de ayrıca günlük ve donanım raporu sınandı.
- `dalga44-usb`, `dalga44-uyku`, `dalga44-yeniden` geçti. İlk açılış
  sihirbazı uyanışta da kapatılıyor. RESET sonrası doğrulama QMP olayına
  ve ikinci kabuğa dayanıyor. `dalga53-ilk-acilis` ve `dalga53-m900`
  iç diskte iptali, USB'de kalıcı ayar ile yeniden girişi doğruladı.
- `calistir_tcp_sack` yerel UDP uçlarıyla tek kasıtlı kayıpta 65 yeniden
  iletim gördü. Aynı 64 MiB örüntü ve aynı pcap kâhiniyle yerel Unix
  soketinde SACK kapalı 1 × 1.448, açık 1 × 300 bayt ölçüldü. 63,75 sn.

### Ekran ve konuk denetimleri

- ARM kapıları ortak `build/kem_os_comb.kem` ürününü ürettiği için
  tek tek tekrarlandı. `calistir_dalga31_arm`, `calistir_dalga36_arm`,
  `calistir_dalga27_arm_fat32`, `calistir_dalga37_p256`,
  `calistir_dalga37_sftp_olcum` ve `calistir_dalga28_arm_acilis` geçti.
- `dalga39-https-olcum` x86_64 ve ARM64 yerel uçlarda 117,29 sn
  geçti. İndir programı sertifika hatası için ikinci bir TLS tanımı
  getiriyordu. Ölçümdeki iki içe aktarma da aynı modüle yönlendirildi.
  Her kipte 8 MiB gövde ve FAT çıktısının SHA-256 özeti doğrulandı.
- `dalga51-cubuk` 35,47 sn geçti. QMP ekran kopyaları arasında konuk
  tikini izledim. On bir sütunun her pikseli ile yükün soldan sağa
  değişimi hâlâ zorunlu. `dalga43-kilavuz` iki koşuda 521,46 ve
  504,25 sn geçti.
- `dalga41-uzun` 2.914,19 sn geçti. 10.000 kabuk komutu, 200 yerel
  SSH oturumu, 500 yerel HTTPS isteği ve 1.073.741.824 bayt okuma.
- Konukta iki büyük LLVM girdisi için çıktı üretmeden geçen 32,71 ve
  100,06 vCPU sn gözlendi. Ölçülen kaynak boyları 58.471 ve 106.624
  bayt. Yalnız bu iki komutta bütçe 1,5 vCPU sn/KiB. Bekleme sırasında
  ilerleme seri çıktı büyümesinden okunuyor. Konuk kapısı 227,37 sn geçti.
- `dalga45-arm` Türkçe Q/F, AltGr, gri ve normal glifler, FAT kaydı
  ve yeniden başlatmayı 45,69 sn'de geçti. Önceki koşuda RAMFB'de
  eksik glif vardı. Artık her tuştan sonra beklenen ön ek çizilmeden
  sonraki tuşa geçilmiyor.

### Geçmiş satırında çift tıklama

`dalga42-saglamlik` ilk 1.800 saniyede 305.208 → 305.848 bayt ölçtü.
Artışlar 160 baytlık dört basamaktı. Dökümde 32 karakterli satırın
kopyası vardı. Sözcük sınırlarını hücrelerden doğrudan okudum. Altı
sabit tıklama eski sürümde 305.208 → 305.528 ile kırmızı verdi.
Yeni sürümde `dalga45-secim` 30,12 sn geçti. `dalga42-saglamlik`
6.232 rastgele girişle 1.800,2 sn geçti. Başta ve sonda kalıcı bölge
305.208 bayt, çekirdek heap 3.148.720 bayt, boş çerçeve 43.680.

### A sonucu

- 431 ayrı adın son bağımsız sonuçları `codex84_disarida.tsv` içinde.
  132/132 `calistir_*` ve 285/299 `dalgaNN-*` yeşil. 13 kırmızı,
  bir tarihsel kapı ölçülemedi. Yeşil ölçümlerin CPU toplamı 23.841,94 sn.
  Bu toplam aynı alt kapıları tekrar çağıran şemsiyeleri de içeriyor.
- `dalga41-bosta` 21.662,99 sn, `dalga48-dayanik` 84 tur ve
  `dalga47-dayanik` 247 tur geçti. Altı saatlik etkin koşuda masaüstü
  ve kabuk eğimi 0. Çekirdek canlı belleği 113 ve 185. turlarda yükselip
  bir sonraki turda 2.510.544 bayta döndü. Eğim 75,4 bayt/saat.
- `dalga43-yuk`, `dalga45-bellek` ve `dalga46-kabuk-dort-saat`
  bellek düzeltmesinden önce başlatılmıştı. Üçüncü kâhin 75.932,2
  bayt/saatle 50.000 sınırını yakaladı. Düzeltilmiş çekirdekle aynı
  dört saat, 507 örnek, 76 kopyalama, 77 SSH ve 76 indirme sonrasında
  çekirdek canlı belleği ve masaüstü kalıcı bölge eğimi 0.
- `make test_secili TABAN=36287d06` rc 0, 538,13 sn. Seçici eşleşmeyen
  yollar için tam takım istedi. Tek koşu kuralı nedeniyle alt make
  çağrısında yalnız açık eşlemelerin birleşimi olan 28 hedef koştu.
  Tam takım teslim öncesine ertelendi. Bölümün bağımsız kapıları ayrıca
  çalıştırıldı. Son uzun tekrarın bitişine kadar kod değişmedi.
