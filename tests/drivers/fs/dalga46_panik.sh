#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/ag:tests/drivers/disk:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/dalga46/panik)
    calisma_izle "$w"
    UEFI_SMP_DENEY=saglamlik UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
      UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga46_panik.py "$w" "$derleyici"
)
mkdir -p build/dalga46
calisma_iki_tur dalga46-panik build/dalga46/panik-gunluk tur build/kemgu build/codegen
