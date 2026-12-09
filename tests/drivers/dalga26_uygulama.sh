#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source test/calisma_dizini.sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tests/qemu:tools

uygulama=$1
case "$uygulama" in
    dosyalar|hesap|saat|ping) elfler=("$uygulama") ;;
    paket) elfler=(paket sunucu hesapla) ;;
    gecmis) elfler=() ;;
    *) exit 2 ;;
esac

tur() (
    local derleyici=$1 w ad kaynak
    w=$(calisma_ac "build/d26-$uygulama")
    calisma_izle "$w"
    mkdir -p "$w/kullanici"
    UEFI_CALISMA_DIZINI="$w" UEFI_DERLEYICI="$derleyici" UEFI_YALNIZ_DERLE=1 \
        UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
    for ad in "${elfler[@]}"; do
        kaynak="test/kullanici/$ad.kem"
        if [ "$ad" = "$uygulama" ] && [ -n "${DALGA26_UYGULAMA_KAYNAK:-}" ]; then
            kaynak=$DALGA26_UYGULAMA_KAYNAK
        fi
        python3 tests/qemu/surec_elf.py "$w/kullanici/$ad.elf" \
            --kaynak "$kaynak" --derleyici "$derleyici"
    done
    KEMGU_DALGA26_UYGULAMA="$uygulama" python3 tests/qemu/dalga26_uygulama.py "$w"
)

calisma_iki_tur "$uygulama" "build/d26-$uygulama-gunluk" tur build/kemgu build/codegen
