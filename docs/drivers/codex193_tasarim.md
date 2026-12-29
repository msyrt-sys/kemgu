# Dosya önbelleği

ARM64 dosya hizmetinde önbelleğe yalnız normal FAT32 bağları girer. ext,
RAM, ISO ve özel akışların izin ve yazma yolları korunur. İki mimari için
ortak çekirdek, kendisine verilen hizalı alanı kullanır. x86_64 dosya
vekilinin kaynakları bu çalışmanın kapsamı dışındaki test/ornekler içindedir.

* Ad anahtarı bağ indeksi ve çözülmüş yolun tüm baytlarıdır. Karmanın
  çakışması isabet sayılmaz. 255 baytı aşan yollar eski yoldan gider.
  64 ad yuvasında boy, tür, kesin bulunamama veya dizin bilgisi tutulur.
  Her yeni kayda ayrı kimlik verilir. Sayfa etiketi bu kimlik ile 4 KiB
  sayfa numarasıdır. Her iki tabloda da çakışma doğrudan yer değiştirir.
* Açılışta tek tahsis yapılır. 64 MiB için 32, 128 MiB ve üstü için
  320 veri sayfası ayrılır. Baskıda ya da kapalı kipte eski yol kullanılır.
  Bölge, kullanıcı ve DMA adresleri saklanmaz. İsabet tüm aralık için
  doğrulanınca kullanıcıya tek kopya gider. Ardışık kısa okumada sayfa
  sınırına kadar önden okuma denenir. Fazladan okuma hatası talebi bozmaz.
* Dosya hizmetini BSP sıralar. AP istekleri de bu vekilden geçer.
  Tek sahip varken kesme içinde ikinci kilit ya da I/O bekleyen bir
  döngü kilidi gerekmez. İsim ve sayfa aynı işlemde yayımlanır.
* Yazıcı ve flush sırası değişmez. Sonraki bakışta bağ/içerik nesli,
  VirtIO yazım/kurulum sayacı, aygıt yapılandırması ve kullanıcı bağlamı
  uyuşmalıdır. Farkta adlar birlikte düşer. Böylece takma ad, taşınmış
  dizin altı ve yeniden kullanılan kümeler de yenilenir. Hatalı yazıdan
  veri yayımlanmaz. Kesik bağda ve kilitli aygıtta isabet yasaktır.

## Yerleşim ve çağrı sınırı

ARM64 sistem imajında linker/bare-metal-aarch64.ld, 16 MiB çekirdek
öbeğinden sonra 0x42000000 adresinde kullanıcı alanına geçer. Aradaki
boşluğun son 2 MiB'ını EL1 kullanır. Açılışta 0x41e00000 ile kullanıcı
sınırı ve öbek sonu karşılaştırılır. Çakışma varsa havuz kurulmaz.
Boy hesabı 128 + 64 × 320 + N × 4112 + 4096 + 288 bayttır. Dizin
geçicisi ile son mutlak yol dahildir. 32 sayfada 156 576 bayt, 320
sayfada 1 340 832 bayt. Bağlayıcıda bu aralığa yeni bölüm konursa
bu rezervasyon da gözden geçirilmelidir.

Tek işlemcide, kök kullanıcının daha önce eşlenmiş tamponunda, izinler ve
geçerli dosya tanıtıcısı tekrar doğrulanır. Son mutlak açma için kök, ev,
ayarlar ve ad kimliği eşleşmelidir. Bu yolun MMIO yapılandırma okuması
açma sırasında yapılır. Açık tanıtıcıda her isabette bağ, yazım, kuyruk,
kullanıcı ve kesik bağ denetlenir. Yalnız aygıt yapılandırmasını dışarıdan
değiştirmek açık tanıtıcıya bir sonraki olağan erişim veya açmada yansır.

Büyük FAT32 ELF yüklemesinde aynı imleç 64 KiB dilimler boyunca ilerler.
Sığan dosyalar aynı sayfa havuzunu kullanır. Havuzdan büyük ELF'nin
parçaları sonuç dizisine alınır, havuzdaki dosyalar topluca atılmaz.
64 KiB ve altındaki ELF yükleme, diğer dosya sistemleri ve kapalı kip
mevcut izin maskeli okuyucudan geçer.
