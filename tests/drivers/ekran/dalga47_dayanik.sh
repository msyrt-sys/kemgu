#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga47
olcum_koku=$(calisma_ac build/dalga47/dayanik)
printf 'Dayanıklılık ölçüm dizini %s\n' "$olcum_koku"

tur() (
    local derleyici=$1 w
    shift
    w="$olcum_koku/${derleyici##*/}"
    mkdir -p "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh > "$w/derleme.log" 2>&1
    printf 'Dayanıklılık kaydı %s\n' "$w/sonuc.log"
    python3 -B tests/qemu/dalga47_dayanik.py "$w" "$derleyici" "$@" > "$w/sonuc.log" 2>&1 || {
        rc=$?
        tail -n 25 "$w/sonuc.log" >&2
        exit "$rc"
    }
)

tur build/codegen "$@"
