#!/usr/bin/env bash
# KEMGU C ve öz derleyici, birbirinden bağımsız OVMF imajlarına açılır.
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-seri.XXXXXX)
printf 'Dalga 36 seri günlükleri %s\n' "$kok"
for derleyici in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    for kip in com1 com2 gecersiz com-yok; do
        PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/dalga36_seri_qemu.py \
            "$kok/$derleyici" "$kok/$derleyici-$kip" "$kip"
    done
done
