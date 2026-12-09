#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 28 kabuk kapısı gerekli}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d28-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    SUREC_KAHIN_DERLEYICI="$derleyici" python3 "tests/qemu/dalga28_${senaryo}_kahin.py" "$w"
)

calisma_iki_tur "dalga28-$senaryo" "build/dalga28-$senaryo-gunluk" tur build/kemgu build/codegen
