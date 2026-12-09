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
