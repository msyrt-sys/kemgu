#!/usr/bin/env bash
# LFENCE için SSE2 hedef özelliği açık. Konuk yalnız genel yazmaç kullanır.
set -euo pipefail
dizin=$1
derleyici=$2
kaynak=$3
cat runtime/kem_heap.kem runtime/kem_zaman.kem runtime/kem_gorev_cekirdek.kem \
    runtime/kem_virtio_blk.kem runtime/kem_minifs.kem runtime/kem_virtio_net.kem \
    runtime/kem_dtb.kem runtime/kem_dizi_genis.kem \
    runtime/mimari/x86_64/kem_{zaman_hw,gorev_hw,uart,bariyer,platform,pvh,kesif,mmu_hw,ring3_hw,pci_hw,gc_yurut,ekran_bga}.kem \
    "$kaynak" > "$dizin/comb.kem"
source test/cekirdek_onbellek.sh
cekirdek_ir=(clang -target x86_64-unknown-none -ffreestanding -nostdlib -msse2 -mno-implicit-float -O0 -Wno-override-module -ffunction-sections -fdata-sections)
cekirdek_onbellek "$dizin" "$derleyici" linker/bare-metal-x86_64.ld \
    build/bm_x86_start.o build/bm_x86_kesme.o build/bm_x86_gorev.o build/bm_x86_uart.o build/bm_x86_yazdir.o build/bm_x86_panik.o
llvm-objdump -d "$dizin/k.o" > "$dizin/talimatlar.txt"
if grep -Eq '%(xmm|ymm|zmm|mm)[0-9]+' "$dizin/talimatlar.txt"; then
    echo 'Konuğun kayan nokta/SIMD bağlamı kullanılmamalı' >&2
    exit 1
fi
