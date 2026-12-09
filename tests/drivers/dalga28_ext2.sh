#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools:tests/drivers/fs
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:-yaz}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/d28-ext2)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    if [[ "$senaryo" == dolu ]]; then
        python3 tests/qemu/surec_elf.py "$w/ext2-dolu.elf" --derleyici "$derleyici"             --kaynak tests/drivers/fs/ext2_dolu_konuk.kem
        python3 tests/drivers/fs/ext2_dolu_kahin.py "$w"
    else
        python3 tests/drivers/fs/ext2_yaz_kahin.py "$w" "$senaryo"
    fi
)

calisma_iki_tur dalga28-ext2 build/dalga28-ext2-gunluk tur build/kemgu build/codegen
