#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 kahin=$2 w
    w=$(calisma_ac build/d36-term)
    calisma_izle "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    SUREC_KAHIN_DERLEYICI="$derleyici" python3 "tests/qemu/$kahin.py" "$w"
)

calisma_iki_tur 'Dalga 36 terminal' build/d36-term-log tur build/kemgu build/codegen "$1"
