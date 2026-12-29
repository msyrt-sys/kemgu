#!/usr/bin/env bash
# LFENCE için SSE2 hedef özelliği açık. Konuk yalnız genel yazmaç kullanır.
set -euo pipefail
dizin=$1
derleyici=$2
kaynak=$3
cat runtime/kem_heap.kem runtime/kem_zaman.kem runtime/kem_gorev_cekirdek.kem \
    runtime/kem_virtio_blk.kem runtime/kem_minifs.kem runtime/kem_virtio_net.kem \
    runtime/kem_dtb.kem runtime/kem_dizi_genis.kem \
    runtime/mimari/x86_64/kem_{zaman_hw,gorev_hw,uart,bariyer,platform,pvh,kesif,mmu_hw,ring3_hw,pci_hw,gc_yurut,ekran_bga}.kem \
    "$kaynak" > "$dizin/comb.kem"
source test/cekirdek_onbellek.sh
cekirdek_ir=(clang -target x86_64-unknown-none -ffreestanding -nostdlib -msse2 -mno-implicit-float -O0 -Wno-override-module -ffunction-sections -fdata-sections)
cekirdek_onbellek "$dizin" "$derleyici" linker/bare-metal-x86_64.ld \
    build/bm_x86_start.o build/bm_x86_kesme.o build/bm_x86_gorev.o build/bm_x86_uart.o build/bm_x86_yazdir.o build/bm_x86_panik.o
llvm-objdump -d "$dizin/k.elf" > "$dizin/talimatlar.txt"   # bağlanmış: çağrı hedefleri adıyla okunur
# Dalga 132'den beri çekirdekte kesirli sayı metni işlevleri de var. Konuk onları çağırmaz; öteki hiçbir işlev kayan nokta kullanamaz.
python3 -B - "$dizin/talimatlar.txt" <<'PY'
import re, sys
aile = re.compile(r'kdl_kesirli_metin(_r)?|kdl_metin_kesirli(_gecerli)?|kdl_ondalik_bicimle|kdl_yazdir_kesirli|kem_kesirli_metin_b|runtime\.kem_kesirli\.\w+')
islev, kayan, cagri = None, set(), set()
for satir in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if m := re.match(r'[0-9a-f]+ <(.+)>:', satir):
        islev = m[1]
    if re.search(r'%(xmm|ymm|zmm|mm)\d', satir):
        kayan.add(islev)
    if (m := re.search(r'\b(?:callq?|jmpq?)\s.*<([^>+]+)', satir)) and aile.fullmatch(m[1]) and not aile.fullmatch(islev):
        cagri.add((islev, m[1]))
kotu = sorted(k for k in kayan if not aile.fullmatch(k))
if not islev or kotu or cagri:
    sys.exit(f'Konuğun kayan nokta/SIMD bağlamı kullanılmamalı: {kotu[:5]} {sorted(cagri)[:5]}')
PY
