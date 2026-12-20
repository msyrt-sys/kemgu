#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1
secim=${1:-rapor}
case "$secim" in
    rapor|nvme|saglik|saat|guc|karart) ;;
    *) exit 2 ;;
esac

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/dalga47/$secim")
    calisma_izle "$w"
    local kaynak=test/ornekler/kem_os_x86_kabuk.kem
    local -a senaryo=()
    if [[ $secim == rapor && ( ${DALGA47_ASILI:-0} == 1 || ${DALGA47_HDA_YANITSIZ:-0} == 1 ) ]]; then
        local durum=asili
        if [[ ${DALGA47_HDA_YANITSIZ:-0} == 1 ]]; then durum=hda-yanitsiz; fi
        python3 - "$kaynak" "$w/kem_os_x86_kabuk.kem" "$durum" <<'PY'
from pathlib import Path
import sys
kaynak, hedef = map(Path, sys.argv[1:3])
metin = kaynak.read_text(encoding="utf-8")
if sys.argv[3] == "asili":
    yer = '    ks_ses_kesfet(ses_raporu,sol_rapor veya hda_biti!=0);'
    yeni = '    iken doğru { kem_bekle_us(1000); }\n' + yer
else:
    yer = 'iken (kem_mmio_oku32(bar+8)&1)!=durum {'
    yeni = 'iken doğru {'
assert metin.count(yer) == 1
hedef.write_text(metin.replace(yer, yeni), encoding="utf-8")
PY
        kaynak="$w/kem_os_x86_kabuk.kem"
        senaryo=("$durum")
    fi
    UEFI_SMP_DENEY=saglamlik UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK="$kaynak" \
        UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    if [[ $secim == rapor ]]; then
        python3 -B tests/qemu/dalga47_rapor.py "$w" "${senaryo[@]}"
    else
        python3 -B "tests/qemu/dalga47_$secim.py" "$w" "$derleyici"
    fi
)

mkdir -p build/dalga47
calisma_iki_tur "dalga47-$secim" "build/dalga47/$secim-gunluk" tur build/kemgu build/codegen
