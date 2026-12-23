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
