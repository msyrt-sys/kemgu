# G6 cAVS ve klasik Intel HDA

8086:06c8 sınıf 040300 için BAR0 kullanılır. BAR4 DSP penceresidir.
040100 ve 040380 için önceki DSP atlama kuralı korunur. Fiziksel G6
üzerinde sınıfı ve BAR0 değerini rapordan doğrulayın. 0x4000100000
örneği bir adres sabiti olarak sürücüye girmez.

## Linux davranışıyla karşılaştırma

Başvuru Linux 6.17 kaynak ağacıdır. Yerel başlıklar
`include/sound/hdaudio.h` ve `include/sound/hda_register.h` ile
işlevler ve yazmaçlar kontrol edildi. Bu koşucuda tam Linux kaynak
ağacı yok. Aşağıdaki süreler KEMGU'nun kendi sınırlarıdır.

| Linux kaynağı ve giriş noktası | KEMGU davranışı |
|---|---|
| `sound/pci/hda/hda_intel.c`, `AZX_DCAPS_INTEL_SKYLAKE`, `azx_init_pci` | HDA uyumlu işlevde PCI TCSEL 0x44 alt üç bitini temizle. Üst bitleri koru. Intel'in tutarlı DMA yolunu kullan. Başka yongalara ait snoop bitlerini ve DSP kayıtlarını değiştirme. |
| `sound/hda/hdac_controller.c`, `snd_hdac_bus_reset_link`, `snd_hdac_bus_enter_link_reset`, `snd_hdac_bus_exit_link_reset` | Kesme ve komut DMA'sını durdur. GCTL.CRST bitini temizle, okuma onayını bekle, sonra kur ve tekrar oku. Sıfırda en az 100 µs, çıkıştan sonra en az 1 ms bırak. İki geçişin her biri en çok 10 tik bekler. |
| Aynı dosya, `snd_hdac_bus_init_chip` | STATESTS 0x0e alt 15 bitindeki adayları ayrı ayrı sorgula. Bir bit yalnız bağlantı bildirimidir. Satıcı kimliği ve analog yol için geçerli yanıt gerekir. |
| Aynı dosya, `snd_hdac_bus_init_cmd_io` ve `snd_hdac_bus_stop_cmd_io` | 256 giriş desteğini denetle. CORB ve RIRB adreslerini iki sözcük olarak yaz. İşaretçileri sıfırla. Önce yanıt DMA'sını aç. Durdurmada iki kontrolün bit 1 onayını sınırlı bekle. DMA açıkken sayfa iade edilmez. |
| `sound/hda/hdac_stream.c`, `snd_hdac_stream_stop`, `snd_hdac_stream_reset` | SDnCTL.RUN temizlenir ve okunur. SRST giriş ve çıkışı ayrı ayrı onaylanır. Komut halkası ile PCM akışı farklı DMA motorlarıdır. |

QEMU intel-hda klasik yazmaçları sınar. cAVS DSP, HDMI güç kuyusu,
ALC897 jak algısı ve fiziksel hoparlör için ayrıca G6 ölçümü gerekir.

## Analog kodek yolu ve çıkış akışı

`ses rapor` içinde HDA_ADRES satırları yanıt veren kodekleri gösterir.
G6 için daha önce raporlanan 20 → 12 → 2 sırası pin, karıştırıcı ve DAC
düğüm numaralarıdır. Keşif her açılışta bağlantı listelerini izler.
Config Default ve varsa Pin Sense ile önce takılı kulaklık, sonra
hoparlör, sonra hat çıkışı veya kulaklık denenir. Bağlantısız ve sayısal
pinler analog seçimden çıkarılır.

Çalmada AFG ve güç denetimli yol düğümleri D0'a geçer. Seçiciye bağlantı
indisi yazılır. Karıştırıcıda ilgili giriş amfisi açılır. İki kanalın
kazancı amfinin sıfır dB ofsetine, en çok bildirilen son basamağa
ayarlanır. Pin çıkış biti ve destekleyen kulaklıkta sürücü biti açılır.
EAPD destekleniyorsa mevcut BTL ve kanal takası korunarak bit 1 kurulur.
HDA_PIN desteği bildirir. Realtek'e özgü katsayı yazılmaz. Başlangıç
düzeyi %60 olup `ses seviye 0` ile PCM örnekleri sıfırlanır.

| Yazmaç veya alan | Değer ve birim |
|---|---|
| SDn | Giriş akışlarının hemen ardındaki ilk çıkış |
| BDL | DMA başlangıcı + 3072 bayt, her biri 16 bayt olan dört tanımlayıcı |
| PCM | DMA başlangıcı + 4096 bayt, dönem başına 8192 bayt ve bir IOC |
| LVI ve CBL | 3 ve 32768 bayt |
| SDnFMT ve DAC | 48 kHz için 0x0011, 44,1 kHz için 0x4011 |
| SDnCTL | Akış etiketi 1, kanal 0, IOCE ve RUN |
| LPIB | Halka içindeki bayt konumu |

