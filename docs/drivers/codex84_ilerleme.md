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

## B · İlk takım deneyi

Teslimdeki dağılım ve B4 hesabı E bölümündedir.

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
  öncesine ayrıldı. Uzun şemsiye teslimde bağımsız takıma taşındı.

## C · Yük altında kararlılık

### Deney

Sekiz kapı için `make -f Makefile -f tests/drivers/Makefile.drivers -o calistir_kem_os_arm <hedef>`
kullandım. A ve B'de hazırlanan ARM çekirdeği, yeniden derleme ve aynı
yola yazma olmadan tüm açılışlarda kullanıldı. `calistir_kem_os_arm_ag`
her turda kendi ikinci çekirdeğini derledi. x86_64 TCG, ARM64 KVM.
Her kapının turları sıralı, farklı kapılar en çok sekiz iş halinde.
`KEMGU_ELF_ONBELLEK=1`, `KEMGU_TAM_TAKIM=1` ve
`KEMGU_YUK_TARAMASI=1`. Son ayar G50 ve G56'daki sessiz tekrar yolunu
kapatıyor. Her turun sonucu ilk çıkış kodu.

- Yüklü seri `tests/drivers/dalga23_yuk.py` içindeki `yuk()` ile
  18 işçi. Her tur başında tüm işçiler sağdı. Bitişlerde bir dakikalık
  konak yükü 22,49 ile 86,32 arasındaydı. Sekiz kapı 10/10 geçti.
- Yüksüz seri yapay işçi olmadan. Paylaşılan konakta diğer işlerin
  durduğunu varsaymadım. GNU time kullanıcı ve sistem sürelerini topladım.
- İlk denemede SMP bellek beklemesi 150 sn'de kesildi. İlerleme kaynağı
  sahiplik izinin atomik kayıt sayısı. Duran iz 35 sn'de kırmızı, üst
  sınır `bekle` içinde 4 × 150 sn. Eksik iz ile yeşil dönüş kaldırıldı.
  Yüklü 10 turdan 7'sinde eski sınır aşıldı, aralık 102,46–327,14 sn.
  Her turda 80.000 kayıt, dört kez 10.000 ver/iade, boş sayfa bit haritası
  ve kilit sayaçları doğrulandı.
- PXE geçişi ve altı uygulama için `KXS_TUS_BEKLIYOR` evresi (7)
  ile QMP ölçümü aynı durakta. İlk hazır görüntüsü hâlâ ilk örnekte
  doğru olmalı. 50 geçişte kullanıcı heap özdeşliği korunuyor.
  10 temel koşumun her birinde boş çerçeve 94.019 → 90.425 → 94.019.
- ARM IR'da yalnız büyüyen seri çıktı ilerleme sayılıyor. Tek vCPU
  zamanı ve 18 sn hareketsizlik bütçesi, ayrıca sabit 72 sn durma
  sınırı var. `panik37-llvm` 7.110 bayt üretti. İlk hata
  tekrarlanmadı. Başka bir ARM koşumunda konuk ve sunucu aynı 49153
  portunu seçti. İki yön birleşince 1.048.576 bayttan sonra hatalı
  656.868.895 ofseti geldi. SYN-ACK'in iki adresi ve portlarıyla
  eşleştirince aynı 2.921 paketlik kayıt geçti.
- G50 ve G56'nın eski sayaç farkı ve ilk tuş kaybı tekrarlanmadı.
  Dalga 74'ten gelen paket kapsamı, tekrar SYN/FIN, QEMU kapanışı,
  HID seçimi, halka ve sonraki tik denetimleri korundu.
  Yük altında G56 bir kez iki kullanıcı ELF'inden sonra çekirdek
  hazırlığında 240 sn'yi doldurdu. 240 sn'lik sınır artık konuk deneyine
  ait. Hazırlık ayrıca kaydediliyor. Tuşun tüketilmesi için 8 sn korundu.
