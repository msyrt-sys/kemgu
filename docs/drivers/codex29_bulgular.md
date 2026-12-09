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
