#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/fs:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga51
dizin=$(calisma_ac build/dalga51/yuva)
kip=${1:-yuva}
printf 'Dalga 51 yuva ölçüm dizini %s\n' "$dizin"

tur() (
    local derleyici=$1 w="$dizin/${1##*/}"
    mkdir -p "$w"
    UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    case "$kip" in
        yuva) python3 -B tests/qemu/dalga51_yuva.py "$w" ;;
        sure) python3 -B tests/qemu/dalga51_yuva.py "$w" --sure 3 ;;
        guncel) python3 -B tests/qemu/dalga51_guncel.py "$w" "$derleyici" ;;
        grafik) python3 -B tests/qemu/dalga51_guncel.py "$w" "$derleyici" --grafik ;;
        acpi) python3 -B tests/qemu/dalga51_acpi.py "$w" ;;
        guc-ayari)
            python3 -B tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "$derleyici"
            python3 -B tests/qemu/dalga51_guc_ayari.py "$w"
            ;;
        cpu|cubuk)
            python3 -B tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "$derleyici"
            python3 -B tests/qemu/surec_elf.py "$w/yuk.elf" --kaynak tests/qemu/dalga51_yuk.kem --derleyici "$derleyici"
            if [[ "$kip" == cubuk ]]; then
                python3 -B tests/qemu/dalga51_cekirdek.py "$w" --grafik
            else
                python3 -B tests/qemu/dalga51_cekirdek.py "$w"
            fi
            ;;
        kare)
            python3 -B - "$w" <<'PY'
from pathlib import Path
from sys import argv
from dalga43_profil import olcum_kaynagi
olcum_kaynagi(Path("test/kullanici/masaustu.kem"), Path(argv[1]))
PY
            python3 -B tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak "$w/masaustu.kem" --derleyici "$derleyici"
            python3 -B tests/qemu/surec_elf.py "$w/yuk.elf" --kaynak tests/qemu/dalga51_yuk.kem --derleyici "$derleyici"
            python3 -B tests/qemu/dalga51_kare.py "$w"
            ;;
        bos|tik)
            python3 -B tests/qemu/surec_elf.py "$w/masaustu.elf" --kaynak test/kullanici/masaustu.kem --derleyici "$derleyici"
            if [[ "$kip" == tik ]]; then
                python3 -B tests/qemu/dalga51_bos.py "$w/ps2" "$w" "$w/masaustu.elf" --sure 15 --tik seyrek
            else
                python3 -B tests/qemu/dalga51_bos.py "$w/ps2" "$w" "$w/masaustu.elf"
            fi
            ;;
        *) return 2 ;;
    esac
)

calisma_iki_tur dalga51-yuva "$dizin/tur" tur build/kemgu build/codegen
