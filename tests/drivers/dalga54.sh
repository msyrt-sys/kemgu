#!/usr/bin/env bash
# Yalnız kullanılan kullanıcı programlarını derle. Her turun EFI diski ayrıdır.
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tools
export PYTHONDONTWRITEBYTECODE=1
senaryo=$1
dalga=${2:-54}
tur() (
    local derleyici=$1 w
    w=$(calisma_ac build/d54q)
    calisma_izle "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
    python3 -B "tests/qemu/dalga${dalga}_${senaryo}.py" "$w" "$derleyici"
)
# İki CPU zaten iki TCG yük konuğuna ayrılmışken büyük ön uç
# deneylerini sırayla ölç. Her iki derleyicinin tanısı da zorunlu.
if [[ $dalga == 56 && $senaryo == oz_konuk && ${KEMGU_YUK_TARAMASI:-0} == 1 ]]; then
    tur build/kemgu
    tur build/codegen
else
    calisma_iki_tur "dalga$dalga-$senaryo" "build/d$dalga-$senaryo" tur build/kemgu build/codegen
fi
