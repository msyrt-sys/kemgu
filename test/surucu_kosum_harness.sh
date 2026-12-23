#!/usr/bin/env bash
# [D-736] VirtIO host-mock sürücü testleri (tests/drivers/virtio/*_test.kem): denetle + bağla + çalıştır.
# Bağlama da ölçülür: codegen bir yerleşiği eşlemezse `--check` ve `define` kümesi bunu göstermez.
# Ölçüm otomasyon/chatgpt/dogrula.sh'tedir. Atlama yok: denetimden geçmeyen dosya hatadır.
set -u
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
ASGARI=${ASGARI:-9}

kosacak=(tests/drivers/virtio/*_test.kem)
if [ "${#kosacak[@]}" -lt "$ASGARI" ]; then
    echo "🔴 HATA: yalnız ${#kosacak[@]} host-mock test var (asgari $ASGARI) — kapı boşaldı"
    exit 1
fi
bash otomasyon/chatgpt/dogrula.sh "${kosacak[@]}" || exit 1
echo "=== sürücü host-mock koşumu (bağla + çalıştır + stdout): ${#kosacak[@]}/${#kosacak[@]} ==="
