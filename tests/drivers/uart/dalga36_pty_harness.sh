#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-pty.XXXXXX)
printf 'Dalga 36 PTY günlükleri %s\n' "$kok"
for derleyici in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$kok/$derleyici/merhaba.elf" \
        --kaynak test/kullanici/merhaba.kem --derleyici "build/$derleyici"
    BM_YALNIZ_DERLE=1 BM_CALISMA_DIZINI="$kok/$derleyici-panik" BM_DERLEYICI="build/$derleyici" \
        bash test/bm_x86_panik_harness.sh
    for kip in kabuk panik; do
        dizin="$kok/$derleyici"
        if [[ $kip = panik ]]; then dizin+="-panik"; fi
        PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/dalga36_pty_qemu.py "$dizin" "$kip"
    done
done
