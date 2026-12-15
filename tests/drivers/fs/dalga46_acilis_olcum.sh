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
eslesme = [x for x in s.splitlines() if x.startswith('    eşleş kd_esp_gunluk(d)')]
assert len(eslesme)==1
once = eslesme[0]
ek = '    kap_damga("d46_once");\n'+once+'\n    kap_damga("d46_son");'
Path(sys.argv[2]).write_text(s.replace(once,ek),encoding='utf-8')
PY
# Sıralı çiftler iki QEMU örneğinin açılış zamanlamasının çakışmasını önler.
for d in kemgu codegen; do
    UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK="$w/kem_os_x86_kabuk.kem" \
      UEFI_CALISMA_DIZINI="$w/$d" UEFI_DERLEYICI="build/$d" bash test/bm_x86_uefi_harness.sh
    python3 -B tests/qemu/dalga46_acilis_olcum.py "$w/$d" "$@"
done
