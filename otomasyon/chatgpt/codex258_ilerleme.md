# Dalga 258 ilerleme

## 1. Sınır

Taban h0/k120 (808494326), görev a44c18027. ARM64 QEMU'da
`calistir_fs251` 7,00 sn, 24 pencere, 100 işlem, 21 bozma.
D5000 oluşturma ve silmede seri çıkışta iki kez
`ext2 dizin yazma siniri`. Okuma ve listeleme geçti.
`ext2_yer` 12 blok üstünde aramayı, `ext2_ekle` 13. bloku kesiyor.
Dosya yazma ve değiştirme, dosya ve dizin silme, dizin ve sembolik bağ
oluşturma, taşımanın iki ucu ve taşınan dizinin üst kaydı etkileniyor.
Her taranan bloğun yama olması ayrıca gereksiz yazma getiriyor.
