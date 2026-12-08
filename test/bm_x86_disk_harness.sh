#!/usr/bin/env bash
# C ve self-host için ayrı çekirdek. Kâhin her bağımsız koşumda diskleri yeniden üretir.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v qemu-system-x86_64 >/dev/null || ! command -v fsck.fat >/dev/null || [ ! -f /usr/share/OVMF/OVMF_CODE_4M.fd ]; then
 echo "ATLANDI (QEMU, OVMF veya fsck.fat yok)"
 exit 0
fi
source test/calisma_dizini.sh
tur() (
    local c=$1 W
    if [[ -n "${DALGA12_CALISMA_DIZINI:-}" ]]; then
        W=$DALGA12_CALISMA_DIZINI
    else
        W=$(calisma_ac build/disk)
        calisma_izle "$W"
    fi
    echo "DALGA12 DERLEYICI $c"
    UEFI_CALISMA_DIZINI="$W" UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        UEFI_DERLEYICI="$c" bash test/bm_x86_uefi_harness.sh
    DALGA12_YAZ=1 DALGA12_COK_USB="${DALGA12_COK_USB:-1}" DALGA12_KESINTI="${DALGA12_KESINTI:-1}" \
        DALGA12_TEKRAR="${DALGA12_TEKRAR:-1}" python3 tests/qemu/dalga12_kahin.py "$W"
    if [[ "${DALGA23_GUC_KES:-1}" == 1 ]]; then
        python3 tests/qemu/surec_elf.py "$W/guckes.elf" --kaynak tests/drivers/fs/guckes_konuk.kem --derleyici "$c"
        python3 tests/drivers/fs/guckes_kahin.py "$W"
    fi
    if [[ "${DALGA23_BUYUK_DISK:-1}" == 1 ]]; then
        python3 tests/qemu/surec_elf.py "$W/buyuk.elf" --kaynak tests/drivers/fs/buyuk_disk_konuk.kem --derleyici "$c"
        python3 tests/drivers/fs/buyuk_disk_kahin.py "$W"
    fi
)
derleyiciler=(${DALGA12_DERLEYICILER:-build/kemgu build/codegen})
if [[ -z ${DALGA12_CALISMA_DIZINI:-} && ${#derleyiciler[@]} == 2 && ${DALGA12_PARALEL:-1} == 1 ]] && calisma_iki_tur_sigar; then
    calisma_iki_tur DISK build/disk_gunluk tur "${derleyiciler[@]}"
    exit $?
fi
for derleyici in "${derleyiciler[@]}"; do
    tur "$derleyici"
done
