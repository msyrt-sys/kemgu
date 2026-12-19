# Dalga 63 ölçümleri

QEMU 8.2 Q35, OVMF ve QMP ile intel-hda BAR0 32 bit çıktı.
PCIe kök portundaki NVMe 64 bit, önceden getirilemeyen BAR'ını
0x81200000 adresinde aldı. Köprünün bu penceresi 32 bit.
Yüksek adresi zorladığını varsaymak yerine aynı konukta kökte gerçek
yüksek NVMe, köprüde yüksek virtio BAR ve ikinci NVMe, ayrıca HDA
sınanıyor. Fiziksel cAVS'ın yüksek BAR'ı bu modelle doğrudan ölçülemez.

ARM virt cihaz ağacında 64 bit PCI aralığı 0x8000000000 ile başlıyor.
39 bit sanal adresin dışında kaldığı için ilk GiB ayrı bir Device
penceresinden görülüyor. Sınama bu aralığın ilk 16 KiB sonrasını kullanır.
