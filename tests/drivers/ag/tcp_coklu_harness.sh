#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/tcp-coklu)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/tcpcoklu.elf" --kaynak tests/drivers/ag/tcp_coklu_konuk.kem \
        --derleyici "$derleyici"
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu \
        python3 "${TCP_COKLU_KAHIN:-tests/drivers/ag/tcp_coklu.py}" "$w"
)

calisma_iki_tur TCP-COKLU build/tcp-coklu-gunluk tur build/kemgu build/codegen
