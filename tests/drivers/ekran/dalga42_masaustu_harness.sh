#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 42 senaryosu gerekli}
shift

tur() (
    local derleyici=$1 w ornek yer
    shift
    w=$(calisma_ac "build/dalga42/konuk-$senaryo")
    calisma_izle "$w"
    ornek=$(mktemp "build/dalga42/$senaryo-${derleyici##*/}.XXXXXX.ppm")
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK="${DALGA42_CEKIRDEK_KAYNAK:-test/ornekler/kem_os_x86_kabuk.kem}" bash test/bm_x86_uefi_harness.sh
    if [[ $senaryo == kilavuz ]]; then
        python3 tests/qemu/dalga32_kilavuz_kahin.py "$w" --ornek "$ornek"
        return
    fi
    if [[ $senaryo == ekran-goruntusu ]]; then
        python3 tests/drivers/disk/dalga42_ekran_kahin.py "$w" "$derleyici" --ornek "$ornek" \
            --kaynak "${DALGA42_KAYNAK:-test/kullanici/masaustu.kem}"
        return
    fi
    if [[ $senaryo == saglamlik ]]; then
        yer=$(mktemp "build/dalga42/saglamlik-${derleyici##*/}.XXXXXX.csv")
        python3 tests/qemu/dalga42_saglam_kahin.py "$w" "$derleyici" --ornek "$ornek" \
            --kaynak "${DALGA42_KAYNAK:-test/kullanici/masaustu.kem}" \
            --sure "${DALGA42_SURE:-1800}" --olcum "$yer"
        return
    fi
    python3 tests/qemu/dalga42_masaustu_kahin.py "$w" "$derleyici" --ornek "$ornek" "$@" \
        --kaynak "${DALGA42_KAYNAK:-test/kullanici/masaustu.kem}" --senaryo "$senaryo"
)

mkdir -p build/dalga42
if [[ ${1:-} == --profil ]]; then
    kip=${2:?Ölçüm kipi gerekli}
    shift 2
    if (( $# == 1 )); then
        tur "$1" --profil "$kip"
    else
        calisma_iki_tur "dalga43-profil-$kip" "build/dalga42/$senaryo-gunluk" \
            tur build/kemgu build/codegen --profil "$kip"
    fi
    exit
fi
if (( $# == 1 )); then
    tur "$1"
else
    calisma_iki_tur "dalga42-$senaryo" "build/dalga42/$senaryo-gunluk" tur build/kemgu build/codegen
fi
