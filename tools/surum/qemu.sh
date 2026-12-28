#!/bin/sh
set -eu
cd -P -- "${0%/*}"
case "${1-}" in
  aarch64|arm64)
    exec qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 \
      -m 512M -display none -monitor none -serial stdio -no-reboot -nic none \
      -kernel arm/kem_os.img -global virtio-mmio.force-legacy=false \
      -drive file=arm/veri.img,format=raw,if=none,id=d0,snapshot=on \
      -device virtio-blk-device,drive=d0 ;;
  x86_64)
    exec qemu-system-x86_64 -accel tcg -M q35 -m 512M -vga std \
      -display none -monitor none -serial stdio -no-reboot -nic none \
      -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
      -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
      -device qemu-xhci,id=x -drive file=kem_os_usb.img,format=raw,if=none,id=u,snapshot=on \
      -device usb-storage,bus=x.0,drive=u,bootindex=1 ;;
  *) echo "Kullanım: ./qemu.sh aarch64 | x86_64" >&2; exit 2 ;;
esac
