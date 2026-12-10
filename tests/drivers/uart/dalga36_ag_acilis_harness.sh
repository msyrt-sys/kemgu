#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-ag.XXXXXX)
printf 'Dalga 36 ağ açılış günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
for derleyici in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tools/donanim/ag_acilis_imaj.py "$kok/$derleyici/k.elf" "$kok/$derleyici/imaj"
    python3 - "$kok/$derleyici" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
b = bytearray((p / 'k.elf').read_bytes())
assert b[:4] == b'\x7fELF'
b[0] = 0
(p / 'bozuk.elf').write_bytes(b)
PY
    python3 tools/donanim/ag_acilis_imaj.py "$kok/$derleyici/bozuk.elf" "$kok/$derleyici/bozuk-imaj"
    for kip in pxe http; do
        python3 tests/drivers/uart/dalga36_ag_acilis_qemu.py "$kok/$derleyici/imaj" "$kok/$derleyici-$kip" "$kip"
        python3 tests/drivers/uart/dalga36_ag_acilis_qemu.py "$kok/$derleyici/bozuk-imaj" "$kok/$derleyici-$kip-bozuk" "$kip" --bozuk
    done
done
