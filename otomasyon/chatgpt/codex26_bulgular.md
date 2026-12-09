# Dalga 26 bulguları

## C26-009 — ARM virt USB

ARM virt QEMU 8.2.2, `qemu-xhci` denetleyicisini PCI `00:01.0` üzerinde gösterdi. QMP, aynı denetleyicide klavye ve USB MSD doğruladı. BAR0, 16 KiB ve 64 bit. Doğrudan çekirdek açılışından önce adres atanmamıştı.

ARM çekirdeğinin PCI ECAM/BAR kurulumu, xHCI yürütücüsü ve VFS için USB blok bağlama yolu tamamlanmadı. Bu konak ölçümü, konukta klavye veya depolama desteğini kanıtlamaz.

## C26-011 — FAT32 işlemlerinde canlı heap büyümesi

C ile derlenen x86 QEMU konuğunda beş ısınma işlemi sonrasında on FAT32 oluşturma, yazma, okuma ve silme çevrimi canlı heap'i 3.507.024 → 7.442.064 bayta çıkardı. Boş fiziksel çerçeve 45.395, süreç ve soket tabloları sıfırda kaldı. Kâhin canlı heap'i ayırıcının serbest listesi ile ayırma üst sınırının farkından ölçer. Büyümenin kaynağı giderilene kadar 1.000 FAT32 çevrimi sızıntısızlık kapısı açık.

1.000 süreç başlatıp toplayan ilk ölçümde heap 1.473.920 → 1.605.088 bayt oldu. Fiziksel çerçeve, süreç, soket ve TCP sayaçları başlangıca döndü.
