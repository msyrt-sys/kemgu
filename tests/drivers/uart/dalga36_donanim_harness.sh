#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-donanim.XXXXXX)
printf 'Dalga 36 donanım raporu günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
bash otomasyon/chatgpt/dogrula.sh tests/drivers/pci/donanim_test.kem
derleyici=codegen
UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
    UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
    bash test/bm_x86_uefi_harness.sh
python3 tests/drivers/uart/dalga36_donanim_qemu.py "$kok/$derleyici"
python3 tests/drivers/uart/dalga36_donanim_qemu.py "$kok/$derleyici" --usb-yok
