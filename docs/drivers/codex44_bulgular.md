# Dalga 44 bulguları

## HDA RIRB eşik bildirimi

QEMU 8.2.2'de RIRB yanıt eşiği 1 iken ikinci CORB komutu, ilk yanıt bildirimi temizlenene kadar ilerlemedi. İlk ölçümde sırasıyla CORBWP 2 ve RIRBWP 1 okundu. RIRB yanıt bildirimi etkinleştirilip her tüketilen yanıtta W1C ile temizlenince komutlar ilerledi. Denetleyicinin genel kesme maskesi keşif sırasında kapalı kalır. [QEMU 8.2.2 HDA modeli](https://github.com/qemu/qemu/blob/v8.2.2/hw/audio/intel-hda.c)

Bayt dizisi halinde QMP `pmemsave` okuması aynı 32 bit sınırındaki farklı HDA kayıtlarını ayrı ayrı okumadı. Kâhin MMIO kayıtlarını doğru erişim genişliğiyle `xp`, konuk RAM'inde duran DMA halkalarını `pmemsave` ile okur.
