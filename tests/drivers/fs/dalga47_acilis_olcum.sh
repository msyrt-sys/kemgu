#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tools
export PYTHONDONTWRITEBYTECODE=1

temel=${1:?aşama işaretleri öncesi Git revizyonu gerekli}
asama=${2:?aşama işaretleri ve bekçi sonrası Git revizyonu gerekli}
shift 2
mkdir -p build/dalga47
w=$(realpath "$(calisma_ac build/dalga47/acilis-olcum)")
kaynak_koku=$PWD
printf 'Açılış ölçüm dizini %s\n' "$w"
for ad in temel asama; do
    mkdir "$w/$ad"
    git archive "${!ad}" | tar -xf - -C "$w/$ad"
    ln -s "$kaynak_koku/build" "$w/$ad/build"
    # Erken C/ASM başlangıç kodu karşılaştırılan Git revizyonundan derlenir.
    make --no-print-directory -C "$w/$ad" BUILD="$w/$ad-nesne" "$w/$ad-nesne/bm_x86_start.o"
done

if [[ ${DALGA48_ACILIS_GECIKTIR:-0} == 1 ]]; then
    python3 - "$w/asama/test/ornekler/kem_os_x86_kabuk.kem" <<'PY'
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding='utf-8')
adim = '   acilis_asama(8);'
assert s.count(adim) == 1
p.write_text(s.replace(adim, adim + '\n   bm_gc_bekle(400000);'), encoding='utf-8')
PY
fi

# Aynı QEMU oturum donanımı ve imaj şekliyle sıralı ve dönüşümlü çiftler.
sonuc=0
for derleyici in kemgu codegen; do
    for ad in temel asama; do
        (
            cd "$w/$ad"
            BM_BASLANGIC_NESNESI="$w/$ad-nesne/bm_x86_start.o" KEMGU_CEKIRDEK_ONBELLEK=0 \
                UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
                UEFI_CALISMA_DIZINI="$w/$ad-$derleyici" UEFI_DERLEYICI="build/$derleyici" \
                bash test/bm_x86_uefi_harness.sh
        )
    done
    python3 -B tests/qemu/dalga47_acilis_olcum.py "$w/temel-$derleyici" \
        "$w/asama-$derleyici" "$w/$derleyici.csv" "$@" || sonuc=1
done
exit "$sonuc"
