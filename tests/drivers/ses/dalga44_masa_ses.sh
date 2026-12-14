#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/masa-ses.XXXXXX)
printf 'Dalga 44 masaüstü sesi günlükleri %s\n' "$kok"
for d in kemgu codegen; do
    hedef="$kok/$d"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$hedef" \
        UEFI_DERLEYICI="build/$d" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    python3 tests/qemu/surec_elf.py "$hedef/masaustu.elf" \
        --kaynak test/kullanici/masaustu.kem --derleyici "build/$d"
    python3 tests/drivers/ses/dalga44_masa_ses_qemu.py "$hedef" "$hedef/masaustu.elf" "$hedef/ornek.ppm"
done
