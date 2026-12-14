#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/hda.XXXXXX)
printf 'Dalga 44 HDA günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
for derleyici in kemgu codegen; do
    for kip in output duplex codec-yok yok; do
        hedef="$kok/$derleyici-$kip"
        UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$hedef" \
            UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
            bash test/bm_x86_uefi_harness.sh
        python3 tests/drivers/ses/dalga44_hda_qemu.py "$hedef" "$kip"
    done
done
