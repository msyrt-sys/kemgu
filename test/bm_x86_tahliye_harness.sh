#!/usr/bin/env bash
# [D-842] E4k-A4a-2 ÇEKİRDEK TAHLİYE kapısı (iki derleyici, gerçek QEMU, deterministik).
# runtime/kem_tahliye.kem (saf-.kem tahliye runtime'ı) + test/ornekler/kem_os_x86_tahliye.kem
# (kabuk benzeri `iken doğru` döngüsü). Üç derleme/koşu, her derleyici için:
#   duz  (bayraksız, `kisa`): 1000 + 4000 tur — bump BÜYÜR (ikinci koşu > 2 × birinci)
#   tah  (`--tahliye`):       1000 + 4000 + 2 × 16000 tur — bump SINIRLI, tahliye > 0
#   tah0 (`--tahliye`, `esik0`): her turda tahliye (doğruluk gerilimi)
# Sonuçlar üç koşuda (ilk iki uzunlukta) ve iki derleyicide AYNI olmalı.
# Ölçüm (C / self): duz bump 2623424 → 9968768; tah 724288 / 476688 / 615040 (32000 tur;
# tahliyesiz ~80 MB isterdi, heap 28 MB). [D-845] elle başlık eklendi: tah 724336 / 542272 / 811792.
# Eşikler: tah b1-b0 < duz b1-b0 / 2, b2-b1 ≤ 1 MB, b3-b2 ≤ 2 MB.
set -u
cd "$(dirname "$0")/.."
if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
  echo "  ⚠ bm_x86_tahliye: qemu-system-x86_64 YOK — kapı ATLANDI"; exit 0
