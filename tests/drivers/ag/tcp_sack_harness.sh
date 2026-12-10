#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu:tools

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/tcp-sack)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/ag_tcp_secenek.py "$w" sacksiz
    python3 tests/qemu/ag_tcp_secenek.py "$w" sackli
)

calisma_iki_tur TCP-SACK build/tcp-sack-gunluk tur build/kemgu build/codegen