- G76 için 999 ms, `GcIstek::Bekle` isteklerinin toplamı. Depo testinin
  boş yuva sözleşmesi bu değeri tam sınar. Döngü biti iki okumada
  doğrulanıp bir aktarım dışı olay tüketildiğinde sonraki yuvanın
  bekleme bütçesi yenilenir. Bir aktarımda en çok bir halka kadar
  yenileme var. Yeni deney 16 ilerleme ve 17. olayın bütçeyi yeniden
  başlatmadığını sınar. S5'te 250 ms yazılımın hata tanısı için
  seçtiği bekleme. TCG'de PM1 yazımından sonra kesmeleri kapalı vCPU
  HLT ile aygıt iş parçacığına yol veriyor. Beş saniyede gerçek QEMU
  çıkışı, rc 0 ve kapanış satırı zorunlu. Diğer makinelerde mevcut
  tanı ve S3 davranışı korunuyor. İki eski G76 hatası ilk turda oluşmadı.

### Mutasyonlar

Her deneyden sonra kaynak baytlarını geri yükledim. Sekiz make çağrısı
da rc 2 verdi. ARM'da ilk girişim port çakışmasında durduğundan onu
saymadım, düzeltilmiş kapıda yeniden uyguladım.

| Kapı | Geçici kusur ve kırmızı kanıtı |
|---|---|
| SMP bellek | İzde ilk sayfa 0, fiziksel sayfa aralığı reddedildi |
| PXE | 25. masaüstü örneğinde +16 bayt, 1.484.320 ve 1.484.336 farklı |
| Masaüstü temel | Dosyalar başlığında tek bit, hem özet hem bayt karşılaştırması zorunlu |
| ARM ağ | Yeniden kurulan tel verisinin ortasında bir bit, gövde bulunamadı |
| G50 | Pcap sayısından bir eksiltme, konuk 142 ve tel 141 |
| G56 | Sökülen portta tip 3 bırakıldı, donanım raporu reddedildi |
| USB yük | FAT içindeki 64 MiB dosyanın ilk biti, SHA-256 uyuşmadı |
| Çoklu TCP | Kapanışın Enter olayı gönderilmedi, beş saniyede S5 çıkışı yok |

### Seri sonuçları

[104 ölçümün tamamı](codex84_yuk.tsv) ilk denemedeki gerçek çıkış kodu,
duvar süresi, CPU süresi, bitiş yükü ve kapıya özgü gözlemi içeriyor.
Yüklü 80/80, yapay yük olmadan 24/24. Yüksüz bitişlerde bir dakikalık
yük 3,67–18,36. SMP sahiplik izi bu üç turda 1,42, 1,22 ve 1,62 sn
sürdü. Her iki seride de sıfır atlama, sıfır kısmi başarı ve sıfır
gizli tekrar. USB bütçesi için `bash otomasyon/chatgpt/dogrula.sh tests/drivers/usb/depo_yirtik_test.kem`
ve `make calistir_usb_yuk` geçti. Harita ve kayıt denetimleri geçti.

### Seçici doğrulamada bulunan iki ek yük sorunu

- `dalga62-belge` içinde yalnız altı isteği saymak yetmedi. Yerel QEMU
  ağ kaydında DNS ve altı HTTPS bağlantısının ardından yalnız bir yeni
  bağlantı kuruldu. Ekrandaki metin “Sunucuya bağlanılamadı” idi. QMP'de
  etkin TCP yuvası 7 → 8 oldu, ilk yuva ancak 96 ms sonra iade edildi.
  Hiçbir isteği yinelemeden her bağımsız zincirde önce sıralı sunucu
  kayıtlarını, sonra ekranı, sonunda bütün yuvaların iadesini arıyorum.
  Yedi belge kipi geçti. Yönlendirme kipi altı ek QEMU açılışında 6/6.
  `DALGA48_YON_MUTASYON=1` ile fazladan `/dongu/6` görüldü, rc 2.
