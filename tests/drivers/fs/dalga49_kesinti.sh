#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tools:tests/drivers/fs
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga49
kok=$(mktemp -d build/dalga49/kes.XXXXXX)
printf 'Kesinti deneyi: %s\n' "$kok"
derleyici=codegen
w=$kok/$derleyici
mkdir "$w"
(
    python3 tests/drivers/fs/dalga49_kesinti.py "$w" --konuk-uret
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="build/$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK="$w/kem_os_x86_kabuk.kem" bash test/bm_x86_uefi_harness.sh
    python3 tests/drivers/fs/dalga49_kesinti.py "$w" "$@"
) >"$w/deney.log" 2>&1 || { printf 'Deney başarısız: %s\n' "$w/deney.log" >&2; exit 1; }
tail -1 "$w/deney.log"
