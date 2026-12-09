#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tests/qemu:tools

tur() (
    local derleyici=$1 w
    shift
    w=$(calisma_ac build/d26-omur)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/omur.elf" --kaynak tests/qemu/omur_konuk.kem \
        --derleyici "$derleyici"
    python3 tests/qemu/omur_kahin.py "$w" "$@"
)

calisma_iki_tur omur build/d26-omur-gunluk tur build/kemgu build/codegen "$@"
