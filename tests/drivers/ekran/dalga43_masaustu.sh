#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 43 masaüstü senaryosu gerekli}

tur() (
    local derleyici=$1 w ornek
    w=$(calisma_ac "build/dalga43/$senaryo")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga43/$senaryo-${derleyici##*/}.XXXXXX.ppm")
    printf 'Ekran örneği %s\n' "$ornek"
    if [[ "$senaryo" == oturum-d50 || "$senaryo" == oturum-tercih-d50 ]]; then
        local -a kip=()
        if [[ "$senaryo" == oturum-tercih-d50 ]]; then kip=(--tercih); fi
        python3 tests/qemu/dalga50_oturum.py "$w" "$derleyici" --ornek "$ornek" \
            --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}" "${kip[@]}"
        return
    fi
    if [[ "$senaryo" == tarayici || "$senaryo" == gorev ]]; then
        python3 "tests/qemu/dalga43_$senaryo.py" "$w" "$derleyici" --ornek "$ornek" \
            --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}"
        return
    fi
    python3 tests/qemu/dalga43_masaustu.py "$w" "$derleyici" --ornek "$ornek" --senaryo "$senaryo" \
        --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}"
)

mkdir -p build/dalga43
calisma_iki_tur "dalga43-$senaryo" "build/dalga43/$senaryo-gunluk" tur build/kemgu build/codegen