- `dalga53-acilis-olcum` yoğun evrede beş soğuk çiftin üçünde
  5,639–10,033 ms ek süre gördü. Medyan %2,2375, sınır %1. Kısa
  gruplar bitince aynı beş çiftte 0,439 ms ve %0,2051 ölçüldü.
  25 ms gecikme mutasyonu %12,7402 ile reddedildi. TSC tek başına
  konak kesintisini ayıramadığı için takımda bu ölçüm artık iki
  saatlik dayanım deneyi sonrasına sıralı. Tekil tarif, ters sıralı
  beş çift, boş ESP sınaması ve %1 sınırı aynı. Uzun şemsiyede
  sekiz ad ve altı çalıştırılabilir tarif var. Kayıt denetimi geçti.
- `calistir_altin_sonuc` kırmızı. Yazmasız karşılaştırma 2.558
  satırda sadece kabuk kaynak karmasının değiştiğini gösterdi (C84-003).

`make test_secili TABAN=680e652f` 22.580,38 sn, rc 2. Eşleşmeyen
yolların çağıracağı tam takım teslim öncesine ertelendi. Açık eşlemeler
160 hedef seçti. Yukarıdaki üç hata kayıtta duruyor. İkisi ayrı
kapılarda doğrulandı, C84-003 kaldı. Altı saatlik iki deney, iki
saatlik masaüstü, dört saatlik karma yük (509 örnek) ve uzun aktarım
geçti. Boşta 21.602,688 sn sonunda heap 3.279.888 bayt, 43.185 boş
çerçeve ve sıfır süreç.

## D · Aynı masaüstünde altı uygulama

`calistir_x86_masaustu_temel` zaten kök x86_64 QEMU kapısı. Aynı imaj
ve ekran kâhinini kısa ve uzun oturum için genişlettim. Elle açılış
öncesi otomatik başlatmanın kapalı olduğunu bildiren satır tam bir kez
zorunlu. NVMe yolu olan QEMU imajı H5 seri denetimini de karşılıyor.
İlk denemede NVMe olmayan imajdaki “disk bulunamadı” ve eksik NVMe
satırı yakalandı. Olumlu deneyden hiçbir hata satırı silinmedi.

- İlk uygulamada 22 tur, 60,87 sn. Masaüstü kalıcı bölgesi 381.400 →
  872.872 bayt. Canlı kullanıcı heap 1.933.776 → 2.458.448 bayt.
  Her tuş ve fare olayının ardından yeni blok içeriği okundu. İkinci
  turda Dosyalar çift tıklaması 40, Ayarlar 5.872 + 2 × 6.544,
  Görev Yöneticisi 3.232 + 2 × 464 bayt bıraktı.
- Seçilen dosyanın yolu dizin listesiyle, görev geçmişi pencereyle
  ve hücrelerin etiketleri çizimle yaşıyor. İlk düzeltmede 43 turda
  kalıcı bölge sabit. Yeni ham işaretçi yüzünden güvensiz blok tavanı
  başlangıçta 89 → 90 oldu. Ayarları tipli seçimlik değerle ilettim.
  Son sayım 89 blok, 60 üretilen dosya güncel.
- Son sürümün üç turluk kısa koşumu 59,36 sn (derleme dahil).
  `dalga42-dosyalar dalga43-ayarlar dalga43-gorev dalga43-galeri dalga45-muzik`
  birlikte geçti. Eski masaüstü ELF'i yeni kâhinde 2. turda reddedildi.
  Ayrıca gerçek ölçümden PID, iki kalıcı bölge, iki üst sınır, kullanıcı
  heap, boş çerçeve ve FD sayısı tek tek bir artırılınca sekiz hata
  yakalandı. Seri kaydın kopyasına PANIK, HATA ya da ikinci bir otomatik
  başlatma reddi eklenince üçü de kırmızı.
- `make test_secili TABAN=19f66d14` dokuz hedef, 156,55 sn, rc 0.
- [60 dakikalık eğri](codex84_uzun_oturum.md) son ELF ile 1.309
  tam tur, 3.600,648 sn ve rc 0. Ham adresli önceki deneyin 1.100.
  turundaki Görüntüleyici hatası ayrı kaydedildi.

