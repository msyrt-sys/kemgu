# Dalga 34 bulguları

## HTTP gzip istemci sınırı

VARSAYIM — Girdi ve çıktı için ayrı 2 MiB sınırı, x86_64 kullanıcı
sürecinin 8 MiB heap alanında iki gövdeyi ve çözücü çalışma alanını
aynı anda barındırır. Kimlik kodlu indirme önceki akış sınırını kullanır.

## HTTP sunucu sıkıştırma sınırı

VARSAYIM — 120 KiB statik dosya ile sabit Huffman kodlayıcısının en
büyük çıktısı, her bağlantının mevcut 256 KiB PUT alanına sığar.
Daha büyük statik dosyalar kimlik kodlamasıyla akıtılır.

## Ana mimari sınırları

- ARM64 HTTP istemcisi ve statik sunucusu 64 KiB'lık dosyaları işler.
  Sıkıştırıcı bu boyu aşan bir çıktı ürettiğinde sunucu kimlik
  kodlamasını kullanır. ARM64 sunucu bir bağlantıyı sırayla işler.
- Sistem izleyicisi son 60 zaman dilimini çizer. x86_64 bellek
  göstergesi yönetilen sayfa çerçevelerini, ARM64 göstergesi
  çekirdeğin dinamik bellek havuzunu ölçer.
- KVM ve TCG ölçümlerinin konak CPU yüküne bağlı örneği 10. bölümün
  ara takım kaydında. Konak sakinleştiğinde ARM SMP kapısı üç
  yalıtık koşumda 75–125 Hz bandında kaldı.

## İlerlemeli JPEG

ÖLÇÜLDÜ — Pillow 67×45, 4:2:0, 2.616 bayt, SOF2 ve on SOS
işaretli bir resmi başarıyla açtı. C ve self-host QEMU konukları
aynı dosyayı `HATA JPEG ilerlemeli JPEG` ile reddetti ve 2 döndürdü.
Mevcut çözücü temel JPEG taramasını işler. İlerlemeli JPEG için
katsayıların taramalar arasında saklanması, kademeli AC/DC
iyileştirmesi ve taramalar arasında Huffman tablolarının takibi
gerekiyor. Ölçüm `build/d34-ek5-qemu.log`.
