#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/dalga46/esp)
    calisma_izle "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
      UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga46_esp_gunluk.py "$w"
)
mkdir -p build/dalga46
calisma_iki_tur dalga46-esp build/dalga46/gunluk tur build/kemgu build/codegen