## E · Teslimdeki takım ayrımı

B bölümündeki sayılar ilk birleşik deneye aittir. Teslimdeki dağılım
aşağıdadır. Etam koşumu durdurulduktan sonra tam takım ve seçici
çalıştırılmadı. `git fetch origin` ve `git merge origin/main` ile #535
(`6c3583d0`) alındı. `make uretilenler_yenile` ile üretilen haritalar
yenilendi. Seçici ve yerel/uzak iş dağıtımı yalnız tam takıma bakar.

| Hedef | Kapı | Dalga adı | Kapsam |
|---|---:|---:|---|
| `test_tumu` | 272 | 0 | Ana dalla aynı küme |
| `test_surucu_genis` | 437 | 280 | Temel, masa, uygulama |
| `test_dayaniklilik` | 9 | 8 | Yalnız uzun şemsiye |
| [Gerekçeli dışarıda](../../test/olcum/kapi_disarida.tsv) | 103 | 11 | 84 eski OS örneği dahil |

Beş ortak önkoşul iki satırda da sayılıyor. Toplam 816 ayrı ad var.
Önceden yalnız `.PHONY` üzerinden taranan kök örnekleri de artık tek tek
kayıtlı. 43 ve 44'ün envanterleri görevin ilk Git nesnesini ve izinli
yollarını, ardından kendi ekran ve mutasyon kayıtlarını denetler.
Bu iki envanter ile 43'ün ortak kapısı geniş takıma girdi.

- `make -k -j10 test_surucu_genis` sonunda `build/surucu_genis.tsv`,
  `make -k -j10 test_dayaniklilik` sonunda `build/dayaniklilik.tsv`
  yazar. İki çağrı da kendi geçici zaman dosyasını kullanır, iş havuzunu
  alt make'lere devreder ve ortak takım kilidi istemez. Saatlik deneyler
  yalnız ikinci çağrıdadır. Bu teslimde iki takım topluca koşulmadı.
- Çok satırlı tarifte ilk hata, ilk başlangıçtan son bitişe süre ve
  paylaşılmış önkoşullardan hesaplanan kapılar raporlanır. Çalışmayan
  kapı rc 2 alır. Hata halinde tablo yine yayımlanır. Küçük yapımda
  gerçek iki kök tarifle `-k -j2` sınandı. Masa rc 7 iken uygulama rc 0,
  genel sonuç rc 2. Dayanıklılık çağrısında yalnız iki ilgili satır, rc 0.
- Geçici sürücü mk'sinde bağımsız `dalga999-kopuk` ve `.PHONY` bildirimi
  olmayan `calistir_kopuk84` birlikte eklendi. `make calistir_kapi_kayit`
  ikisini adıyla reddetti (rc 2). Dosya kaldırılınca rc 0.
- `calistir_kapi_butcesi` rc 0, 58 koşucu testinde bir koşullu atlama.
  Yerel ve bölünmüş takım kapsamlarının eşitliği ve şemsiye yasağı sınandı.

### B4 · Eklenen işlemci süresi

Bu dalda uygulanan **kesin tavan 88,12 CPU sn**. [Dalga 83 kaydında](codex83_sure.md)
tekleme öncesi toplam CPU ölçümü yok. 9.914,42 sn sonraki takımın
maliyetidir. Tarihsel toplam kazancın yarısı bu veriden çıkarılamaz.
Bu nedenle kaldırılan tek bir PXE turundan ihtiyatlı bir bütçe belirledim.

- `98b05fb7` sürümünde `dalga76.py` aynı girdiyi iki derleyiciyle
  çalıştırıyordu. Aynı özetli ikililerle kaldırılan `kos("kemgu")`
  turunu ayrıca ölçtüm. USB ve seri karşılaştırmaları geçti.
  GNU time 190,49 kullanıcı + 8,97 sistem = 199,46 CPU sn, yarısı 99,73.
  Aynı işi yapan [üç yüksüz tur](codex84_yuk.tsv) 176,24, 181,06 ve
  188,56 CPU sn tuttu. En düşük değerin yarısını kullandım.
