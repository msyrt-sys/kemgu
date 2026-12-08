#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONDONTWRITEBYTECODE=1

senaryo=${1:?Dalga 25 kapısı gerekli}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/dalga25-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    case "$senaryo" in
        fat)
            python3 tests/qemu/surec_elf.py "$w/buyuk.elf" --derleyici "$derleyici" \
                --kaynak tests/drivers/fs/buyuk_disk_konuk.kem
            python3 tests/drivers/fs/buyuk_disk_kahin.py "$w" --yalniz-usb --zincir-kapisi ;;
        gecikme)
            python3 tests/drivers/fs/kabuk_gecikme.py "$w" ;;
        yol|tasi)
            python3 tests/drivers/fs/dalga25_dosya.py "$w" "$senaryo" ;;
        saat)
            python3 tests/qemu/surec_elf.py "$w/echo.elf" --derleyici "$derleyici" \
                --kaynak test/kullanici/echo.kem
            python3 tests/drivers/fs/dalga25_dosya.py "$w" "$senaryo" ;;
        hub)
            python3 tests/qemu/surec_elf.py "$w/kullanici/dosyalar.elf" --derleyici "$derleyici" \
                --kaynak test/kullanici/dosyalar.kem
            python3 tests/qemu/usb_hub_kahin.py "$w" --derinlik 2 ;;
        gecmis|klavye|ekran|takma)
            python3 tests/drivers/ekran/dalga25_ekran.py "$w" "$senaryo" ;;
        renk)
            python3 tests/qemu/surec_elf.py "$w/duzenle.elf" --derleyici "$derleyici" \
                --kaynak test/kullanici/duzenle.kem
            python3 tests/drivers/ekran/dalga25_ekran.py "$w" "$senaryo" ;;
        dns)
            python3 tests/qemu/ag_dns_kahin.py "$w" ;;
        http)
            python3 tests/qemu/surec_elf.py "$w/sunucu.elf" --derleyici "$derleyici" \
                --kaynak test/kullanici/sunucu.kem
            PYTHONPATH=tests/qemu python3 -c 'from pathlib import Path; from ag_http_kahin import sunucu_kos; import sys; sunucu_kos(Path(sys.argv[1]).resolve())' "$w" ;;
        *)
            printf 'Bilinmeyen Dalga 25 kapısı: %s\n' "$senaryo" >&2
            exit 2 ;;
    esac
)

calisma_iki_tur "dalga25-$senaryo" "build/dalga25-$senaryo-gunluk" tur build/kemgu build/codegen
