#!/usr/bin/env bash
# [D-1785] G793/G795: bölgeden kilitsiz ayıran tek iş parçacığı sahibidir.
# test/gorev_sahip/s*.kem diziyi kanal ve birleştirmeyle iş parçacıkları arasında geçirip her iki yanda büyütür (çıkış 42):
#   (1) -O0, -O2 ve LTO ikizi, TUR koşu;
#   (2) AddressSanitizer, her turda tahliye (KEMGU_TAHLIYE_ESIK=0);
#   (3) ThreadSanitizer: 0 uyarı;
#   (4) körlük sınaması: onarım geri alınmış çalışma zamanlarında (3) KIRMIZI olmalı.
# Çökme zamanlamaya bağlıdır (G793: 24 koşuda 3–14): kanıt (1) değil (3)tür. Bozulan dizi sonsuz döngü de yapar: süre sınırı.
# Sahipliğin kendisi zamanlamasız sınanır: test/test_gorev_rt.c (calistir_gorev_rt_test).
set -u
cd "$(dirname "$0")/.."
CODEGEN="${CODEGEN:-build/codegen}"; RT_O="${RT_O:-build/kdl_runtime.o}"; TUR="${TUR:-10}"
EXE="${EXE-}"; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) EXE="${EXE:-.exe}";; esac
source test/calisma_dizini.sh
W=$(calisma_ac build/gorev_sahip) || exit 1
calisma_izle "$W"
RUN=""; setarch -R true >/dev/null 2>&1 && RUN="setarch -R"
kirmizi=0
hata() { echo "  🔴 $*"; kirmizi=$((kirmizi+1)); }

adlar=""
for f in test/gorev_sahip/s*.kem; do
  a=$(basename "$f" .kem); adlar="$adlar $a"
  "$CODEGEN" --llvm "$f" > "$W/$a.ll" 2> "$W/$a.err" || { echo "  🔴 $a: IR üretilemedi"; head -5 "$W/$a.err"; exit 1; }
  for n in address thread; do
    cp "$W/$a.ll" "$W/$a.$n.ll"
    python3 -B tools/derleme/ir_isaretle.py $n "$W/$a.$n.ll" || { echo "  🔴 $a: IR işaretlenemedi ($n)"; exit 1; }
  done
done
[ "$(echo $adlar | wc -w)" -ge 5 ] || { echo "  🔴 korpus eksik: $adlar"; exit 1; }

bagla() { # çıktı ll nesne bayraklar
  local o=$1 l=$2 n=$3; shift 3
  clang -w "$@" -x ir "$l" -x none "$n" -lpthread -o "$o" 2> "$o.hata" || { hata "$o bağlanamadı"; head -3 "$o.hata"; return 1; }
}
# Uyarı sayısı ve çıkış: "rc uyarı". Her koşu ayrı günlük.
kos() { # ikili günlük
  timeout 120 $RUN "$1" > "$2" 2>&1; local rc=$?
  echo "$rc $(grep -c 'WARNING: ThreadSanitizer\|ERROR: AddressSanitizer' "$2")"
}

# (1)
for a in $adlar; do
  bagla "$W/$a.o0$EXE" "$W/$a.ll" "$RT_O" -O0 && bagla "$W/$a.o2$EXE" "$W/$a.ll" "$RT_O" -O2 || continue
  yollar="o0 o2"
  if [ -f build/kdl_runtime_lto.o ]; then bagla "$W/$a.lto$EXE" "$W/$a.ll" build/kdl_runtime_lto.o -O2 -flto && yollar="$yollar lto"; fi
  for y in $yollar; do
    kotu=0
    for i in $(seq "$TUR"); do
      timeout 120 "$W/$a.$y$EXE" > "$W/$a.$y.log" 2>&1; rc=$?
      [ "$rc" = 42 ] || { kotu=$((kotu+1)); son=$rc; }
    done
    [ "$kotu" = 0 ] || hata "$a $y: $TUR koşunun $kotu'i 42 değil (son rc=$son)"
  done
  echo "  ✓ $a: $yollar, $TUR'ar koşu bitti"
done

