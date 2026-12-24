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

## B · Takıma alma

- 417 yeşil addan 22'si köprüyle aynı 48 dosyayı aynı betikle çalıştırıyor.
  Köprü bu hedeflerin sonucunu kullanıyor. Tekil hedeflerde ve köprüde
  girdilerin birleşimi 319 dosya. 49 karma tarifteki 84 dosya başvurusu
  da köprü bittiğinde paylaşılıyor. Tekil çağrıda 84 girdi korunuyor.
  Eşleşmeyen deneme jokeri her iki durumda da doğrulayıcıya gitti.
- Diğer 395 ad temel, masaüstü, uygulama ve uzun şemsiyelerine dağıtıldı.
  Tek yapımda 43 ve 45'in dört saatlik yükü 46'nın daha sıkı sınırlarıyla
  çalışıyor. 47 ve 48'in kısa yükü, 42 ve 43'ün alt kapıları, 28, 29
  ve 44'ün kılavuzu, 62'nin 17 kipi ve ARM ürünü paylaşılıyor.
  Bağımlılık taramasında yedi uzun adın beş çalıştırılabilir tarifi var.
- Kök denetiminde önceden ayrı tutulan UART örneği, dört çapraz derleme,
  iki ARM kapısı ve on RTC açılışı da bağlı. Kuyruk TCG ile 100/100
  geçti, en az iş sayıları 3 ve 1. Kök sınıfları, bellek tablosu,
  üretilen 60 dosya ve seçici örnekleri geçti. Koşucu birim takımı
  55 test içinde bir koşullu atlama bildirdi.
- Geçici bağımsız `dalga999-kopuk` eklenince `make calistir_kapi_kayit`
  rc 2 ile adı bildirdi. Çıkarılınca 282 kök, 285/299 bağlı dalga
  hedefi ve 8 kök + 14 sürücü istisnası görüldü.
- İlk birleşik koşuda alt make ayarları bağımsız harita okumasına
  sızdı. Değişkenlerin aktarımını alt make komut satırıyla sınırladım.
  Aynı koşullarda `calistir_uretilenler dalga58-yuzey` rc 0.
- İlk seçici doğrulama `make test_secili TABAN=3061f477`, 8 açık hedef,
  201,16 sn ve rc 0. Sonraki birlikte çalıştırma kusurlarını da sınadım.
  Önbellekten gelen ELF'in ext3 izin bitini imajda belirledim. Tam
  ekran kopyasını görev çubuğunda yeni saniye çizildiğinde alıyorum.
  Önceki komutun istemi bitmeden yerel oturumun başlangıç konumunu
  kaydetmiyorum. Üç kapı da geçti.
- TCG ses ölçümünde sanal saat emüle edilen komutlarla ilerliyor.
  44.100 Hz, 48.000 Hz ve 48.000 Hz yoklama kiplerinde 24.001 stereo
  çerçevenin tamamı iki koşuda da test girdisiyle eşleşti.
- `dalga51-tik` aynı 15 saniyede 14 örnek yerine 110 örnek aldı.
  BSP'de 107/110, üç AP'de 110/110 HLT. %90 sınırı korunuyor.
  `dalga51-cubuk` en sağdaki uyumsuz sütun grafikten çıkar çıkmaz
  yeniden karşılaştırarak 38,72 sn'de geçti.
- Üç kısa şemsiye ve köprünün birlikte ilk çalıştırması 2.682,68 sn,
  rc 2, 9.926,95 kullanıcı + 1.329,09 sistem = 11.256,04 CPU sn.
  Dokuz kırmızı hedefin her biri yukarıdaki düzeltmeler veya bulgularda
  belirtilen tekrarlarla ayrı ayrı geçti. Şemsiye toplamı ilk sürüme
  ait, son sürümdeki artımlı CPU maliyetini göstermiyor. Uzun
  şemsiyedeki beş çalıştırmanın A kayıtları toplamı 6.564,26 CPU sn.
  Dalga 83 kazancının yarısı ölçülemedi.
- 30 dakikalık sağlamlıkta 6.188 giriş boyunca iki uçtaki bellek
  kayıtları aynı. Son değişikliklerden sonra `make test_secili TABAN=3061f477`,
  10 açık hedef, 157,96 sn, rc 0. A'daki gibi tam takım isteği teslim
  öncesine ayrıldı. Uzun şemsiyenin toplu sonucu da bu takıma ait olacak.
