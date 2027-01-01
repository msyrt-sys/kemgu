#!/usr/bin/env bash
# [D-770] E4k bellek kapısı. (1) yardımcı-yerel dizi büyütmesi ana bölgeyi büyütmez;
# (2) göreve taşınan dizinin büyütülmesi TSan altında yarışsız (TSan yoksa BİLDİREREK atlanır).
set -u
cd "$(dirname "$0")/.."
EXE="${EXE-}"; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) EXE="${EXE:-.exe}";; esac
W=$(mktemp -d build/e4k.XXXXXX)
source test/calisma_dizini.sh
calisma_izle "$W"
fail=0
c=codegen
  "build/$c$EXE" --llvm test/e4k/yerel_buyume.kem > "$W/$c.ll" 2> "$W/$c.err" || { echo "🔴 $c --llvm başarısız"; cat "$W/$c.err"; fail=1; exit 1; }
  python3 - "$W/$c.ll" "$W/$c.y.ll" <<'PY'
import sys
t=open(sys.argv[1],encoding='utf-8').read()
assert 'define i32 @main(' in t
open(sys.argv[2],'w',encoding='utf-8').write(t.replace('define i32 @main(','define i32 @kem_main(',1))
PY
  clang -w -x ir "$W/$c.y.ll" -x none test/e4k/surucu.c build/kdl_runtime.o -o "$W/$c.bin" || { echo "🔴 $c bağlama başarısız"; fail=1; exit 1; }
  out=$("$W/$c.bin"); blok=$(echo "$out" | sed -n 's/^BLOK \([0-9]*\) RC \([0-9]*\)$/\1/p'); rc=$(echo "$out" | sed -n 's/^BLOK [0-9]* RC \([0-9]*\)$/\1/p')
  if [ -z "$blok" ] || [ "$rc" != 0 ] || [ "$blok" -gt 2 ]; then echo "🔴 E4K $c yerel_buyume: ana bölge $blok blok (sınır 2), rc=$rc"; fail=1
  else echo "E4K OK $c yerel_buyume ana bölge $blok blok"; fi

# ASan'lı çalışma zamanı: dizi erişimleri (kdl_dizi_al_* vb.) runtime'da yapılır; ASan'sız runtime ile
# serbest bırakılmış bölgeden okuma GÖRÜNMEZ (D-775 S262 bu yüzden ilk denemede sessiz kaldı).
RT_ASAN=""
if clang -std=c11 -g -O1 -fsanitize=address -Iruntime -c runtime/kdl_runtime.c -o "$W/rt_asan.o" 2>/dev/null; then RT_ASAN="$W/rt_asan.o"; fi
# (3) [D-774] E4k-B dönüş-saf (donus_saf), [D-1057] modül/metot çağrısı (donus_saf_modul) ve kapanış içeren işlev (kapanis_dizi):
#     yönlendirme kararları beklenen tabloyla birebir, program iki kipte ASan altında 42; (4) çağrı-sonucu örüntüsünde ana bölge büyümez.
c=codegen
for o in donus_saf donus_saf_modul kapanis_dizi; do for kip in "" --tahliye; do
  y="$W/${o}_$c$kip"
  "build/$c$EXE" --llvm $kip test/e4k/$o.kem > "$y.ll" 2> "$y.err" || { echo "🔴 $c $o $kip --llvm"; cat "$y.err"; fail=1; exit 1; }
  python3 test/e4k/rho_tablosu.py "$y.ll" > "$y.tablo"
  if ! diff -u test/e4k/$o.beklenen "$y.tablo" > "$y.fark"; then
    echo "🔴 E4K $c $o $kip: ρ yönlendirme tablosu beklenenden farklı"; cat "$y.fark"; fail=1
  else echo "E4K OK $c $o $kip yönlendirme $(wc -l < "$y.tablo") çağrı"; fi
  python3 tools/derleme/ir_isaretle.py address "$y.ll" || { echo "🔴 IR işaretlenemedi"; fail=1; exit 1; }
  if [ -n "$RT_ASAN" ] && clang -w -fsanitize=address -g -x ir "$y.ll" -x none "$RT_ASAN" -lpthread -o "$y.bin" 2>/dev/null; then
    ASAN_OPTIONS=detect_leaks=0 "$y.bin" > "$y.out" 2>&1; r=$?
    if [ "$r" != 42 ] || grep -q "AddressSanitizer" "$y.out"; then echo "🔴 E4K $c $o $kip ASan: rc=$r"; head -20 "$y.out"; fail=1
    else echo "E4K OK $c $o $kip ASan temiz, 42"; fi
  else echo "🔴 E4K $c $o $kip: ASan'lı ikili bağlanamadı, ölçülmedi"; fail=1; fi
