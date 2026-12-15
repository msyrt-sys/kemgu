#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tools
export PYTHONDONTWRITEBYTECODE=1

temel=${1:?aşama işaretleri öncesi Git revizyonu gerekli}
asama=${2:?aşama işaretleri ve bekçi sonrası Git revizyonu gerekli}
shift 2
mkdir -p build/dalga47
w=$(realpath "$(calisma_ac build/dalga47/acilis-olcum)")
kaynak_koku=$PWD
printf 'Açılış ölçüm dizini %s\n' "$w"
for ad in temel asama; do
    mkdir "$w/$ad"
    git archive "${!ad}" | tar -xf - -C "$w/$ad"
    ln -s "$kaynak_koku/build" "$w/$ad/build"
done

# Aynı QEMU oturum donanımı ve imaj şekliyle sıralı ve dönüşümlü çiftler.
for derleyici in kemgu codegen; do
    for ad in temel asama; do
        (
            cd "$w/$ad"
            KEMGU_CEKIRDEK_ONBELLEK=0 UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
                UEFI_CALISMA_DIZINI="$w/$ad-$derleyici" UEFI_DERLEYICI="build/$derleyici" \
                bash test/bm_x86_uefi_harness.sh
        )
    done
    python3 -B tests/qemu/dalga47_acilis_olcum.py "$w/temel-$derleyici" \
        "$w/asama-$derleyici" "$w/$derleyici.csv" "$@"
done
