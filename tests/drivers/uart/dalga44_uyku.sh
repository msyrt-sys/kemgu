#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/uyku.XXXXXX)
printf 'Dalga 44 S3 günlükleri %s\n' "$kok"
tur() (
    d=$1
    w="$kok/$d"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "build/$d"
    python3 tests/drivers/uart/dalga44_uyku_qemu.py "$w" "$w/masaustu.elf"
    y="$w-yok"
    mkdir -p "$y"
    cp -a "$w/esp" "$y/"
    cp "$w/k.elf" "$y/"
    python3 tests/drivers/uart/dalga44_uyku_qemu.py "$y" "$w/masaustu.elf" --negatif
)
tur kemgu &
c_pid=$!
tur codegen &
s_pid=$!
rc=0
wait "$c_pid" || rc=$?
wait "$s_pid" || rc=$?
exit "$rc"
