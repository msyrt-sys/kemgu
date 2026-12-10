# Dalga 34 bulguları

## HTTP gzip istemci sınırı

VARSAYIM — Girdi ve çıktı için ayrı 2 MiB sınırı, x86_64 kullanıcı
sürecinin 8 MiB heap alanında iki gövdeyi ve çözücü çalışma alanını
aynı anda barındırır. Kimlik kodlu indirme önceki akış sınırını kullanır.

## HTTP sunucu sıkıştırma sınırı

VARSAYIM — 120 KiB statik dosya ile sabit Huffman kodlayıcısının en
büyük çıktısı, her bağlantının mevcut 256 KiB PUT alanına sığar.
Daha büyük statik dosyalar kimlik kodlamasıyla akıtılır.
