#!/usr/bin/env bash
# [D-1205] NESİLLİ TUTAMAÇ: kapatılmış, yanlış türde ya da kullanımdaki tutamaç belirli panik verir (öncesinde use-after-free / çift free).
#   1) C düzeyi (test/test_tutamac.c): panik örnekleri; 4 görevle çekişme (ASan, TSan); 1 milyon aç/kapa tek yuvada döner.
#   2) KEMGU programı (test/tutamac/panik.kem): takma ad, dizi, yapı alanı, generic ve görev yolundan.
set -u
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU="${KEMGU:-build/kemgu${EXE}}"
[ -x "$KEMGU" ] || { echo "🔴 HATA: $KEMGU YOK, kapı KOŞMADI"; exit 1; }
source test/calisma_dizini.sh
TMP=$(calisma_ac build/tutamac) || exit 1
calisma_izle "$TMP"
gecen=0; kalan=0
sonuc() { if [ "$1" = 0 ]; then gecen=$((gecen+1)); else kalan=$((kalan+1)); echo "  🔴 $2"; fi; }
derle() { clang -std=gnu11 -g -Iruntime "$@" test/test_tutamac.c -lpthread -lm 2>"$TMP/e" || { echo "🔴 derlenemedi:"; head -3 "$TMP/e"; exit 1; }; }
# panik_bekle ileti komut...: ileti stderr'de tek başına, çıkış 0 değil, ASan raporu yok
panik_bekle() {
    local ileti=$1; shift
    { timeout 60 "$@" >"$TMP/o" 2>&1; } 2>/dev/null; local rc=$?
    [ $rc -ne 0 ] && [ $rc -ne 124 ] && grep -aq "PANIK: $ileti" "$TMP/o" && ! grep -aq "Sanitizer" "$TMP/o"; sonuc $? "${*: -2} -> '$ileti' bekleniyordu, rc=$rc: $(head -1 "$TMP/o")"
}
ASLR=""; command -v setarch >/dev/null 2>&1 && ASLR="setarch -R"
KAPALI="kapatilmis tutamac kullanildi"; TUTULAN="tutulan kilit yok edildi"; TUR="tutamacin turu uymuyor"; BOZUK="gecersiz tutamac"
derle -O1 -fsanitize=address -o "$TMP/a$EXE"
export ASAN_OPTIONS=handle_abort=0:detect_leaks=0
i=0
for m in "$KAPALI" "$KAPALI" "$TUTULAN" "alinmamis kilit birakildi" "$KAPALI" "$KAPALI" "$TUR" "$BOZUK" "$BOZUK" "$KAPALI" "$KAPALI" "$KAPALI" \
         "$TUTULAN" "beklenen semafor yok edildi" "beklenen bariyer yok edildi" "$TUR" "$KAPALI" "$KAPALI" "$KAPALI" \
         "$KAPALI" "islem surerken tutamac kapatildi" "$TUR" "$KAPALI" \
         "baska gorevin kilidi birakildi" "tutulan kilit yeniden alindi" "$KAPALI" "$KAPALI" "$BOZUK" "$BOZUK"; do
    panik_bekle "$m" $ASLR "$TMP/a$EXE" p $i; i=$((i+1))
done
timeout 300 $ASLR "$TMP/a$EXE" s 4000 >"$TMP/o" 2>&1; sonuc $? "çekişme (ASan): $(tail -1 "$TMP/o")"
if [ -z "$EXE" ] && echo 'int main(void){return 0;}' | clang -fsanitize=thread -x c - -o "$TMP/dene" 2>/dev/null && $ASLR "$TMP/dene" 2>/dev/null; then
    derle -O1 -fsanitize=thread -o "$TMP/t"
    # Yuva muteksleri yeniden kullanılır; TSan'ın kilit sırası çizgesi eski sahibin sırasını yeni sahibe yükler (yarış denetimi açık kalır).
    TSAN_OPTIONS=detect_deadlocks=0 timeout 300 $ASLR "$TMP/t" s 4000 >"$TMP/o" 2>&1; sonuc $? "çekişme (TSan): $(grep -am1 -A3 "WARNING" "$TMP/o" | tr '\n' ' ')"
else
    echo "  ⚠ ThreadSanitizer bu ortamda YOK: çekişme yalnız ASan ile ölçüldü"
fi
derle -O2 -o "$TMP/h$EXE"
timeout 300 "$TMP/h$EXE" m 250000 >"$TMP/o" 2>&1; sonuc $? "1 milyon aç/kapa: $(tail -1 "$TMP/o")"
grep -a tamam "$TMP/o"
"$KEMGU" --llvm test/tutamac/panik.kem >"$TMP/p.ll" 2>"$TMP/e" && python3 tools/derleme/ir_isaretle.py address "$TMP/p.ll" \
    && clang -w -g -fsanitize=address -Iruntime "$TMP/p.ll" runtime/kdl_runtime.c -lpthread -lm -o "$TMP/p$EXE" 2>>"$TMP/e" || { echo "🔴 panik.kem derlenemedi:"; head -3 "$TMP/e"; exit 1; }
i=0
for m in "$KAPALI" "$KAPALI" "$KAPALI" "$KAPALI" "$TUTULAN" "$KAPALI" "$KAPALI" "$KAPALI"; do
    panik_bekle "$m" $ASLR "$TMP/p$EXE" $i test/tutamac/panik.kem; i=$((i+1))
done
echo "=== nesilli tutamaç: $gecen/$((gecen+kalan)) ==="
[ $kalan -eq 0 ]
