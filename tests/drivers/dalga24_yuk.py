#!/usr/bin/env python3
"""Dalga 23 yük taramasına o dalgada eklenen QEMU kâhinlerini kat."""

import sys

from dalga23_yuk import GRUPLAR, main


EK_GRUPLAR = (
    (
        "calistir_bm_x86_ag_udp",           # DNS
        "calistir_bm_x86_http",             # curl ile /ev ve büyük dosya
    ),
    (
        "calistir_bm_x86_disk",             # FAT32 günlük ve büyük disk
        "calistir_bm_x86_ramdisk",          # FAT32 uzun ad
        "calistir_x86_erken_gop",           # GOP piksel ve geçmiş
    ),
    (
        "calistir_bm_x86_cok_surec_arka",    # ön ve arka plan işleri
        "calistir_bm_x86_arac16",           # metin araçları
    ),
)

# IPv4 sınır deneyi ve USB açık dosya deneyi önceki kapılarda çalışır.
# ARM kabuk paritesi, aynı çekirdek ürünlerini kullanan zaman/SMP grubunda sıraya girer.
AG, USB, SMP, ZAMAN = GRUPLAR
KAPILAR = (AG, USB, SMP, (*ZAMAN, "calistir_kem_os_arm_ag"), *EK_GRUPLAR)


if __name__ == "__main__":
    try:
        sys.exit(main(KAPILAR))
    except KeyboardInterrupt:
        sys.exit(130)
