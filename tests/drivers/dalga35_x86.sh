#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/fs:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 35 kâhini gerekli}
shift
case "$senaryo" in
    dns|lfn|tab|zip) programlar=() ;;
    izle) programlar=(izleyaz) ;;
    is) programlar=(isden35) ;;
    bag) programlar=(echo) ;;
    bul) programlar=(sort) ;;
    gezgin) programlar=(dosyalar duzenle goster) ;;
    resim) programlar=(goster) ;;
    duzenle) programlar=(duzenle) ;;
    http) programlar=(indir sunucu) ;;
    *) echo "Bilinmeyen Dalga 35 kâhini: $senaryo" >&2; exit 2 ;;
esac

tur() (
    local derleyici=$1 w program kaynak
    shift
    w=$(calisma_ac "build/d35-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    for program in "${programlar[@]}"; do
        kaynak="test/kullanici/$program.kem"
        if [[ $program == izleyaz ]]; then kaynak=tests/qemu/dalga35_izle_konuk.kem; fi
        if [[ $program == isden35 ]]; then kaynak=tests/qemu/dalga35_is_konuk.kem; fi
        python3 tests/qemu/surec_elf.py "$w/$program.elf" \
            --kaynak "$kaynak" --derleyici "$derleyici"
    done
    python3 "tests/qemu/dalga35_${senaryo}_kahin.py" "$w" "$@"
)

calisma_iki_tur "dalga35-$senaryo" "build/d35-$senaryo-gunluk" tur build/kemgu build/codegen "$@"
