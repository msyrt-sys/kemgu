#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
mkdir -p build
kok=$(mktemp -d build/dalga36-intel.XXXXXX)
printf 'Dalga 36 Intel ağ günlükleri %s\n' "$kok"
export PYTHONDONTWRITEBYTECODE=1
arg=()
if [[ ${1:-} = dhcp ]]; then
    arg=(--bag-kopar)
    bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/udp_dns_test.kem
fi
bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/nic_pci_test.kem
for derleyici in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$kok/$derleyici" \
        UEFI_DERLEYICI="build/$derleyici" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$kok/$derleyici/indir.elf" \
        --kaynak test/kullanici/indir.kem --derleyici "build/$derleyici"
    for model in e1000e igb; do
        python3 tests/drivers/ag/dalga36_intel_qemu.py "$kok/$derleyici" "$model" "${arg[@]}"
    done
done
