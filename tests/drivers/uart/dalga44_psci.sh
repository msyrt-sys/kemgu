#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build/dalga44
kok=$(mktemp -d build/dalga44/psci.XXXXXX)
printf 'Dalga 44 ARM PSCI günlükleri %s\n' "$kok"
python3 -B - "$kok/psci-yok.kem" <<'PY'
from pathlib import Path
import sys

kod = Path("build/kem_os_comb.kem").read_text(encoding="utf-8")
eski = "kas_psci_yontem(kdtb_adres())"
assert kod.count(eski) == 1
Path(sys.argv[1]).write_text(kod.replace(eski, "kas_psci_yontem(0)"), encoding="utf-8")
PY
for d in kemgu codegen; do
    python3 -B tests/drivers/uart/dalga44_psci_qemu.py "$kok/$d" "build/$d"
    python3 -B tests/drivers/uart/dalga44_psci_qemu.py "$kok/$d-yok" "build/$d" \
        --kaynak "$kok/psci-yok.kem" --psci-yok
done