fi
RT="runtime/kem_heap.kem runtime/kem_zaman.kem runtime/mimari/x86_64/kem_zaman_hw.kem runtime/kem_gorev_cekirdek.kem runtime/mimari/x86_64/kem_gorev_hw.kem runtime/mimari/x86_64/kem_uart.kem runtime/mimari/x86_64/kem_bariyer.kem runtime/mimari/x86_64/kem_platform.kem runtime/kem_virtio_blk.kem runtime/kem_minifs.kem runtime/kem_virtio_net.kem runtime/mimari/x86_64/kem_pvh.kem runtime/mimari/x86_64/kem_kesif.kem runtime/mimari/x86_64/kem_mmu_hw.kem runtime/mimari/x86_64/kem_ring3_hw.kem runtime/kem_dtb.kem runtime/kem_dizi_genis.kem runtime/mimari/x86_64/kem_pci_hw.kem runtime/mimari/x86_64/kem_gc_yurut.kem runtime/mimari/x86_64/kem_ekran_bga.kem runtime/kem_tahliye.kem"
OBJ="build/bm_x86_start.o build/bm_x86_kesme.o build/bm_x86_gorev.o build/bm_x86_uart.o build/bm_x86_yazdir.o build/bm_x86_panik.o"
BM="clang -target x86_64-unknown-none -ffreestanding -nostdlib -mgeneral-regs-only -O2 -Wno-override-module"
kaldi=0
ilk_sonuc=""
# kos <derleyici> <bayrak> <ad> <append> → $W/<ad>.satir
kos() {
  local c=$1 bayrak=$2 ad=$3 ek=$4
  "$c" --llvm $bayrak --mimari x86_64-none "$W/comb.kem" > "$W/$ad.ll" 2> "$W/$ad.err" || { echo "  🔴 $c $ad --llvm"; head "$W/$ad.err"; return 1; }
  awk -f test/strip_defined_declares.awk "$W/$ad.ll" > "$W/$ad.k.ll"
  $BM -x ir "$W/$ad.k.ll" -c -o "$W/$ad.o" 2> "$W/$ad.cerr" || { echo "  🔴 $c $ad derleme"; head "$W/$ad.cerr"; return 1; }
  ld.lld -m elf_x86_64 -T linker/bare-metal-x86_64.ld -o "$W/$ad.elf" "$W/$ad.o" $OBJ 2> "$W/$ad.lerr" || { echo "  🔴 $c $ad link"; head "$W/$ad.lerr"; return 1; }
  local app=()
  [ -n "$ek" ] && app=(-append "$ek")
  timeout 300 qemu-system-x86_64 -M q35 -m 256M -display none -vga std -no-reboot -serial file:"$W/$ad.seri" \
    -device isa-debug-exit,iobase=0xf4,iosize=0x04 -kernel "$W/$ad.elf" "${app[@]}" >/dev/null 2>&1
  local rc=$?
  # kem_qemu_cik(0) → QEMU çıkış kodu 1; zaman aşımı 124.
  grep -a "TAHLIYE sonuc" "$W/$ad.seri" | tail -1 > "$W/$ad.satir"
  if [ "$rc" != 1 ] || [ ! -s "$W/$ad.satir" ]; then echo "  🔴 $c $ad: QEMU rc=$rc"; tail -c 400 "$W/$ad.seri"; return 1; fi
  return 0
}
alan() { awk -v n="$2" '{print $n}' "$W/$1.satir"; }   # 3..6 sonuç, 8..10 bump, 12 tahliye
for c in build/kemgu build/codegen; do
  W=$(mktemp -d build/tahliye_cek.XXXXXX)
  cat $RT test/ornekler/kem_os_x86_tahliye.kem > "$W/comb.kem"
  kos "$c" "" duz kisa && kos "$c" "--tahliye" tah "" && kos "$c" "--tahliye" tah0 esik0 || { kaldi=$((kaldi+1)); continue; }
  hata=0
  for ad in duz tah tah0; do echo "  [$c $ad] $(cat "$W/$ad.satir")"; done
  # 1) sonuçlar: duz ↔ tah ↔ tah0 (ilk iki uzunluk), tah ↔ tah0 (16000), iki derleyici
  s="$(alan duz 3) $(alan duz 4)"
  [ "$s" = "$(alan tah 3) $(alan tah 4)" ] && [ "$s" = "$(alan tah0 3) $(alan tah0 4)" ] || { echo "  🔴 $c: sonuç tahliyeyle değişti"; hata=1; }
  [ "$(alan tah 5) $(alan tah 6)" = "$(alan tah0 5) $(alan tah0 6)" ] && [ "$(alan tah 5)" = "$(alan tah 6)" ] && [ "$(alan tah 5)" != 0 ] || { echo "  🔴 $c: 16000 tur sonucu tutarsız"; hata=1; }
  t="$(alan tah 3) $(alan tah 4) $(alan tah 5)"
  if [ -z "$ilk_sonuc" ]; then ilk_sonuc="$t"; elif [ "$ilk_sonuc" != "$t" ]; then echo "  🔴 C ve self sonucu farklı ($ilk_sonuc / $t)"; hata=1; fi
  # 2) bellek: tahliyesiz büyür, tahliyeli sınırlı
  d1=$(alan duz 8); d2=$(alan duz 9); t1=$(alan tah 8); t2=$(alan tah 9); t3=$(alan tah 10)
  [ "$d2" -gt $((2 * d1)) ] || { echo "  🔴 $c: tahliyesiz bump büyümüyor ($d1 → $d2) — ölçüm ayırt edici değil"; hata=1; }
  [ "$t1" -lt $((d1 / 2)) ] && [ "$t2" -le 1048576 ] && [ "$t3" -le 2097152 ] || { echo "  🔴 $c: tahliyeli bump sınırlı değil ($t1 / $t2 / $t3)"; hata=1; }
  [ "$(alan tah 12)" -gt 0 ] && [ "$(alan tah0 12)" -ge 37000 ] && [ "$(alan duz 12)" = 0 ] || { echo "  🔴 $c: tahliye sayısı beklenmedik"; hata=1; }
  if [ "$hata" = 0 ]; then
    echo "  ✅ $c: bump tahliyesiz $d1 → $d2 · tahliyeli $t1 / $t2 / $t3 (37000 tur) · $(alan tah 12) tahliye; her tur kipinde $(alan tah0 12), sonuç aynı"
    rm -rf "$W"
  else kaldi=$((kaldi+1)); echo "  (çalışma dizini $W)"; fi
done
[ "$kaldi" = 0 ] && echo "=== çekirdek tahliye: 2/2 ===" || { echo "=== çekirdek tahliye: BAŞARISIZ ($kaldi) ==="; exit 1; }
