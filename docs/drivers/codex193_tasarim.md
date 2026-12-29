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
