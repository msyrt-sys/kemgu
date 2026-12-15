#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/ag:tests/drivers/disk:tests/drivers/ses:tools
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:-esp_gunluk}
case "$senaryo" in
    esp_gunluk|udp_gunluk|log_duzey|gunluk_uygulama|kur_onay|m900_kurulu|kara_liste|acilis_menu) ;;
    *) exit 2 ;;
esac

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/dalga46/esp)
    calisma_izle "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
      UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B "tests/qemu/dalga46_${senaryo}.py" "$w" "$derleyici"
)
mkdir -p build/dalga46
calisma_iki_tur "dalga46-$senaryo" "build/dalga46/$senaryo-gunluk" tur build/kemgu build/codegen
