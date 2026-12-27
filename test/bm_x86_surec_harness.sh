#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source test/calisma_dizini.sh
if [[ -z "${SUREC_USB_CIKTI:-}" ]] && { ! command -v qemu-system-x86_64 >/dev/null || [[ ! -f /usr/share/OVMF/OVMF_CODE_4M.fd ]]; }; then
    echo 'ATLANDI (QEMU veya OVMF yok)'
    exit 0
fi
# [D-772] Bir derleyicinin turu: kullanıcı ELF'leri + çekirdek + kâhin. Dizin turun kendisine aittir.
tur() (
    local derleyici=$1 w ad kaynak senaryo
    w=$(mktemp -d build/surec.XXXXXX)
    calisma_izle "$w"
    mkdir -p "$w/kullanici"
    local -a kaynaklar=(test/kullanici/*.kem)
    # Belge kâhini kaynak listesini denetler ve kullandığı her ELF’i kendisi derler.
    if [[ ${SUREC_KAHIN:-} == belge15_kahin ]]; then
        kaynaklar=()
    elif [[ ${SUREC_KAHIN:-} == program15_kahin && ${PROGRAM15_TEK:-} == saat ]]; then
        kaynaklar=(test/kullanici/saat.kem)
    fi
    if [[ ${SUREC_SENARYO:-} == fd-yalitim ]]; then
        kaynaklar=(test/kullanici/merhaba.kem test/kullanici/surecden.kem)
    elif [[ ${SUREC_KAHIN:-} == smp_surec_kahin ]]; then
        kaynaklar=(test/kullanici/smpden.kem)
    elif [[ ${SUREC_KAHIN:-} == smp_saglamlik_kahin ]]; then
        kaynaklar=(test/kullanici/hesap.kem)
    elif [[ ${SUREC_KAHIN:-} == smp_paralel_kahin ]]; then
        kaynaklar=(test/kullanici/paralel.kem)
    elif [[ ${SUREC_KAHIN:-} == kaynak_omru_kahin ]]; then
        kaynaklar=(tests/qemu/kaynak_omru.kem)
    fi
    for kaynak in "${kaynaklar[@]}"; do
        ad="${kaynak##*/}"
        python3 tests/qemu/surec_elf.py "$w/kullanici/${ad%.kem}.elf" \
            --kaynak "$kaynak" --derleyici "$derleyici"
    done
    if [[ " ${SUREC_SENARYO:-} " == *" buyukelf "* ]]; then
        python3 tests/qemu/surec_elf.py "$w/kullanici/eski.elf" --eski \
            --kaynak test/kullanici/merhaba.kem --derleyici "$derleyici"
    fi
    UEFI_CALISMA_DIZINI="$w" UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        UEFI_DERLEYICI="$derleyici" bash test/bm_x86_uefi_harness.sh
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
