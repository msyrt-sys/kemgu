#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh

senaryo=$1

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    case "$senaryo" in
        usb_yuk)
            python3 tests/qemu/surec_elf.py "$w/buyuk.elf" --derleyici "$derleyici" \
                --kaynak "${DALGA24_USB_KONUK:-tests/drivers/fs/buyuk_disk_konuk.kem}"
            PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/fs/buyuk_disk_kahin.py "$w" --yalniz-usb
            PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/fs/yavas_flush.py "$w" ;;
        disk_dolu)
            PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu \
                python3 "${DALGA24_DOLULUK_KAHIN:-tests/drivers/fs/disk_dolu.py}" "$w" ;;
        *) exit 2 ;;
    esac
)

tur build/codegen