- `origin/main` ve bu dalın Makefile ile sürücü mk dosyalarını ayrı make
  veritabanlarında karşılaştırdım. 224 doğrudan önkoşul, 263 sınıflı
  kapı ve alt make çağrılarıyla erişilen 272 kapı birebir aynı.
  **Yeni kapı toplamı 0,00 CPU sn**. 11.256,04 CPU sn tutan ilk kısa
  koşum ve bütün uzun deneyler bu toplamın dışındadır.
- Mevcut kapılarda ek iş de var. İki yeni rapor testi 0,14 + 0,09 =
  0,23 CPU sn, H6'nın tüm kısa kapısı derleme dahil 26,00 + 1,96 =
  27,96 CPU sn (46,92 sn duvar). Bunlar yeni birer kök kapı değildir.
- Daha katı bir kontrol için değişen kâhinlerin tamamını da bütçeye
  yazdım. H6 27,96, ARM zaman kapısı 34,24 (ortak çekirdekler hazır,
  `make -o calistir_kem_os_arm -o build/kernel.elf calistir_arm_zaman_orani`),
  koşucu bütçesi 4,25 (rapor testleri dahil), kayıt 0,23 ve üretilenler
  5,06 CPU sn. Toplam **71,74 < 88,12 CPU sn**. Bu, bu beş kapının
  maliyeti. İki tam takım arasındaki süre farkı ölçülmedi. Köprüde
  ana daldaki aynı 319 test var.

## Son tam takım

`build/d84/Etam.log` kaydındaki son tam takımı Claude durdurdu.
Yedi farklı hata var. İç hedeflerin ve şemsiyelerin üst make hatalarını
ikinci kez saymadım. `Terminated` satırları yarıda kesilen deneylere ait.
Bu devamda tam takım ve `test_secili` çağrılmadı. Entegrasyon Claude'da.

### Tekil doğrulama ve kök nedenler

ARM64 konakta her kapıyı tek hedefli make ile çalıştırdım. Makinede
başka işler vardı. Süreler önkoşullar dahil duvar saniyesi.

- **`calistir_altin_sonuc`** 113,74 sn, rc 2. Bayat tablo, C84-003.
  #535 sonrası 2.709 satırın yalnız 2671. satırındaki kabuk kaynak
  karması farklı. Çıkış kodu ve kip aynı. `test/altin` değiştirilmedi.
- **`dalga65-seri`** 52,87 sn, rc 0. Etam'da CRLF dönüşümü sonrası
  65.537 bayt yerine 65.458 geldi. Eski seri günlükte 29.576 konumundan
  itibaren 79 bayt eksik, öncesi ve sonrası aynı. QEMU'nun Unix soketini
  okumak için konak işi sıra beklerken seri akış kayıplı olabiliyordu.
  UART girişi borudan, çıkışı artık doğrudan dosyaya. Aynı 65.536 bayt
  girdi, CRLF, denetim tuşları ve FAT eşitliği korundu.
- **`dalga43-gop`** önce 80,19 sn, sonra 60,77 sn, rc 0. Etam'da
  duvar saati 19 saniyeye geldiğinde ekran hâlâ 1920×1080 idi.
  Geri dönüş 1.500 konuk tikine bağlı. Önizlemede sürekli 6 MiB
  kopyalamak yerine 80 ms aralıklarla çözünürlük ve konuk tiki birlikte
  okunuyor. İlk dönüş 1.530 tik. Erken veya geç dönüşü yakalayan
  1.490–1.700 tik aralığı değişmedi. İki yük işçisiyle aynı çekirdekte
  19,067 sn ve 1.519 tikte hâlâ 1920×1080 gözlendi. 19,490 sn ve
  1.551 tikte 1280×800 geri geldi. Beş kip ve kalıcılık geçti.
