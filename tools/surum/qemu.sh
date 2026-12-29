#!/bin/sh
set -eu
kullanim() {
    echo "Kullanım: ./qemu.sh aarch64 | x86_64" >&2
    exit 2
}

gerekli() {
    command -v "$1" >/dev/null 2>&1 || {
        echo "$1 bulunamadı, Ubuntu'da $2 paketini kurun." >&2
        exit 1
    }
}

dizine_gec() {
    unset CDPATH
    betik=$(realpath -- "$0")
    cd -P -- "${betik%/*}"
}

[ "$#" -eq 1 ] || kullanim
case "$1" in
  aarch64|arm64)
    gerekli qemu-system-aarch64 qemu-system-arm
    dizine_gec
    exec qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
      -m 512M -display none -monitor none -serial stdio -no-reboot -nic none \
      -kernel arm/kem_os.img -global virtio-mmio.force-legacy=false \
      -drive file=arm/veri.img,format=raw,if=none,id=d0,snapshot=on \
      -device virtio-blk-device,drive=d0 ;;
  x86_64)
    gerekli qemu-system-x86_64 qemu-system-x86
    if [ ! -r /usr/share/OVMF/OVMF_CODE_4M.fd ] || [ ! -r /usr/share/OVMF/OVMF_VARS_4M.fd ]; then
        echo "OVMF bulunamadı, Ubuntu'da ovmf paketini kurun." >&2
        exit 1
    fi
    dizine_gec
    exec qemu-system-x86_64 -accel tcg -M q35 -m 512M -vga std \
      -display none -monitor none -serial stdio -no-reboot -nic none \
      -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
      -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
      -device qemu-xhci,id=x -drive file=kem_os_usb.img,format=raw,if=none,id=u,snapshot=on \
      -device usb-storage,bus=x.0,drive=u,bootindex=1 ;;
  *) kullanim ;;
esac
