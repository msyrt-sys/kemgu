#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 29 QEMU senaryosu gerekli}
if [[ ! $senaryo =~ ^[a-z][a-z0-9_]*$ || ! -f tests/qemu/dalga29_${senaryo}_kahin.py ]]; then
    printf 'Bilinmeyen QEMU senaryosu: %s\n' "$senaryo" >&2
    exit 2
fi

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d29-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    SUREC_KAHIN_DERLEYICI="$derleyici" python3 "tests/qemu/dalga29_${senaryo}_kahin.py" "$w"
)

calisma_iki_tur "dalga29-$senaryo" "build/dalga29-$senaryo-gunluk" tur build/kemgu build/codegen
