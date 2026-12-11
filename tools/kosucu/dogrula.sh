#!/usr/bin/env bash
# Koşucunun varsayılan araç zincirini ve gerçek bir KVM kapısını ölçer.
set -euo pipefail

kuru=0
llvm=18
depo=$(cd "$(dirname "$0")/../.." && pwd)
hata() {
    printf '%s\n' "$*" >&2
    exit 2
}

while (($#)); do
    case "$1" in
        --kuru) kuru=1; shift ;;
        --llvm|--depo)
            (($# >= 2)) || hata "Seçenek değer gerektiriyor: $1"
            if [[ $1 == --llvm ]]; then llvm=$2; else depo=$2; fi
            shift 2 ;;
        --yardim|-h|--help)
            printf '%s\n' 'Kullanım: dogrula.sh [--kuru] [--llvm 18] [--depo MUTLAK_YOL]'
            exit ;;
        *) hata "Bilinmeyen seçenek: $1" ;;
    esac
done
[[ "$llvm" =~ ^[0-9]+$ && "$depo" == /* ]] || hata 'LLVM ana sürümü ve mutlak depo yolu gerekli.'

if ((kuru)); then
    printf '%s\n' 'uname -m' 'test -r /dev/kvm' 'test -w /dev/kvm' \
        'clang --version' 'llvm-config --version' 'ld.lld --version' 'qemu-system-x86_64 --version'
    printf 'Beklenen LLVM ana sürümü: %s\n' "$llvm"
    printf 'cd %q\n' "$depo"
    printf '%s\n' 'python3 tools/kosucu/bellek.py --olc' \
        'python3 tests/qemu/hizlandirici.py --sec x86_64' \
        'make calistir_bm_x86_nvme KEMGU_QEMU_KAYIT_DIZINI=<gecici-dizin>' \
        'KVM günlüğünü denetle: calistir_bm_x86_nvme.tsv'
    exit
fi

[[ $(uname -m) == x86_64 ]] || hata 'x86_64 konak gerekli.'
[[ -r /dev/kvm && -w /dev/kvm ]] || hata '/dev/kvm için okuma ve yazma erişimi gerekli.'
clang_surum=$(clang --version)
llvm_surum=$(llvm-config --version)
lld_surum=$(ld.lld --version)
[[ "$clang_surum" == *"clang version $llvm."* && "$llvm_surum" == "$llvm."* &&
   "$lld_surum" == *"LLD $llvm."* ]] || hata "clang, llvm-config ve ld.lld ana sürümü $llvm olmalı."
printf '%s\n' "${clang_surum%%$'\n'*}" "$llvm_surum" "$lld_surum"
qemu-system-x86_64 --version
cd "$depo"
python3 tools/kosucu/bellek.py --olc
[[ $(python3 tests/qemu/hizlandirici.py --sec x86_64) == kvm ]] || hata 'x86 KVM seçilemedi.'
gunluk=$(mktemp -d)
trap 'rm -rf -- "$gunluk"' EXIT
make calistir_bm_x86_nvme KEMGU_QEMU_KAYIT_DIZINI="$gunluk"
awk -F '\t' '$1 != "x86_64" || $2 != "kvm" { hata=1 } END { exit (NR == 0 || hata) }' \
    "$gunluk/calistir_bm_x86_nvme.tsv"
printf '%s\n' 'Koşucu doğrulandı: NVMe kapısı KVM ile geçti.'
