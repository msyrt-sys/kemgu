# Dalga 29 bulguları

## Koşum düzeni

- Hazır `codex/dalga29` dalı kullanılıyor. Görev commit'i korunuyor.
- Kök Makefile yerine yeni QEMU kapıları
  `tests/drivers/Makefile.drivers` üzerinden çağrılıyor. Host testleri mevcut
  köprü joker listelerine giriyor.
- A bölümü QEMU konukları Unix datagram soketi üzerinden yerel Python eşine
  bağlı. Pcap kayıtları QEMU kapandıktan sonra okunuyor.
