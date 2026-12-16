#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tests/drivers/disk:tests/drivers/ag:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga48
olcum_koku=$(calisma_ac build/dalga48/bekci)
printf 'Sürücü bekçisi ölçüm dizini %s\n' "$olcum_koku"

tur() (
    local derleyici=$1 w kip
    w="$olcum_koku/${derleyici##*/}"
    mkdir -p "$w"
    for kip in normal suskun; do
        if [[ ${DALGA48_BEKCI_MUTASYON:-0} == 1 && $kip == normal ]]; then continue; fi
        local -a secim=(UEFI_DERLEYICI="$derleyici")
        mkdir -p "$w/$kip"
        if [[ $kip == suskun ]]; then
            local vekil="$w/$kip/derleyici.sh"
            cat > "$vekil" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
python3 -B tests/qemu/dalga48_bekci.py --mutasyon "${@: -1}" "${DALGA48_BEKCI_MUTASYON:-0}"
exec "$DALGA48_BEKCI_DERLEYICI" "$@"
SH
            chmod +x "$vekil"
            secim=(UEFI_DERLEYICI="$vekil" DALGA48_BEKCI_DERLEYICI="$derleyici" KEMGU_CEKIRDEK_ONBELLEK=0)
        fi
        env "${secim[@]}" UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$w/$kip" \
            UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
        python3 -B tests/qemu/dalga48_bekci.py "$w/$kip" "$kip"
    done
)

calisma_iki_tur dalga48-bekci "$olcum_koku/tur" tur build/kemgu build/codegen
