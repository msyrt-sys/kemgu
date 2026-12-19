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

## Açılışta görülen PANIK satırı

`uefi_bellek_kur_ic`, diskleri taramadan önce `uefi_tahsis` ile
AYNA için 16, PANIK için 8 sayfa ayırır. OVMF deneyi 1048576 +
16 × 4096 = 1114112 adresinde 8 × 4096 = 32768 bayt verdi. Bu
başarılı tahsisi mevcut `tests/qemu/bm_uefi.py` de bekliyor. Fiziksel
makinede bu tek satırdan bir çökme sonucu çıkarılamaz.

1 GiB FAT32 ESP ve 237 GiB ext4 içeren seyrek GPT dosyasıyla da
aynı satır çıktı ve kabuk açıldı. Önceki `diskler` çıktısı ext4'ü
atlıyordu. Yeni listede tanınmayan NVMe bölümü için bağlama kaydı
yoktur. QMP'nin yazma sayacı ile ham imajın GPT ve bölüm başlangıçları
ayrıca denetlenir. Fiziksel diske erişilmedi.
