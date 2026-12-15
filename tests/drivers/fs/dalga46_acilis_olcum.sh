#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga46
w=$(calisma_ac build/dalga46/acilis-olcum)
calisma_izle "$w"
p=test/ornekler/kem_os_x86_kabuk.kem
python3 -B - "$p" "$w/kem_os_x86_kabuk.kem" <<'PY'
from pathlib import Path
import sys

s = Path(sys.argv[1]).read_text(encoding='utf-8')
once = '    kd_acilis_asama_esp(d,14);\n'
assert s.count(once)==1
ek = '    kap_damga("d46_once");\n'+once+'    kap_damga("d46_son");\n'
Path(sys.argv[2]).write_text(s.replace(once,ek),encoding='utf-8')
PY
# Sıralı çiftler iki QEMU örneğinin açılış zamanlamasının çakışmasını önler.
for d in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK="$w/kem_os_x86_kabuk.kem" \
      UEFI_CALISMA_DIZINI="$w/$d" UEFI_DERLEYICI="build/$d" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga46_acilis_olcum.py "$w/$d" "$@"
done
