#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/yeniden.XXXXXX)
printf 'Dalga 44 yeniden başlatma günlükleri %s\n' "$kok"
python3 - "$kok/kem_os_x86_kabuk.kem" <<'KEM'
from pathlib import Path
import sys
s = Path("test/ornekler/kem_os_x86_kabuk.kem").read_text()
eski = "eğer yeniden { guc_yeniden_asama(0); }"
assert s.count(eski) == 1
Path(sys.argv[1]).write_text(s.replace(eski,
    "eğer yeniden { güvensiz { guc_reset_adr=0; } guc_yeniden_asama(0); }"))
KEM
tur() (
    d=$1
    w="$kok/$d"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "build/$d"
    python3 tests/drivers/uart/dalga44_yeniden_qemu.py "$w" "$w/masaustu.elf" "$w/ornek.ppm"
    yedek="$w-cf9"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$yedek" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK="$kok/kem_os_x86_kabuk.kem" \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/drivers/uart/dalga44_yeniden_qemu.py "$yedek" "$w/masaustu.elf" "$yedek/ornek.ppm" --reset CF9
)
tur kemgu &
c_pid=$!
tur codegen &
s_pid=$!
rc=0
wait "$c_pid" || rc=$?
wait "$s_pid" || rc=$?
exit "$rc"
