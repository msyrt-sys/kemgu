#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 31 kapısı gerekli}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d31-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    SUREC_KAHIN_DERLEYICI="$derleyici" python3 "tests/qemu/dalga31_${senaryo}_kahin.py" "$w"
)

if [[ "$senaryo" == izin_olcum ]]; then
    # Ölçüm sırasında iki QEMU konuğu aynı CPU zamanı için yarışmasın.
    tur build/kemgu
    tur build/codegen
else
    calisma_iki_tur "dalga31-$senaryo" "build/d31-$senaryo-gunluk" tur build/kemgu build/codegen
fi
