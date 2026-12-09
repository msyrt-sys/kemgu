#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1
senaryo=${1:?Dalga 27 kapısı gerekli}

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/d27-$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    case "$senaryo" in
        ext2)
            python3 tests/qemu/surec_elf.py "$w/echo.elf" --derleyici "$derleyici" --kaynak test/kullanici/echo.kem
            python3 tests/drivers/fs/ext2_vfs_kahin.py "$w" ;;
        ikame|islev|zincir)
            python3 tests/qemu/surec_elf.py "$w/echo.elf" --derleyici "$derleyici" --kaynak test/kullanici/echo.kem
            if [ "$senaryo" = zincir ]; then
                python3 tests/qemu/surec_elf.py "$w/kedi.elf" --derleyici "$derleyici" --kaynak test/kullanici/kedi.kem
            fi
            python3 tests/drivers/dalga27_kabuk.py "$w" "$senaryo" ;;
        tcp32) python3 tests/qemu/dalga27_tcp32_kahin.py "$w" ;;
        sohbet)
            python3 tests/qemu/surec_elf.py "$w/sohbet.elf" --derleyici "$derleyici" --kaynak test/kullanici/sohbet.kem
            python3 tests/qemu/dalga27_sohbet_kahin.py "$w" ;;
        istatistik)
            python3 tests/qemu/surec_elf.py "$w/ping.elf" --derleyici "$derleyici" --kaynak test/kullanici/ping.kem
            python3 tests/qemu/dalga27_istatistik_kahin.py "$w" ;;
        acilis-ekran)
            python3 tests/qemu/dalga27_acilis_ekran.py "$w"
            local hata
            hata=$(calisma_ac "build/d27-acilis-hata")
            calisma_izle "$hata"
            python3 - "$hata/kem_os_x86_kabuk.kem" <<'KEM'
from pathlib import Path
import sys
s = Path("test/ornekler/kem_os_x86_kabuk.kem").read_text()
a = 'eşleş uefi_acpi_dok(b)'
assert s.count(a) == 1
s = s.replace(a, 'eşleş dalga27_acpi_hatasi(b)')
s += '\nişlev dalga27_acpi_hatasi(b: UefiBilgi) -> sonuç<mantıksal,metin> { ver hata("ACPI KAPI DENEMESI"); }\n'
Path(sys.argv[1]).write_text(s)
KEM
            UEFI_CALISMA_DIZINI="$hata" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
                UEFI_KAYNAK="$hata/kem_os_x86_kabuk.kem" bash test/bm_x86_uefi_harness.sh
            python3 tests/qemu/dalga27_acilis_ekran.py "$hata" --hata ;;
        *) printf 'Bilinmeyen Dalga 27 kapısı: %s\n' "$senaryo" >&2; exit 2 ;;
    esac
)

calisma_iki_tur "dalga27-$senaryo" "build/dalga27-$senaryo-gunluk" tur build/kemgu build/codegen
