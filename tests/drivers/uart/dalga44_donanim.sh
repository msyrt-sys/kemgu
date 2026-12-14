#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kip=${1:-rapor}
kok=$(mktemp -d "build/dalga44/$kip.XXXXXX")
printf 'Dalga 44 donanım raporu günlükleri %s\n' "$kok"
tur() (
    d=$1
    w="$kok/$d"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    if [[ "$kip" == cift ]]; then
        python3 tests/drivers/disk/dalga44_cift_disk.py "$w"
        exit 0
    fi
    python3 tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "build/$d"
    if [[ "$kip" == usb ]]; then
        python3 tests/drivers/uart/dalga44_usb_qemu.py "$w" "$w/masaustu.elf"
        exit 0
    fi
    if [[ "$kip" == pci ]]; then
        for bicim in yok tek tum; do
            sonuc="$w/$bicim"
            mkdir -p "$sonuc"
            cp -a "$w/esp" "$sonuc/"
            cp "$w/k.elf" "$sonuc/"
            python3 tests/drivers/uart/dalga44_pci_qemu.py "$sonuc" "$w/masaustu.elf" "$bicim"
        done
        exit 0
    fi
    python3 tests/drivers/uart/dalga44_donanim_qemu.py "$w" "$w/masaustu.elf"
    mkdir -p "$w/yok"
    cp "$w/k.elf" "$w/yok/k.elf"
    cp -a "$w/esp" "$w/yok/"
    python3 tests/drivers/uart/dalga44_donanim_qemu.py "$w/yok" "$w/masaustu.elf" --negatif
)
tur kemgu &
c_pid=$!
tur codegen &
s_pid=$!
rc=0
wait "$c_pid" || rc=$?
wait "$s_pid" || rc=$?
exit "$rc"
