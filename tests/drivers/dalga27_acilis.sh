#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools:tools/kapi
export PYTHONDONTWRITEBYTECODE=1
w=$(calisma_ac build/d27-acilis-sure)
calisma_izle "$w"
UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI=build/codegen UEFI_YALNIZ_DERLE=1 \
    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
python3 tests/drivers/profil_kahin.py x86 "$w" build/codegen
python3 tests/qemu/dalga27_acilis.py "$w"
