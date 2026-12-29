#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 29 QEMU senaryosu gerekli}
ad_gecerli() {
    local LC_ALL=C
    [[ $1 =~ ^[a-z][a-z0-9_]*$ ]]
}
if ! ad_gecerli "$senaryo"; then
    printf 'Bilinmeyen QEMU senaryosu: %s\n' "$senaryo" >&2
    exit 2
fi

kahin="tests/qemu/dalga29_${senaryo}_kahin.py"
if [[ ! -f $kahin ]]; then
    printf 'Bilinmeyen QEMU senaryosu: %s (betik yok: %s)\n' "$senaryo" "$kahin" >&2
    exit 2
fi
if [[ ${2:-} == --denetle ]]; then
    exit 0
fi

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d29-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    python3 "$kahin" "$w"
)

tur build/codegen
