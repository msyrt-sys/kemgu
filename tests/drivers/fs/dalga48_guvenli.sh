#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga48
olcum_koku=$(calisma_ac build/dalga48/guvenli)
printf 'Otomatik güvenli kip ölçüm dizini %s\n' "$olcum_koku"

tur() (
    local derleyici=$1 w
    w="$olcum_koku/${derleyici##*/}"
    mkdir -p "$w"
    python3 -B tests/qemu/dalga48_guvenli.py --mutasyon \
        test/ornekler/kem_os_x86_kabuk.kem "$w/kem_os_x86_kabuk.kem" "${DALGA48_OTOMATIK_YOK:-0}"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" \
        UEFI_KAYNAK="$w/kem_os_x86_kabuk.kem" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga48_guvenli.py "$w" "$derleyici"
)

calisma_iki_tur dalga48-guvenli "$olcum_koku/tur" tur build/kemgu build/codegen
