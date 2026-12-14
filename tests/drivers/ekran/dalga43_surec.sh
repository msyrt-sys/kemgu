#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w ornek
    w=$(calisma_ac "build/dalga43/baski")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga43/baski-${derleyici##*/}.XXXXXX.ppm")
    printf 'Ekran örneği %s\n' "$ornek"
    python3 tests/qemu/dalga43_surec.py "$w" "$derleyici" --ornek "$ornek" \
        --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}"
)

mkdir -p build/dalga43
if (( $# == 1 )); then
    tur "$1"
else
    calisma_iki_tur dalga43-baski build/dalga43/baski-gunluk tur build/kemgu build/codegen
fi
