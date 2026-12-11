#!/usr/bin/env bash
# Ubuntu 24.04 x86_64 koşucuda kullanıcı tarafından bir kez çalıştırılır.
set -euo pipefail

kuru=0
arm=0
llvm=18
kullanici=${SUDO_USER:-${USER:-}}
depo=
adres=https://github.com/msyrt-sys/kemgu.git

hata() {
    printf '%s\n' "$*" >&2
    exit 2
}

while (($#)); do
    case "$1" in
        --kuru) kuru=1; shift ;;
        --arm-tcg) arm=1; shift ;;
        --llvm|--kullanici|--depo|--adres)
            (($# >= 2)) || hata "Seçenek değer gerektiriyor: $1"
            case "$1" in
                --llvm) llvm=$2 ;;
                --kullanici) kullanici=$2 ;;
                --depo) depo=$2 ;;
                --adres) adres=$2 ;;
            esac
            shift 2 ;;
        --yardim|-h|--help)
            printf '%s\n' "Kullanım: kur.sh [--kuru] [--arm-tcg] [--llvm 18] --kullanici AD --depo MUTLAK_YOL [--adres GIT_URL]"
            exit ;;
        *) hata "Bilinmeyen seçenek: $1" ;;
    esac
done

[[ "$llvm" =~ ^[0-9]+$ && "$kullanici" =~ ^[a-zA-Z_][a-zA-Z0-9_.-]*$ && "$kullanici" != root && "$depo" == /* ]] ||
    hata "LLVM ana sürümü, root dışı kullanıcı ve mutlak depo yolu gerekli."

komut() {
    if ((kuru)); then
        printf '%q ' "$@"
        printf '\n'
    else
        "$@"
    fi
}

if ((!kuru)); then
    [[ $EUID == 0 ]] || hata 'Kurulumu sudo ile çağırın.'
    [[ $(uname -m) == x86_64 ]] || hata 'Kurulum x86_64 Ubuntu 24.04 içindir.'
    # shellcheck disable=SC1091
    . /etc/os-release
    [[ ${ID:-} == ubuntu && ${VERSION_ID:-} == 24.04 ]] || hata 'Ubuntu 24.04 gerekli.'
    id "$kullanici" >/dev/null
fi

komut apt-get update
paketler=(git make gcc binutils clang llvm lld "clang-$llvm" "llvm-$llvm" "lld-$llvm"
    qemu-system-x86 qemu-utils ovmf python3 python3-pil dosfstools mtools file openssh-server)
if ((arm)); then
    paketler+=(qemu-system-arm)
fi
komut apt-get install -y "${paketler[@]}"
komut groupadd -f kvm
komut usermod -aG kvm "$kullanici"
if ((kuru)) || [[ ! -d "$depo/.git" ]]; then
    komut runuser -u "$kullanici" -- git clone -- "$adres" "$depo"
fi
printf '%s\n' 'KVM grubu için yeni kullanıcı oturumu açın.'