done; done
  "build/$c$EXE" --llvm test/e4k/cagri_sonucu.kem > "$W/cs_$c.ll" || { echo "🔴 $c cagri_sonucu --llvm"; fail=1; exit 1; }
  python3 - "$W/cs_$c.ll" "$W/cs_$c.y.ll" <<'PY'
import sys
t=open(sys.argv[1],encoding='utf-8').read()
open(sys.argv[2],'w',encoding='utf-8').write(t.replace('define i32 @main(','define i32 @kem_main(',1))
PY
  clang -w -x ir "$W/cs_$c.y.ll" -x none test/e4k/surucu.c build/kdl_runtime.o -o "$W/cs_$c.bin" || { echo "🔴 $c cagri_sonucu bağlama"; fail=1; exit 1; }
  out=$("$W/cs_$c.bin"); blok=$(echo "$out" | sed -n 's/^BLOK \([0-9]*\) RC 0$/\1/p')
  if [ -z "$blok" ] || [ "$blok" -gt 2 ]; then echo "🔴 E4K $c cagri_sonucu: ana bölge ${blok:-?} blok (sınır 2) — $out"; fail=1
  else echo "E4K OK $c cagri_sonucu ana bölge $blok blok"; fi

# (5) [D-775] E4k-C: döngü doğrudan main'de; tur bölgesi her turda serbest -> zirve bellek <8 MB.
if [ -x /usr/bin/time ]; then
  c=codegen
    "build/$c$EXE" --llvm test/e4k/dongu_sonucu.kem > "$W/du_$c.ll" || { echo "🔴 $c dongu_sonucu --llvm"; fail=1; exit 1; }
    clang -w -O2 -x ir "$W/du_$c.ll" -x none build/kdl_runtime.o -o "$W/du_$c.bin" || { echo "🔴 $c dongu_sonucu bağlama"; fail=1; exit 1; }
    /usr/bin/time -f "%M" "$W/du_$c.bin" > /dev/null 2> "$W/du_$c.t"; r=$?; kb=$(tail -1 "$W/du_$c.t")
    if [ "$r" != 0 ] || [ -z "$kb" ] || [ "$kb" -gt 8192 ]; then echo "🔴 E4K $c dongu_sonucu: zirve ${kb:-?} KB (sınır 8192), rc=$r"; fail=1
    else echo "E4K OK $c dongu_sonucu zirve $kb KB"; fi

else
  echo "ATLANDI (/usr/bin/time yok): e4k dongu_sonucu zirve belleği"
fi
if [ -n "$EXE" ] || ! echo 'int main(void){return 0;}' | clang -fsanitize=thread -x c - -o "$W/tsan_dene" >/dev/null 2>&1; then
  echo "ATLANDI (ThreadSanitizer yok): e4k görev büyütme yarış denetimi"
else
  RUN=""; setarch -R true >/dev/null 2>&1 && RUN="setarch -R"
  clang -std=c11 -g -O1 -fsanitize=thread -Iruntime -c runtime/kdl_runtime.c -o "$W/rt_tsan.o" || { echo "🔴 TSan runtime derlenemedi"; exit 1; }
  c=codegen
    "build/$c$EXE" --llvm test/e4k/gorev_buyume.kem > "$W/g_$c.ll" || { echo "🔴 $c gorev_buyume --llvm"; fail=1; exit 1; }
    python3 tools/derleme/ir_isaretle.py thread "$W/g_$c.ll" || { echo "🔴 IR işaretlenemedi"; fail=1; exit 1; }
    clang -w -fsanitize=thread -x ir "$W/g_$c.ll" -x none "$W/rt_tsan.o" -lpthread -o "$W/g_$c" || { echo "🔴 $c gorev_buyume bağlama"; fail=1; exit 1; }
    iyi=0
    for r in 1 2 3; do
      $RUN "$W/g_$c" > "$W/g_$c.$r.log" 2>&1; rc=$?; u=$(grep -c 'WARNING: ThreadSanitizer' "$W/g_$c.$r.log")
      if [ "$rc" != 42 ] || [ "$u" != 0 ]; then echo "🔴 E4K $c gorev_buyume koşum $r: rc=$rc TSan uyarısı=$u"; grep -m3 -A6 "WARNING" "$W/g_$c.$r.log"; fail=1
      else iyi=$((iyi+1)); fi
    done
    [ "$iyi" = 3 ] && echo "E4K OK $c gorev_buyume 3/3 (TSan 0 uyarı)"

fi
exit $fail