- **`calistir_arm_zaman_orani`** önce 80,54 sn, KVM 99,52 Hz. Etam'da
  50 kesme 1,33979 sn (37,32 Hz). KVM'de vCPU sıra beklerken CNTVCT
  ilerliyor, TVAL ise ancak kesme işlendiğinde yeniden kuruluyor.
  Konuktaki uzun yoklama aralığının vade aşımını Linux schedstat
  kuyruk süresiyle sınırladım. TCG'de düzeltme yok. Son koşum 144,64 sn,
  rc 0. KVM 98,55 → 99,97 Hz, TCG 99,87 ve 99,88 Hz. Aynı çekirdekte
  iki ve beş yük işçisiyle 10/10 ve 10/10. Ham 63,47 Hz örneği 100 Hz.
  Tek kanıtlı iki 50 Hz mutasyonu reddedildi. 75–125 Hz ve bağımsız
  50 QMP kesmesi denetimleri duruyor.
- **`dalga56-oz`** Etam'da ikinci kaynakta 157,5 vCPU sn boyunca seri
  çıktı yoktu. İlk tekil deney 670,56 sn, rc 2. Konuk heap'i 5.163.520
  baytta durduğu halde hesap sürüyordu. Bu yüzden heap izlemeyi
  kaldırdım. İlk gerçek kaynak 32,71 yerine 60,41 vCPU sn sürdü.
  Son koşumda 1,847 hız katsayısıyla ikinci kaynak 208,91 → 113,12
  vCPU sn. Aynı 1,5 sn/KiB ve sabit duvar tavanı, tahsis reddi, küçük
  işlevin 42 dönüşü, 64 KiB ve 131.073 bayt denetimleriyle 353,31 sn,
  rc 0. Girdiler tekrarlanmadı.
- **`dalga39-psk-qemu`** önce 94,10 sn, sonra 157,60 sn, rc 0.
  ARM KVM'de TLS öncesinde TX tamamlanması gecikiyordu. Tanı imajı,
  paket izi ve 30 + 30 açılış [C84-004 bulgusunda](codex84_bulgular.md).
  KVM PSK deneyinde ağ ve vCPU iş parçacıkları aynı konak çekirdeğini
  paylaşır. Bilet kaydını kaldıran `--psk-sabotaj` deneyi beklenen
  `[False, True]` yerine `[False, False]` ile reddedildi.
- **`dalga41-uzun`** 2.489,56 sn, rc 0. Etam yalnız 1.927. komutta
  beklenen yankının eksik olduğunu kaydetti. Yanıt saklanmadığı için
  bu tek olayın nedeni kesinleştirilemedi. 65 ile aynı Unix soketi
  yolunu kaldırdım. Yeni kâhin bir istemden sonraki baytları saklıyor
  ve yanlış yanıtta son 500 baytı bildiriyor. Tek açılışta 10.000
  yankı, 200 SSH oturumu, 500 HTTPS isteği ve 16 × 64 MiB NVMe okuması
  tamamlandı. Bütün örneklerde 40.888 boş çerçeve ve sıfır süreç var.
  `kem_bump` farkı başta 2.033.696 bayt, 500–10.000. komut arasında
  2.558.368, SSH sonunda 2.623.952, HTTPS sonunda 2.755.120, okuma
  sonunda 3.476.544 bayt. Bu sayaç canlı tahsis sayısını ölçmez.

### Teslim denetimi

`make -f Makefile -f tests/drivers/Makefile.drivers -k -j4 --output-sync=target calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint`
rc 0. Kayıt 816 farklı kapı, 60 üretilen dosya güncel, köprü 319/319,
envanter 125 kapsam yolu. Birleşim sonrası sınanan sürücü kaynaklarında
yeni T014 veya T048 hatası çıkmadı. `git diff --check origin/main`
temiz. Etam'daki yedi tekil kapının altısı geçti. Açık kalan C84-003
için yetkili bakımcının donuk kaynak özetini gözden geçirmesi gerekiyor.
