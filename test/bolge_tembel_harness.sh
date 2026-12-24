#!/usr/bin/env bash
# ============================================================================
# bolge_tembel_harness.sh — [D-956] C43-001: gereksiz bölge açılışı regresyon kapısı
# ----------------------------------------------------------------------------
# Öz derleyici tahsis yapmayan işlevde ρ_yerel'i ve tahsissiz döngüde ρ_iter'i
# açmamalı (C: D-827 sonradan düşürür, D-775 tur bölgesi tembel). Bu sınıfa
# davranışsal kapılar KÖRDÜR: program aynı cevabı verir, bölge sınıfı aynıdır,
# yalnız çağrı/tur başına malloc+free maliyeti eklenir (ölçüldü: 9x).
# Ölçüm: test/perf/bolge_tembel.kem'de işlev başına `kdl_bolge_olustur` sayısı.
#   (1) `yaprak`: 0; `dongu`: 0 (çağırdığı `yaprak` bölge okumaz, D-1031;
#       önce 1'di) — tur bölgesi açılsaydı en az 1 olurdu
#   (2) dört işlev de IR içinde bulunmalı (pozitif `tahsisli` dahil)
#   (3) çıkış 42
# ============================================================================
set -u
: "${EXE=$(test -x build/codegen.exe && echo .exe)}"
CODEGEN="${CODEGEN:-build/codegen${EXE}}"
RT="${RT:-build/kdl_runtime.o}"
for x in "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 HATA: $x YOK — kapı KOŞMADI"; exit 1; }; done
F=test/perf/bolge_tembel.kem
W=$(mktemp -d build/bolge_tembel.XXXXXX); trap 'rm -rf "$W"' EXIT
"$CODEGEN" --llvm "$F" > "$W/s.ll" || { echo "🔴 öz --llvm başarısız"; exit 1; }
say() { awk -v fn="$2" '$0 ~ "^define .*@"fn"\\(" {on=1; n=0; next} on && /kdl_bolge_olustur\(\)/ && /call/ {n++} on && /^}/ {print n; exit}' "$1"; }
hata=0
for fn in yaprak dongu tahsisli main; do
  s=$(say "$W/s.ll" "$fn")
  [ -n "$s" ] || { echo "🔴 $fn: işlev IR'da bulunamadı"; hata=1; continue; }
  echo "  $fn: $s"
done
s=$(say "$W/s.ll" yaprak); [ "${s:-x}" = "0" ] || { echo "🔴 yaprak öz derleyicide bölge açıyor ($s)"; hata=1; }
s=$(say "$W/s.ll" dongu); [ "${s:-x}" = "0" ] || { echo "🔴 dongu öz derleyicide $s bölge (bekl 0: tahsissiz çağrı ve tur bölge açmaz)"; hata=1; }
s=$(say "$W/s.ll" tahsisli); [ "${s:-x}" = "1" ] || { echo "🔴 tahsisli öz derleyicide $s bölge (bekl 1)"; hata=1; }
t=s
clang -x ir "$W/$t.ll" -x none "$RT" -o "$W/$t.out" 2>"$W/$t.err" || { echo "🔴 $t link başarısız"; head -3 "$W/$t.err"; hata=1; exit 1; }
"$W/$t.out"; rc=$?; [ $rc -eq 42 ] || { echo "🔴 $t çıkış $rc (bekl 42)"; hata=1; }

[ $hata -eq 0 ] && echo "=== bölge tembelliği: 4/4 işlev bulundu, yaprak bölgesiz, döngü bölgesiz, tahsisli bir bölge, çıkış 42 ===" && exit 0
exit 2
