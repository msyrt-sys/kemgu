#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w ornek
    w=$(calisma_ac "build/dalga42-odak")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga42/odak-${derleyici##*/}.XXXXXX.ppm")
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/dalga42_masaustu_kahin.py "$w" "$derleyici" --ornek "$ornek" \
        --kaynak "${DALGA42_KAYNAK:-test/kullanici/masaustu.kem}"
)

mkdir -p build/dalga42
if (( $# == 1 )); then
    tur "$1"
else
    calisma_iki_tur dalga42-odak build/dalga42/odak-gunluk tur build/kemgu build/codegen
fi
