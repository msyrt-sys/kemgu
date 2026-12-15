#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

tur() (
    local derleyici=$1 w olcum ornek
    local -a sinirlar=()
    w=$(calisma_ac "build/dalga43/yuk")
    calisma_izle "$w"
    olcum=$(mktemp "build/dalga43/yuk-${derleyici##*/}.XXXXXX.csv")
    ornek="${olcum%.csv}.ppm"
    printf 'Ölçüm dosyası %s\n' "$olcum"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK="${DALGA43_CEKIRDEK_KAYNAK:-test/ornekler/kem_os_x86_kabuk.kem}" bash test/bm_x86_uefi_harness.sh
    if [[ -n ${DALGA43_MASA_SINIR:-} ]]; then sinirlar+=(--masa-sinir "$DALGA43_MASA_SINIR"); fi
    if [[ -n ${DALGA43_OLAY_SINIR:-} ]]; then sinirlar+=(--olay-sinir "$DALGA43_OLAY_SINIR"); fi
    if [[ ${DALGA46_BOLGE:-0} == 1 ]]; then sinirlar+=(--kabuk-bolge); fi
    if [[ -n ${DALGA46_EN_AZ_YUK:-} ]]; then sinirlar+=(--en-az-yuk "$DALGA46_EN_AZ_YUK"); fi
    if [[ -n ${DALGA46_BLOK_SINIR:-} ]]; then sinirlar+=(--blok-sinir "$DALGA46_BLOK_SINIR"); fi
    if [[ -n ${DALGA46_CEKIRDEK_SINIR:-} ]]; then sinirlar+=(--cekirdek-sinir "$DALGA46_CEKIRDEK_SINIR"); fi
    python3 tests/qemu/dalga43_yuk.py "$w" "$derleyici" --sure "${DALGA43_SURE:-14400}" \
        --aralik "${DALGA43_ARALIK:-300}" --durak "${DALGA43_DURAK:-30}" --olcum "$olcum" --ornek "$ornek" \
        --kaynak "${DALGA43_KAYNAK:-test/kullanici/masaustu.kem}" "${sinirlar[@]}"
)

mkdir -p build/dalga43
if (( $# == 1 )); then
    tur "$1"
else
    calisma_iki_tur dalga43-yuk build/dalga43/gunluk tur build/kemgu build/codegen
fi
