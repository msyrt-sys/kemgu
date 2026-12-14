#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/hda.XXXXXX)
printf 'Dalga 44 HDA günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
case ${1:-} in
    pcm) betik=dalga44_pcm_qemu.py; kipler=(pcm codec-yok) ;;
    kayit) betik=dalga44_kayit_qemu.py; kipler=(kayit adc-yok) ;;
    '') betik=dalga44_hda_qemu.py; kipler=(output duplex codec-yok yok) ;;
    *) exit 2 ;;
esac
for derleyici in kemgu codegen; do
    for kip in "${kipler[@]}"; do
        hedef="$kok/$derleyici-$kip"
        UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$hedef" \
            UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
            bash test/bm_x86_uefi_harness.sh
        python3 "tests/drivers/ses/$betik" "$hedef" "$kip"
    done
done
