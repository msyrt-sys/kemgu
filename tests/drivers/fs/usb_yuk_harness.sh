#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/usb-yuk)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/buyuk.elf" --derleyici "$derleyici" \
        --kaynak "${DALGA24_USB_KONUK:-tests/drivers/fs/buyuk_disk_konuk.kem}"
    PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/fs/buyuk_disk_kahin.py "$w" --yalniz-usb
)

calisma_iki_tur USB-YUK build/usb-yuk-gunluk tur build/kemgu build/codegen
