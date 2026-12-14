#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 43 süreç senaryosu gerekli}
shift

tur() (
    local derleyici=$1 w ornek
    w=$(calisma_ac "build/dalga43/$senaryo")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga43/$senaryo-${derleyici##*/}.XXXXXX.ppm")
    printf 'Ekran örneği %s\n' "$ornek"
    python3 tests/qemu/dalga43_surec.py "$w" "$derleyici" --ornek "$ornek" --senaryo "$senaryo" \
        --tekrar "${DALGA43_TEKRAR:-100}" \
        --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}"
)

mkdir -p build/dalga43
if (( $# == 1 )); then
    tur "$1"
else
    calisma_iki_tur "dalga43-$senaryo" "build/dalga43/$senaryo-gunluk" tur build/kemgu build/codegen
fi
