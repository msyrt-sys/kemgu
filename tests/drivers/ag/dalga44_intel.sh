#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/ag:tests/drivers/disk:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
model=${1:?Intel NIC modeli gerekli}
kok=$(mktemp -d "build/dalga44/$model.XXXXXX")
printf 'Dalga 44 %s günlükleri %s\n' "$model" "$kok"
tur() (
    d=$1
    w="$kok/$d-var"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    for program in indir ssh; do
        python3 tests/qemu/surec_elf.py "$w/$program.elf" --kaynak "test/kullanici/$program.kem" --derleyici "build/$d"
    done
    python3 tests/drivers/ag/dalga44_intel_qemu.py "$w" "$model"
    negatif="$kok/$d-yok"
    mkdir "$negatif"
    cp -r "$w/esp" "$negatif/"
    cp "$w/"{k,indir,ssh}.elf "$negatif/"
    python3 tests/drivers/ag/dalga44_intel_qemu.py "$negatif" "$model" --negatif
)
tur kemgu &
kemgu_pid=$!
tur codegen &
codegen_pid=$!
sonuc=0
wait "$kemgu_pid" || sonuc=$?
wait "$codegen_pid" || sonuc=$?
exit "$sonuc"
