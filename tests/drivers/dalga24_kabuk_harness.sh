#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh

senaryo=$1
case "$senaryo" in
    tcp_coklu) kahin=tests/drivers/ag/tcp_coklu.py ;;
    dhcp_kira) kahin=tests/drivers/ag/dhcp_kira.py ;;
    http_kalici) kahin=tests/drivers/ag/http_kalici.py ;;
    rota_qmp) kahin=tests/drivers/ag/rota_qmp.py ;;
    fsck_qmp) kahin=tests/drivers/fs/fsck_qmp.py ;;
    seri_qmp) kahin=tests/drivers/usb/seri_qmp.py ;;
    ps_qmp) kahin=tests/drivers/uygulama/ps_qmp.py ;;
    *) exit 2 ;;
esac

tur() (
    local derleyici=$1 w
    w=$(calisma_ac "build/$senaryo")
    calisma_izle "$w"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        bash test/bm_x86_uefi_harness.sh
    case "$senaryo" in
        tcp_coklu)
            # Slirp eş adresiyle koşuma ait konuk kaynağını üret.
            sed 's/@ES_ADRESI@/10.0.2.2/' tests/drivers/ag/tcp_coklu_konuk.kem.in > "$w/tcpcoklu.kem"
            python3 tests/qemu/surec_elf.py "$w/tcpcoklu.elf" \
                --kaynak "$w/tcpcoklu.kem" --derleyici "$derleyici" ;;
        http_kalici)
            python3 tests/qemu/surec_elf.py "$w/sunucu.elf" \
                --kaynak "${DALGA24_HTTP_KAYNAK:-test/kullanici/sunucu.kem}" --derleyici "$derleyici" ;;
        rota_qmp)
            python3 tests/qemu/surec_elf.py "$w/ping.elf" \
                --kaynak test/kullanici/ping.kem --derleyici "$derleyici" ;;
        ps_qmp)
            python3 tests/qemu/surec_elf.py "$w/hesap.elf" \
                --kaynak test/kullanici/hesap.kem --derleyici "$derleyici"
            python3 tests/qemu/surec_elf.py "$w/surecden.elf" \
                --kaynak test/kullanici/surecden.kem --derleyici "$derleyici" ;;
    esac
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/qemu \
        python3 "${DALGA24_KABUK_KAHIN:-$kahin}" "$w"
)

calisma_iki_tur "$senaryo" "build/$senaryo-gunluk" tur build/kemgu build/codegen
