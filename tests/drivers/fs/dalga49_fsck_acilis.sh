#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tests/drivers/fs:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga49
kok=$(mktemp -d build/dalga49/fsck.XXXXXX)
printf 'Açılış fsck deney dizini %s\n' "$kok"

for derleyici in kemgu codegen; do
    w=$kok/$derleyici
    mkdir "$w"
    (
        UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="build/$derleyici" \
            UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
        python3 tests/qemu/surec_elf.py "$w/masaustu.elf" --derleyici "build/$derleyici" \
            --kaynak test/kullanici/masaustu.kem
        python3 tests/drivers/fs/dalga49_fsck_acilis.py "$w" --masa "$w/masaustu.elf"
    ) >"$w/deney.log" 2>&1 || { printf 'Deney başarısız: %s\n' "$w/deney.log" >&2; exit 1; }
    tail -2 "$w/deney.log"
done
