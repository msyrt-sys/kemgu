#!/usr/bin/env bash
# ============================================================================
# bolge_tembel_harness.sh — [D-956] C43-001: gereksiz bölge açılışı regresyon kapısı
# ----------------------------------------------------------------------------
# Öz derleyici tahsis yapmayan işlevde ρ_yerel'i ve tahsissiz döngüde ρ_iter'i
# açmamalı (C: D-827 sonradan düşürür, D-775 tur bölgesi tembel). Bu sınıfa
# davranışsal kapılar KÖRDÜR: program aynı cevabı verir, bölge sınıfı aynıdır,
# yalnız çağrı/tur başına malloc+free maliyeti eklenir (ölçüldü: 9x).
# Ölçüm: test/perf/bolge_tembel.kem'de işlev başına `kdl_bolge_olustur` sayısı.
#   (1) `yaprak`: iki derleyicide de 0; `dongu`: 1 (skaler çağrı için işlev düzeyi
#       ρ_yerel, D-775) — tur bölgesi açılsaydı 2 olurdu
#   (2) her işlevde öz sayım == C sayım (pozitif `tahsisli` dahil)
#   (3) iki ikili de çıkış 42
# ============================================================================
set -u
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU="${KEMGU:-build/kemgu${EXE}}"
CODEGEN="${CODEGEN:-build/codegen${EXE}}"
RT="${RT:-build/kdl_runtime.o}"
for x in "$KEMGU" "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 HATA: $x YOK — kapı KOŞMADI"; exit 1; }; done
F=test/perf/bolge_tembel.kem
W=$(mktemp -d build/bolge_tembel.XXXXXX); trap 'rm -rf "$W"' EXIT
"$KEMGU" --llvm "$F" > "$W/c.ll" || { echo "🔴 C --llvm başarısız"; exit 1; }
"$CODEGEN" --llvm "$F" > "$W/s.ll" || { echo "🔴 öz --llvm başarısız"; exit 1; }
say() { awk -v fn="$2" '$0 ~ "^define .*@"fn"\\(" {on=1; n=0; next} on && /kdl_bolge_olustur\(\)/ && /call/ {n++} on && /^}/ {print n; exit}' "$1"; }
hata=0
for fn in yaprak dongu tahsisli main; do
  c=$(say "$W/c.ll" "$fn"); s=$(say "$W/s.ll" "$fn")
  [ -z "$c" ] || [ -z "$s" ] && { echo "🔴 $fn: işlev IR'da bulunamadı (C='$c' öz='$s')"; hata=1; continue; }
  if [ "$c" != "$s" ]; then echo "🔴 $fn: bölge açılışı C=$c öz=$s"; hata=1; else echo "  ✅ $fn: C=$c öz=$s"; fi
done
s=$(say "$W/s.ll" yaprak); [ "${s:-x}" = "0" ] || { echo "🔴 yaprak öz derleyicide bölge açıyor ($s)"; hata=1; }
s=$(say "$W/s.ll" dongu); [ "${s:-x}" = "1" ] || { echo "🔴 dongu öz derleyicide $s bölge (bekl 1; 2 = her turda tur bölgesi)"; hata=1; }
for t in c s; do
  clang -x ir "$W/$t.ll" -x none "$RT" -o "$W/$t.out" 2>"$W/$t.err" || { echo "🔴 $t link başarısız"; head -3 "$W/$t.err"; hata=1; continue; }
  "$W/$t.out"; rc=$?; [ $rc -eq 42 ] || { echo "🔴 $t çıkış $rc (bekl 42)"; hata=1; }
done
[ $hata -eq 0 ] && echo "=== bölge tembelliği: 4/4 işlev C ile eşit, yaprak bölgesiz, döngüde tur bölgesi yok, çıkış 42 ===" && exit 0
exit 2
