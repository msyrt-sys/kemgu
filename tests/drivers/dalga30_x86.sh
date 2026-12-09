#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 30 kapısı gerekli}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d30-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    export SUREC_KAHIN_DERLEYICI="$derleyici"
    local kahin="tests/qemu/dalga30_${senaryo}_kahin.py"
    if [[ $senaryo == dhcp && ${DALGA30_DNSMASQ:-0} == 1 ]] && unshare -Urn true; then
        unshare -Urn bash -c 'ip link set lo up && exec python3 "$1" "$2"' _ "$kahin" "$w"
    else
        python3 "$kahin" "$w"
    fi
)

calisma_iki_tur "dalga30-$senaryo" "build/dalga30-$senaryo-gunluk" tur build/kemgu build/codegen
