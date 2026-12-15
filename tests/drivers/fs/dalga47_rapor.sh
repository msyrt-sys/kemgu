#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/dalga47/rapor)
    calisma_izle "$w"
    local kaynak=test/ornekler/kem_os_x86_kabuk.kem
    local -a senaryo=()
    if [[ ${DALGA47_ASILI:-0} == 1 ]]; then
        python3 - "$kaynak" "$w/kem_os_x86_kabuk.kem" <<'PY_ASILI'
from pathlib import Path
import sys
kaynak, hedef = map(Path, sys.argv[1:])
metin = kaynak.read_text(encoding="utf-8")
yer = '    ks_ses_kesfet();'
assert metin.count(yer) == 1
hedef.write_text(metin.replace(yer, '    iken doğru { kem_bekle_us(1000); }\n' + yer), encoding="utf-8")
PY_ASILI
        kaynak="$w/kem_os_x86_kabuk.kem"
        senaryo=(asili)
    fi
    UEFI_SMP_DENEY=saglamlik UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK="$kaynak" \
        UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga47_rapor.py "$w" "${senaryo[@]}"
)

mkdir -p build/dalga47
calisma_iki_tur dalga47-rapor build/dalga47/rapor-gunluk tur build/kemgu build/codegen
