#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools${PYTHONPATH:+:$PYTHONPATH}
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 34 kapısı gerekli}
case "$senaryo" in
    gzip) programlar=(indir) ;;
    sunucu-gzip) programlar=(sunucu) ;;
    aralik) programlar=(indir sunucu) ;;
    gif|jpeg) programlar=(goster) ;;
    metin) programlar=(tee herbiri echo sort uniq) ;;
    degistir) programlar=(degistir) ;;
    alanla) programlar=(alanla) ;;
    iz) programlar=(izden) ;;
    gunluk) programlar=(echo) ;;
    izleme) programlar=(masaustu sunucu izlemeyuk) ;;
    tablo) programlar=(tablo) ;;
    kelime) programlar=(kelime_avi) ;;
    png) programlar=(resim) ;;
    gruplar) programlar=(degistir) ;;
    tablo_grafik) programlar=(tablo) ;;
    jpeg_ilerleme) programlar=(goster) ;;
    *) echo "Bilinmeyen Dalga 34 kapısı: $senaryo" >&2; exit 2 ;;
esac

tur() (
    local derleyici=$1 w program
    w=$(calisma_ac "build/d34-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    for program in "${programlar[@]}"; do
        python3 tests/qemu/surec_elf.py "$w/$program.elf" \
            --kaynak "test/kullanici/$program.kem" --derleyici "$derleyici"
    done
    case "$senaryo" in
        gif|jpeg) python3 tests/qemu/dalga34_resim_kahin.py "$w" "$senaryo" ;;
        metin) python3 tests/qemu/dalga34_metin_kahin.py "$w" ;;
        degistir|alanla|gruplar) python3 tests/qemu/dalga34_ifade_kahin.py "$w" "$senaryo" ;;
        iz|gunluk|izleme|tablo|kelime|png|tablo_grafik|jpeg_ilerleme) python3 "tests/qemu/dalga34_${senaryo}_kahin.py" "$w" ;;
        *) python3 tests/qemu/ag_http_kahin.py "$w" "$senaryo" ;;
    esac
)

calisma_iki_tur "dalga34-$senaryo" "build/d34-$senaryo-gunluk" tur build/kemgu build/codegen
