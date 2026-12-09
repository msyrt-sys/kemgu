#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools:tools/kapi
export PYTHONDONTWRITEBYTECODE=1

mimari=$1

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d26-profil-$mimari")
    calisma_izle "$w"
    if [ "$mimari" = x86 ]; then
        UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
            UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    fi
    python3 tests/drivers/profil_kahin.py "$mimari" "$w" "$derleyici"
)

calisma_iki_tur "profil-$mimari" "build/profil-$mimari-gunluk" tur build/kemgu build/codegen
