#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/ag:tests/drivers/uart:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/ag-bag.XXXXXX)
printf 'Dalga 44 bağlantı günlükleri %s\n' "$kok"
tur() (
    d=$1
    w="$kok/$d-e1000e"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "build/$d"
    python3 tests/qemu/surec_elf.py "$w/bag44.elf" --kaynak tests/drivers/ag/dalga44_bag_konuk.kem --derleyici "build/$d"
    python3 tests/drivers/ag/dalga44_bag_qemu.py "$w" e1000e "$w/ornek.ppm"
    for kip in igb yok; do
        sec=()
        if [[ "$kip" == yok ]]; then sec=(--negatif); fi
        hedef="$kok/$d-$kip"
        mkdir "$hedef"
        cp -r "$w/esp" "$hedef/"
        cp "$w/"{k,masaustu,bag44}.elf "$hedef/"
        python3 tests/drivers/ag/dalga44_bag_qemu.py "$hedef" igb "$hedef/ornek.ppm" "${sec[@]}"
    done
)
tur kemgu &
c_pid=$!
tur codegen &
s_pid=$!
rc=0
wait "$c_pid" || rc=$?
wait "$s_pid" || rc=$?
exit "$rc"
