#!/usr/bin/env bash
# [D-829] [D-831] E4k-A1b kapısı — `--tahliye-uret` yürüyücüleri (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md
# §9.5, §10.4). Üç ölçüm:
#   1. YAPI: test/tahliye/kok.kem için üretilen yürüyücü kümesi tam beklenen küme; desteksiz yapılar
#      (payloadlı tip alanı + onu içeren yapı) yürüyücü ALMAZ ve IR'a not düşer (sessiz değil).
#   2. VARSAYILAN DEĞİŞMEZ: bayraksız --llvm çıktısında kdl.tasi / kdl_tahliye YOK.
#   3. DAVRANIŞ (ASan): test/test_tahliye_uret.c grafı R'den R''ye tahliye eder, R'yi SERBEST
#      bırakır ve R''den okur — kalan tek R işaretçisi heap-use-after-free verir.
set -u
EXE="${EXE=}"
if [ -z "${EXE}" ] && [ -x build/kemgu.exe ] && [ ! -x build/kemgu ]; then EXE=.exe; fi
KEMGU="${KEMGU:-build/kemgu${EXE}}"
CC_ASAN="${CC_ASAN:-clang}"
ASAN_FLAGS="${ASAN_FLAGS:--fsanitize=address,undefined -fno-omit-frame-pointer}"
ASAN_RUN="${ASAN_RUN:-}"
FIX=test/tahliye/kok.kem
[ -x "$KEMGU" ] || { echo "🔴 $KEMGU yok"; exit 2; }
mkdir -p build
W=$(mktemp -d build/tahliye_uret.XXXXXX)
hata=0
kirmizi() { echo "🔴 $*"; hata=1; }

# 1) yapı
"$KEMGU" --llvm --tahliye-uret "$FIX" > "$W/kok.ll" 2> "$W/kok.err" || kirmizi "--tahliye-uret derlenemedi: $(head -3 "$W/kok.err")"
grep -o '^define void @"kdl\.tasi\.[^"]*"' "$W/kok.ll" | sed 's/^define void @//' | LC_ALL=C sort > "$W/tanim.txt"
printf '%s\n' '"kdl.tasi.d.s"' '"kdl.tasi.d.y.Kutu"' '"kdl.tasi.y.Dugum"' '"kdl.tasi.y.Etiket"' \
    '"kdl.tasi.y.Kok"' '"kdl.tasi.y.Kutu"' '"kdl.tasi.y.Etiketli"' '"kdl.tasi.c.Olay"' \
    '"kdl.tasi.o(d.s)"' '"kdl.tasi.r(m,d.s)"' '"kdl.tasi.r(d.s,m)"' | LC_ALL=C sort > "$W/bek.txt"
if ! diff -u "$W/bek.txt" "$W/tanim.txt" > "$W/fark.txt"; then
    kirmizi "yürüyücü kümesi beklenenden farklı:"; cat "$W/fark.txt"
fi
for ad in Opt Sarar; do
    grep -q "^; \[D-829\] tahliye: $ad desteklenmiyor" "$W/kok.ll" || kirmizi "desteksiz $ad için not yok"
done
[ "$hata" = 0 ] && echo "✓ yapı: 11 yürüyücü (yapı/dizi/çeşit/seçimlik/sonuç), desteksiz Opt + Sarar (yayılma) notlu"

# 2) varsayılan değişmez
"$KEMGU" --llvm "$FIX" > "$W/duz.ll" 2>/dev/null || kirmizi "bayraksız --llvm derlenemedi"
if grep -q 'kdl\.tasi\|kdl_tahliye' "$W/duz.ll"; then kirmizi "bayraksız çıktıda tahliye izi var"
else echo "✓ bayraksız çıktı tahliye içermiyor"; fi

# 3) davranış (ASan)
if ! $CC_ASAN $ASAN_FLAGS -g -w -c "$W/kok.ll" -o "$W/kok.o" 2> "$W/cc.err"; then
    kirmizi "kok.ll derlenemedi: $(head -3 "$W/cc.err")"
elif ! $CC_ASAN -std=c11 -Wall -Wextra -Wpedantic -g $ASAN_FLAGS -Iruntime -o "$W/tt${EXE}" \
        test/test_tahliye_uret.c "$W/kok.o" -lpthread 2> "$W/cc.err"; then
    kirmizi "test bağlanamadı: $(head -5 "$W/cc.err")"
else
    timeout 180 $ASAN_RUN "$W/tt${EXE}" > "$W/kosum.txt" 2>&1
    rc=$?
    grep -E '✗|===|tasinan' "$W/kosum.txt"
    if [ "$rc" != 0 ]; then
        kirmizi "test rc=$rc"; grep -m5 -E 'ERROR: AddressSanitizer|SUMMARY|runtime error' "$W/kosum.txt"
    fi
fi

if [ "$hata" = 0 ]; then rm -rf "$W"; echo "✓ tahliye_uret: TÜMÜ GEÇTİ"; exit 0; fi
echo "🔴 tahliye_uret BAŞARISIZ (çalışma dizini $W)"; exit 1