GCAP.64OK kapalıyken dokuz sayfanın tamamı 4 GiB sınırının altında
kalmalıdır. Kurulum önce RUN'ın temizlendiğini ve SRST'nin iki geçişini
doğrular. Dört dönem doldurulup DMA bariyerinden sonra akış başlar.
MSI kesmesi BCIS'i temizler ve sayacı artırır. MSI ayrılamazsa aynı işi
yoklama yapar. Her olayda LPIB tekrar okunur. Yalnız boşalan yuvaya
yazılır. FIFO hatası, birden fazla dönem kaybı veya etkin yuvaya dönüş
`HDA_AKIS underrun` ile durdurur. 25 tik ilerlemeyen LPIB ve toplam IOC
süre sınırı ayrı tanılardır. Son kısmi dönem sıfırla tamamlanır ve iki
sessiz dönem beklenir. RUN durdurulup kesme ve halka DMA'sı kapatılır.

`ses cal` en çok 2 MiB RIFF/WAVE okur. Sınır 524288 çerçevedir.
16 bit PCM tek kanal iki kanala kopyalanır. İki kanal sırası korunur.
`ses ton 1000 500` için 24000 stereo çerçeve ve 14 IOC beklenir.
`ses dur` veya Ctrl+C seri hattan eşzamanlı çalmayı keser. Kalan
seri komutları göndermeden önce istemi bekleyin. Rapordaki LPIB ve IOC
son çalmadan saklanır. Akustik doğrulama için
[G6 SOL adımlarını](../docs/drivers/g6_dalga65_sinama.md) izleyin.

`make -f tests/drivers/Makefile.drivers dalga65-ses` iki derleyicide
QEMU WAV kaydının başındaki sessizliği ayırır, 24001 çerçevenin her
baytını ve sondaki sessizliği denetler. Kodek fiilleri ve akış
yazmaçları ayrıca okunur. Geçici çekirdekte yanıt gelmemesi, yüksek DMA
adresi ve hareketsiz akış sınanır.

## Intel HDMI ve ELD

`ses rapor` ve donanım raporu, adres 2'de Intel kodeği varsa sayısal
HDMI veya DP pinlerini tarar. Pin Sense hem bağlantı hem geçerli ELD
bildirmelidir. GET_HDMI_DIP_SIZE ile tampon boyutu, GET_HDMI_ELDD ile
her baytın geçerlilik biti kontrol edilir. Sürüm 2 temel blokta 20.
bayttan başlayan 1–16 yazdırılabilir ASCII karakter varsa
`HDA_ELD 2 pin 6 KEMGU G6` biçiminde bir satır eklenir. Eksik veya
geçersiz ad gösterilmez. Alanların kaynağı yerel Linux başlıkları
`include/sound/hda_verbs.h` ve `include/drm/drm_eld.h` dosyalarıdır.

Akış yönlendirme tasarım aşamasındadır. Önce ekran güç alanı ile jak
değişimleri izlenmeli, ELD ses tanımlayıcılarının izin verdiği bir PCM
biçimi ve erişilebilir sayısal dönüştürücü seçilmelidir. Kanal haritası
ve Audio InfoFrame ayarlandıktan sonra ayrı akış açılabilir. Geçerli
ELD kaybolduğunda akış durdurulmalıdır. Rapor bu ayarları değiştirmez.

## Giriş ve kayıt

`ses kaydet /diskler/usb0p2/kayit.wav 200` 48 kHz, iki kanal ve
16 bit PCM ile 9600 çerçeve kaydeder. Süre 100–2000 ms arasındadır.
Sürücü stereo ADC'den analog girişlere ulaşan yolları tarar. Önce
Config Default aygıt türü 10 olan mikrofonları arar. Ulaşılabilen
mikrofon yoksa diğer bağlı analog girişleri dener. Mikrofon destekliyorsa
%80, ikinci tercih olarak %50 VREF kullanılır. Hat girişine besleme
verilmez. Karıştırıcıda yolun bağlantı indisi, ADC'de akış etiketi 1
ve kanal 0 seçilir.

İlk giriş akışının birinci BDL girdisi kayıt boyunda, ikincisi 262144
baytlık taşma payıdır. İlk IOC sonrasında RUN kapatılır. DMA hata
bitleri, LPIB ve tek tamamlama doğrulanır. Ardından ilk tampondaki
örnekler WAV dosyasına alınır. `dalga44-kayit` kapısı ALSA dosya
kaynağını QEMU hda-duplex üzerinden FAT imajındaki WAV ile karşılaştırır.
