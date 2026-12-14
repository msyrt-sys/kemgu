#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w ornek
    w=$(calisma_ac build/dalga43/arm)
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga43/arm-${derleyici##*/}.XXXXXX.ppm")
    printf 'Ekran örneği %s\n' "$ornek"
    python3 tests/qemu/dalga43_arm.py "$w" "$derleyici" --ornek "$ornek" \
        --kaynak "${DALGA43_ARM_KAYNAK:-build/kem_os_comb.kem}" --profil
)

mkdir -p build/dalga43
calisma_iki_tur dalga43-arm build/dalga43/arm-gunluk tur build/kemgu build/codegen
