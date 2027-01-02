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
#   (4) [D-1560] test/perf/bolge_gecisli.kem: geçişli kanıt. Tahsise ulaşmayan çağrı (özyineleme, karşılıklı özyineleme, yöntem,
#       aynen dönen dizi) 0, ulaşan tam 1 bölge açar; 10 milyon turda bellek artmaz. "Hepsi gerekmez" ve "hepsi gerekir" kırmızıdır.
#   (5) [D-1590] test/perf/bolge_kanit.kem: kanıtın yanıldığı biçimler (sabit zinciri, örten bağ, yerleşiğe benzeyen ad, yapı deseni,
#       tahliye kökü, büyüyen dizi). Her biçim 2 milyon turda sabit bellekte kalır; `yerlesik_adi_mi` imza tablosuyla aynıdır.
# ============================================================================
set -u
: "${EXE=$(test -x build/codegen.exe && echo .exe)}"
CODEGEN="${CODEGEN:-build/codegen${EXE}}"
RT="${RT:-build/kdl_runtime.o}"
for x in "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 HATA: $x YOK — kapı KOŞMADI"; exit 1; }; done
F=test/perf/bolge_tembel.kem
W=$(mktemp -d build/bolge_tembel.XXXXXX); trap 'rm -rf "$W"' EXIT
"$CODEGEN" --llvm "$F" > "$W/s.ll" || { echo "🔴 öz --llvm başarısız"; exit 1; }
say() { awk -v fn="$2" '/^define / && index($0, "@"fn"(") {on=1; n=0; next} on && /kdl_bolge_(olustur|dongu)\(\)/ && /call/ {n++} on && /^}/ {print n; exit}' "$1"; }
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

# (4) geçişli kanıt
G=test/perf/bolge_gecisli.kem
"$CODEGEN" --llvm "$G" > "$W/g.ll" || { echo "🔴 $G: --llvm başarısız"; exit 1; }
clang -O1 -w -x ir "$W/g.ll" -x none "$RT" -o "$W/g.out" 2>"$W/g.err" || { echo "🔴 $G link başarısız"; head -3 "$W/g.err"; exit 1; }
"$W/g.out"; rc=$?; [ $rc -eq 42 ] || { echo "🔴 $G çıkış $rc (bekl 42)"; hata=1; }
for b in fib:0 m.cift:0 m.tek:0 m.say:0 c_cift:0 c_say:0 c_yontem:0 c_aynen:0 aynen:0 c_metinler:0 \
         c_dis:1 c_ic:1 c_dal:1 c_sabit:1 oku:1 c_yaz:1 c_yeni:1; do
  s=$(say "$W/g.ll" "${b%:*}"); [ "${s:-x}" = "${b#*:}" ] || { echo "🔴 ${b%:*}: ${s:-yok} bölge (bekl ${b#*:})"; hata=1; }
done
if python3 -c 'import resource' 2>/dev/null; then
  for k in 0 1 2 3 4 5 6 7 8 9 10 11; do
    m=$(python3 -B -c 'import resource,subprocess,sys
r=subprocess.run(sys.argv[1:],stdout=subprocess.DEVNULL).returncode; print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss if r==42 else 99999999)' "$W/g.out" 770000 $k)
    [ "$m" -lt 40000 ] || { echo "🔴 şekil $k: 10 milyon turda $m KiB (tavan 40000): bölge açılmadığı için sızıyor"; hata=1; }
  done
  K=test/perf/bolge_kanit.kem
  "$CODEGEN" --llvm "$K" > "$W/k.ll" || { echo "🔴 $K: --llvm başarısız"; exit 1; }
  clang -O1 -w -x ir "$W/k.ll" -x none "$RT" -o "$W/k.out" 2>"$W/k.err" || { echo "🔴 $K link başarısız"; head -3 "$W/k.err"; exit 1; }
  "$W/k.out"; rc=$?; [ $rc -eq 42 ] || { echo "🔴 $K çıkış $rc (bekl 42; 100+k: biçim k)"; hata=1; }
  for k in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
    m=$(python3 -B -c 'import resource,subprocess,sys
r=subprocess.run(sys.argv[1:],stdout=subprocess.DEVNULL).returncode; print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss if r==42 else 99999999)' "$W/k.out" 2000000 $k)
    [ "$m" -lt 40000 ] || { echo "🔴 kanıt biçimi $k: 2 milyon turda $m KiB (tavan 40000)"; hata=1; }
  done
else echo "⚠ bellek ölçümü bu platformda yok (resource); bölge sayıları ölçüldü"; fi

python3 -B - <<'PY' || hata=1
import re,sys
s=open('selfhost/codegen.kem',encoding='utf-8').read()
def govde(ad):
    i=s.index('işlev '+ad+'('); return s[i:s.index('\n}\n',i)]
a=set(re.findall(r'yerlesik_ekle\(p, "([^"]+)"',govde('yerlesik_imzalari_kur')))
b=set(re.findall(r'metin_esit\(ad, "([^"]+)"\)',govde('yerlesik_adi_mi')))
if len(a)<70 or a!=b:
    print('🔴 yerlesik_adi_mi imza tablosundan ayrı:',sorted(a^b)); sys.exit(1)
PY

[ $hata -eq 0 ] && echo "=== bölge tembelliği: 4/4 işlev bulundu, yaprak bölgesiz, döngü bölgesiz, tahsisli bir bölge, çıkış 42 ===" && exit 0
exit 2
