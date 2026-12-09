# Dalga 29 bulguları

## Koşum düzeni

- Hazır `codex/dalga29` dalı kullanılıyor. Görev commit'i korunuyor.
- Kök Makefile yerine yeni QEMU kapıları
  `tests/drivers/Makefile.drivers` üzerinden çağrılıyor. Host testleri mevcut
  köprü joker listelerine giriyor.
- A bölümü QEMU konukları Unix datagram soketi üzerinden yerel Python eşine
  bağlı. Pcap kayıtları QEMU kapandıktan sonra okunuyor.

## WAV giriş koşulu

QEMU 8.2.2 üzerinde `-audiodev wav,id=d29,in.path=örnek.wav`
`Parameter 'in.path' is unexpected` çıktısıyla durur.
`-device intel-hda -device hda-duplex,audiodev=d29` ile aynı WAV
arka ucu `Could not create a backend for voice 'adc'` bildirir.
Bölüm 8 ve 9'daki AC97 deneylerinde WAV çıkışı üretildi.
Kayıt komutunun koşulu bu QEMU sürümüyle sağlanamadı.

## Kabuk heap ve BMP ölçüm düzeltmeleri

İlk bölüm 19 tam takımında tahliyeli süreç kâhini self-host
turunda 65.584 bayt artış ölçtü. Sıradan komutlar için durum ve
grup ön tanıması metin ayırmadan yapıldı. C ve self-host
turlarındaki 150'şer süreçte ölçülen süreç heap artışı sıfırdı.

Yoğun QEMU koşumunda 32 bit BMP'nin ilk 233 satırı doğru çizildi,
son 18 satır süre sınırına takıldı. Bitişik satırlar tek tamponlu
okumaya alındı. BMP kapısı iki derleyiciyle üç kez, eski
görüntü kaydırma kapısı iki derleyiciyle birer kez geçti.

ARM gzip olumsuz fikstüründe CRC32 değiştirilirken ISIZE alanı
korundu. Böylece iki derleyicide de beklenen CRC32 hatası ölçüldü.

## Kabuk derleme belleği

`calistir_derleme_olcum`, `d10e36fd` sürümünde self-host kabuk
derlemesi için 364.740 KiB tepe RSS ölçtü. Sabit sınır 360.816 KiB.
Tek başına üç tekrarda 364.604, 364.612 ve 364.612 KiB ölçüldü.
En büyük iki IR işlevi her Unicode kaydı için ayrı dizi ekleme
ifadeleri üreten büyük ve küçük harf tablolarıydı.

Tablo sabit boylu UTF-8 kayıtlarına dönüştürüldü. Harf dönüşümü
eşleme dizisini kurmadan ikili arama yapıyor. Eski ve yeni veri
çıktısındaki 1.525 üst ve 1.433 alt eşleme birebir karşılaştırıldı.
Unicode, Türkçe harf ve yol karşılaştırma sınır testleri C ve
self-host ile geçti. Düzenleme sonrası kabuk derlemesinde C
63.320 KiB, self-host 309.080 KiB tepe RSS ölçüldü.

## ARM TCP kapatma kâhinindeki sıra

Yerel eş TCP RST gönderdiğinde ilk seri sorgu ağ kartının
çerçeveyi işlemesinden önce dönebiliyordu. Kâhin etkin bağlantıyı
ve dinleyicileri doğruladıktan sonra RST gönderiyor ve yalnız
dinleyici satırları kalana kadar sınırlı süreyle sorguluyor.
Düzeltmeyle ARM ağ kapısı tek başına üç kez C ve self-host ile geçti.

## Tam takım ölçüm tekrarları

Ara 15, ara 20 ve bölüm 19'un ilk tam takımı farklı sabit çalışma
ağaçlarında eşzamanlı koştu. X86 NTP/PS2 ve ARM CNTV/SMP
ölçümlerinin kırmızı turları aşağıdaki hedeflerle tekrarlandı.
Teslim sürümünün iki tam takımı sırayla ve sekiz iş yuvasıyla koştu.

- 15 koşumundaki `calistir_bm_x86_acilis_suresi` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 15 koşumundaki `calistir_bm_x86_ntp` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 15 koşumundaki `calistir_bm_x86_smp_bellek` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 15 koşumundaki `calistir_x86_erken_gop` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 20 koşumundaki `calistir_arm_smp` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 20 koşumundaki `calistir_arm_smp_kilit` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 20 koşumundaki `calistir_arm_zaman_orani` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.
- 20 koşumundaki `calistir_bm_x86_ps2_irq_self` tek başına tekrarlandı. Üç rc değeri 0, 0, 0.

## IPv6 kâhinindeki bekleme yarışı

Toplu koşumda ilk DAD çerçevesi telde görüldükten hemen sonra konuk
arayüzünün aday öneki henüz yayımlanmamış olabiliyordu. Kâhin önce
yayımlanan öneki gördükten sonra DAD sonucunu bekler. HTTP kâhininde
kılavuza alınan örnek için Host başlığı da aynı adresle karşılaştırılır.
Düzeltmeden sonra IPv6 kapısı tek başına ardışık üç koşumda geçti.
