"""Aynı ayardaki x86 Linux konuğu bulunmadığında iş miktarı alt sınırları."""
from math import ceil


def oranlar(sonuc):
    oran = {}

    def ekle(ad, adet, en_az):
        if not 0 < en_az <= adet:
            raise ValueError((ad, adet, en_az))
        oran[ad] = round(adet/en_az, 3)

    for ad in ('fare', 'surukle', 'tus', 'kaydir'):
        k = sonuc[ad]
        ekle(ad, k['bayt'], 4*k['degisen'])
    for aygit in ('nvme0', 'ahci0', 'usb0'):
        for duzen in ('sirali', 'daginik'):
            for yon in ('oku', 'yaz'):
                ad = f'{aygit}_{duzen}_{yon}'
                k = sonuc[ad]
                # Aradaki sektörleri taşımadan, 64 KiB üst sınırıyla.
                en_az = ceil(k['bayt']/(65536 if duzen == 'sirali' else 4096))
                ekle(ad, k['istek'], en_az)
                ekle(ad+'_dma', k['dma_kopya_B'], k['bayt'])
    for ad in ('tcp_al', 'tcp_gonder'):
        k = sonuc[ad]
        ekle(ad, k['veri_cercevesi'], ceil(k['bayt']/1460))
    return oran