# (2)
if clang -std=c11 -g -O1 -fsanitize=address -c runtime/kdl_runtime.c -o "$W/rt_asan.o" 2>/dev/null \
   && clang -w -fsanitize=address -x ir "$W/s04_tahliye_bayragi.address.ll" -x none "$W/rt_asan.o" -lpthread -o "$W/dene$EXE" 2>/dev/null; then
  for a in $adlar; do
    bagla "$W/$a.asan$EXE" "$W/$a.address.ll" "$W/rt_asan.o" -O1 -g -fsanitize=address || continue
    s=$(KEMGU_TAHLIYE_ESIK=0 ASAN_OPTIONS=detect_leaks=0 kos "$W/$a.asan$EXE" "$W/$a.asan.log")
    [ "$s" = "42 0" ] || { hata "$a ASan: (rc uyarı) = $s"; grep -m1 -A6 "ERROR: Addr" "$W/$a.asan.log"; }
  done
  echo "  ✓ ASan, eşik 0: $(echo $adlar | wc -w) program koştu"
else echo "  ATLANDI (AddressSanitizer bağlanamadı): bellek denetimi"; fi

# (3) (4)
if [ -n "$EXE" ] || ! echo 'int main(void){return 0;}' | clang -fsanitize=thread -x c - -o "$W/tsan_dene" >/dev/null 2>&1 || ! $RUN "$W/tsan_dene"; then
  echo "  ATLANDI (ThreadSanitizer yok): yarış denetimi ve körlük sınaması"
else
  tsan_kur() { clang -std=c11 -g -O1 -fsanitize=thread -c "$1/kdl_runtime.c" -o "$1/rt.o" || { echo "  🔴 TSan çalışma zamanı derlenemedi"; exit 1; }; }
  mkdir "$W/t" && cp runtime/kdl_* "$W/t/" && tsan_kur "$W/t"
  for a in $adlar; do
    bagla "$W/$a.tsan" "$W/$a.thread.ll" "$W/t/rt.o" -O1 -g -fsanitize=thread || continue
    for i in 1 2 3; do
      e=""; [ "$i" = 3 ] && e=0
      s=$(KEMGU_TAHLIYE_ESIK=$e kos "$W/$a.tsan" "$W/$a.tsan.$i.log")
      [ "$s" = "42 0" ] || { hata "$a TSan koşu $i: (rc uyarı) = $s"; grep -m1 -A14 "WARNING: Thread" "$W/$a.tsan.$i.log"; }
    done
  done
  echo "  ✓ TSan: $(echo $adlar | wc -w) program, 3'er koşu bitti"
  # Ad, yakalaması gereken program, dosya, satır, yerine gelen.
  boz() {
    local ad=$1 prog=$2 dosya=$3 i s
    mkdir "$W/b_$ad" && cp runtime/kdl_* "$W/b_$ad/"
    python3 -B - "$W/b_$ad/$dosya" "$4" "$5" <<'PY' || { hata "bozma $ad uygulanamadı"; return; }
import sys
yol, eski, yeni = sys.argv[1:]
with open(yol, encoding="utf-8", newline="") as f: s = f.read()
if s.count(eski) != 1: raise SystemExit(f"desen {s.count(eski)} kez: {eski}")
with open(yol, "w", encoding="utf-8", newline="") as f: f.write(s.replace(eski, yeni))
PY
    tsan_kur "$W/b_$ad"
    bagla "$W/b_$ad/p" "$W/$prog.thread.ll" "$W/b_$ad/rt.o" -O1 -g -fsanitize=thread || return
    for i in 1 2 3 4 5; do
      s=$(kos "$W/b_$ad/p" "$W/b_$ad/$i.log")
      if grep -q "WARNING: ThreadSanitizer" "$W/b_$ad/$i.log"; then echo "  ✓ bozma $ad yakalandı ($prog, koşu $i: rc uyarı = $s)"; return; fi
    done
    hata "bozma $ad YAKALANMADI ($prog, 5 koşu)"
  }
  boz sahip_baslatanda s01_ana_buyutur kdl_runtime.c "    kdl_bolge_sahiplen(g->rho);   /* [D-1785] bölgeyi" "    /* bölgeyi"
  boz herkes_sahip s05_gorev_buyutur kdl_bolge.c "return b && k && atomic_load_explicit(&b->sahip_ip, memory_order_relaxed) == (const void *)k;" "return b && k;"
  boz bayrak_duz s04_tahliye_bayragi kdl_runtime.c "static KDL_SAYAC_T kdl_tahliye_acik = 0;" "static uint64_t kdl_tahliye_acik = 0;
#undef atomic_load_explicit
#define atomic_load_explicit(p, s) (*(p))
#undef atomic_store_explicit
#define atomic_store_explicit(p, v, s) (*(p) = (v))"
fi
if [ "$kirmizi" -ne 0 ]; then echo "=== görev bölgesi sahipliği: BAŞARISIZ ($kirmizi) ==="; exit 1; fi
echo "=== görev bölgesi sahipliği: GEÇTİ ==="
