# Dalga 89 bulguları

## A · RAMFB

16 MiB ARM heap üzerinde 14.745.600 baytlık tahsis başarısız olunca iki
istek de (1024 ve 2560) 640×400 döndü. Önceki kiplerde eski 8.294.400
bayt korundu. Yalnız QEMU virt'in 2560×1440 RAMFB kipi, blok DMA'dan
1 MiB sonra başlayıp 0x43f10000'de biten alanı kullanır. RAM tabanı,
boyu ve DTB kesişimi denetlenir. Bu, virt'teki sabit DMA yerleşimine
bağımlıdır. Fiziksel donanıma ilişkin sonuç çıkarılamaz. Türkçe imleç
hareketi, arama ve kaydın ardından her iki mimaride içerik ğüşıöçİnot.
