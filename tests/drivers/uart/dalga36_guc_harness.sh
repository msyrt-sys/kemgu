#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-guc.XXXXXX)
printf 'Dalga 36 güç günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
python3 - "$kok" <<'PY'
from pathlib import Path
import sys
kok = Path(sys.argv[1])
ayni = 'eğer yeniden { guc_yeniden_asama(0); }'
degisik = 'eğer yeniden { güvensiz { guc_reset_adr=0; } guc_yeniden_asama(0); }'
dosya = Path('test/ornekler/kem_os_x86_kabuk.kem')
metin = dosya.read_text(encoding='utf-8')
assert metin.count(ayni) == 1
(kok / dosya.name).write_text(metin.replace(ayni, degisik), encoding='utf-8')
PY
for derleyici in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/drivers/uart/dalga36_guc_qemu.py "$kok/$derleyici"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici-cf9" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK="$kok/kem_os_x86_kabuk.kem" \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/drivers/uart/dalga36_guc_qemu.py "$kok/$derleyici-cf9" --reset-yolu CF9
done
