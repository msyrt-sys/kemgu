#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/tcp-pcap)
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu \
        python3 tests/drivers/ag/tcp_kayip_pcap.py "$w"
)

calisma_iki_tur TCP-PCAP build/tcp-pcap-gunluk tur build/kemgu build/codegen
