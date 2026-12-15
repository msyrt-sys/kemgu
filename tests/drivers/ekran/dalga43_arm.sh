#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools PYTHONDONTWRITEBYTECODE=1
senaryo=${1:-arm}

tur() (
    local derleyici=$1 w ornek
    local kip=--profil
    if [[ "$senaryo" == arm-turkce ]]; then kip=--turkce; fi
    w=$(calisma_ac "build/dalga43/$senaryo")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga43/$senaryo-${derleyici##*/}.XXXXXX.ppm")
    printf 'Ekran örneği %s\n' "$ornek"
    python3 tests/qemu/dalga43_arm.py "$w" "$derleyici" --ornek "$ornek" \
        --kaynak "${DALGA43_ARM_KAYNAK:-build/kem_os_comb.kem}" "$kip"
)

mkdir -p build/dalga43
calisma_iki_tur "dalga43-$senaryo" "build/dalga43/$senaryo-gunluk" tur build/kemgu build/codegen
