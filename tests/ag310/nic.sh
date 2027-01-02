#!/usr/bin/env bash
# Kullanım: nic.sh arm | iş… (e1000 igb rtl8139 ecm usb hub). Kabuk çekirdeği ortak önbellekten gelir.
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
w=$(calisma_ac build/nic310)
calisma_izle "$w"
[ "$1" = arm ] || UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI=build/codegen UEFI_YALNIZ_DERLE=1 \
    UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu python3 tests/ag310/nic310.py "$w" "$@"
