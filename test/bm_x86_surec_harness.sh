#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source test/calisma_dizini.sh
source test/kullanici_onbellek.sh
# Kâhinin kendi derlediği ELF'ler de aynı önbelleği kullanır.
export KEMGU_ELF_ONBELLEK=${KEMGU_ELF_ONBELLEK:-1}
if [[ -z "${SUREC_USB_CIKTI:-}" ]] && { ! command -v qemu-system-x86_64 >/dev/null || [[ ! -f /usr/share/OVMF/OVMF_CODE_4M.fd ]]; }; then
    echo 'ATLANDI (QEMU veya OVMF yok): bm_x86_surec'
    exit 0
fi
# [D-772] Bir derleyicinin turu: kullanıcı ELF'leri + çekirdek + kâhin. Dizin turun kendisine aittir.
tur() (
    local derleyici=$1 w senaryo
    w=$(mktemp -d build/surec.XXXXXX)
    calisma_izle "$w"
    mkdir -p "$w/kullanici"
    local -a kaynaklar
    surec_kaynaklari
    if [[ -n ${SUREC_ORTAK_TAR:-} ]]; then
        [[ ${kaynaklar[0]} == test/kullanici/merhaba.kem ]]
        tar -xf "$SUREC_ORTAK_TAR" -C "$w"
        kaynaklar=("${kaynaklar[@]:1}")
    fi
    if (( ${#kaynaklar[@]} )); then
        python3 tests/qemu/surec_elf.py "$w/kullanici" --derleyici "$derleyici" --toplu "${kaynaklar[@]}"
    fi
    if [[ " ${SUREC_SENARYO:-} " == *" buyukelf "* ]]; then
        python3 tests/qemu/surec_elf.py "$w/kullanici/eski.elf" --eski \
            --kaynak test/kullanici/merhaba.kem --derleyici "$derleyici"
    fi
    if [[ -z ${SUREC_ORTAK_TAR:-} ]]; then
        surec_cekirdegi "$w" "$derleyici"
    fi
    if [[ -n "${SUREC_USB_CIKTI:-}" ]]; then
        yerel_ayar=()
        if [[ ${SUREC_TANI_IMAJ:-0} == 1 ]]; then yerel_ayar+=(--tani); fi
        python3 tests/qemu/usb14_imaj.py "$w" "$SUREC_USB_CIKTI" "${yerel_ayar[@]}"
        return 0
    fi
    echo "Süreç derleyicisi: $derleyici; ölçüm dizini: $w"
    if [[ -n "${SUREC_KAHIN:-}" ]]; then
        if [[ $SUREC_KAHIN == usb_cikar_tak ]]; then
            # Ortak çekirdek derlemesi ve önbellek kilidi USB geçişi değildir.
            echo "G56 hazırlık ${SECONDS} sn, konuk deneyi başlıyor"
            timeout -k 10s 240s python3 "tests/qemu/$SUREC_KAHIN.py" "$w"
        else
            python3 "tests/qemu/$SUREC_KAHIN.py" "$w"
        fi
        return 0
    fi
    for senaryo in ${SUREC_SENARYO:-matris}; do
        python3 tests/qemu/surec_kahin.py "$w" --ilk "${SUREC_ILK:-1}" --tekrar "${SUREC_TEKRAR:-10}" --senaryo "$senaryo"
        if [[ "$senaryo" == arka ]]; then python3 tests/qemu/is_kahin.py "$w"; fi
    done
    # [D-771] Başarılı turun çalışma dizini silinir (her tam koşum ~25 GB bırakıp diski dolduruyordu);
    # başarısız turda set -e erken çıkar ve dizin teşhis için kalır.
)

tur build/codegen
