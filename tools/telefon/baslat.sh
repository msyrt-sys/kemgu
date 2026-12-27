#!/bin/sh
# KEMGU-OS'u Termux'taki QEMU'da açar. Ağdan bir şey indirmez, bu dizinin dışına yazmaz.
set -eu
cd "$(dirname "$0")"

case "${1:-metin}" in
    metin) ekran="-nographic" ;;
    masaustu) ekran="-device ramfb -device virtio-tablet-device -device virtio-keyboard-device
        -display vnc=127.0.0.1:1 -k tr -serial mon:stdio" ;;
    *) echo "Kullanım: sh baslat.sh [masaustu]" >&2; exit 2 ;;
esac
if ! command -v qemu-system-aarch64 >/dev/null; then
    echo "QEMU yok. Termux'ta kur: pkg install qemu-system-aarch64-headless" >&2
    exit 1
fi
if ! sha256sum -c SHA256SUMS >/dev/null; then
    echo "Paket eksik ya da bozuk. Yeniden aç." >&2
    exit 1
fi
# Dosyaların kemgu.qcow2 içinde kalır. Yeni paketi aynı dizine açmak onu değiştirmez.
if [ ! -e kemgu.qcow2 ]; then
    cp ilk-disk.qcow2 kemgu.qcow2.yeni
    mv kemgu.qcow2.yeni kemgu.qcow2
fi

echo "KEMGU-OS $(cat SURUM)"
if [ "${1:-metin}" = masaustu ]; then
    echo "kemgu> gelince: baslat masaustu oturum"
    echo "Sonra VNC görüntüleyicide 127.0.0.1:5901 adresini aç."
fi
echo "Çıkış: kapat"
# $ekran sözcüklerine ayrılsın.
# shellcheck disable=SC2086
exec qemu-system-aarch64 -accel tcg -M virt,gic-version=2 -cpu cortex-a72 -smp 1 -m 128M \
    -kernel kem_os.img.gz -no-reboot -nic none -global virtio-mmio.force-legacy=false \
    -drive file=kemgu.qcow2,format=qcow2,if=none,id=d0 -device virtio-blk-device,drive=d0 $ekran
