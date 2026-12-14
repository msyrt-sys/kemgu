#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/zaman.XXXXXX)
printf 'Dalga 44 zaman günlükleri %s\n' "$kok"
tur() (
    d=$1
    w="$kok/$d"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/zaman44.elf" --kaynak tests/drivers/uart/dalga44_zaman_konuk.kem --derleyici "build/$d"
    python3 tests/drivers/uart/dalga44_zaman_qemu.py "$w"
    y="$w-pit"
    mkdir -p "$y"
    cp -a "$w/esp" "$y/"
    cp "$w/k.elf" "$w/zaman44.elf" "$y/"
    python3 tests/drivers/uart/dalga44_zaman_qemu.py "$y" --pit
)
tur kemgu &
c_pid=$!
tur codegen &
s_pid=$!
rc=0
wait "$c_pid" || rc=$?
wait "$s_pid" || rc=$?
exit "$rc"
