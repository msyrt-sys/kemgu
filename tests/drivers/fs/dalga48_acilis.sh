#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga48
olcum_koku=$(calisma_ac build/dalga48/erken)
printf 'Erken günlük ölçüm dizini %s\n' "$olcum_koku"

tur() (
    local derleyici=$1 w kaynak=test/ornekler/kem_os_x86_kabuk.kem
    w="$olcum_koku/${derleyici##*/}"
    mkdir -p "$w"
    if [[ ${DALGA48_ERKEN_YOK:-0} == 1 ]]; then
        python3 - "$kaynak" "$w/kem_os_x86_kabuk.kem" <<'PY'
from pathlib import Path
import sys

kaynak, hedef = map(Path, sys.argv[1:])
metin = kaynak.read_text(encoding="utf-8")
yer = "kd_log_goruntu(KD_ESP_ASAMA_SINIRI+1,kd_erken_gunluk_adresi())"
assert metin.count(yer) == 1
hedef.write_text(metin.replace(yer, "kd_log_goruntu(KD_ESP_ASAMA_SINIRI+1,0)"), encoding="utf-8")
PY
        kaynak="$w/kem_os_x86_kabuk.kem"
    fi
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_KAYNAK="$kaynak" \
        UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga48_erken.py "$w"
)

calisma_iki_tur dalga48-erken "$olcum_koku/tur" tur build/kemgu build/codegen
