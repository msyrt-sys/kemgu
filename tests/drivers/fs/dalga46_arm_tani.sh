#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
mkdir -p build/dalga46
w=$(calisma_ac build/dalga46/arm-tani)
calisma_izle "$w"
UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
    UEFI_CALISMA_DIZINI="$w/x86" UEFI_DERLEYICI=build/codegen bash test/bm_x86_uefi_harness.sh
PYTHONPATH=tests/qemu:tools PYTHONDONTWRITEBYTECODE=1 python3 -B tests/qemu/dalga46_arm_tani.py "$w" "$w/x86"
