#!/usr/bin/env bash
# [D-829] [D-831] [D-832] [D-833] E4k-A1b/A1c/A2a kapısı — `--tahliye-uret` yürüyücüleri
# (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §9.5, §10.4). codegen için:
#   1. YAPI: test/tahliye/kok.kem yürüyücü kümesi tam beklenen küme; desteksiz yapılar (kapanış alanı +
#      onu içeren yapı) yürüyücü ALMAZ ve IR'a not düşer (sessiz değil).
#   2. [D-1047] VARSAYILAN: bayraksız çıktıda başvurulmayan yürüyücü yok; `--tahliye-yok`ta hiçbir tahliye izi yok;
#      bayraksız derleme metin yerleşiklerini `_r(ptr %rho, ...)` ile çağırır, `--tahliye-uret` çağırmaz.
#   3. DAVRANIŞ (ASan): test/test_tahliye_uret.c grafı R'den R''ye tahliye eder, R'yi SERBEST bırakır
#      ve R''den okur — kalan tek R işaretçisi heap-use-after-free verir.
set -u
EXE="${EXE=}"
if [ -z "${EXE}" ] && [ -x build/kemgu.exe ] && [ ! -x build/kemgu ]; then EXE=.exe; fi
CODEGEN="${CODEGEN:-build/codegen${EXE}}"
CC_ASAN="${CC_ASAN:-clang}"
ASAN_FLAGS="${ASAN_FLAGS:--fsanitize=address,undefined -fno-omit-frame-pointer}"
ASAN_RUN="${ASAN_RUN:-}"
FIX=test/tahliye/kok.kem
[ -x "$CODEGEN" ] || { echo "🔴 $CODEGEN yok"; exit 2; }
mkdir -p build
W=$(mktemp -d build/tahliye_uret.XXXXXX)
hata=0
kirmizi() { echo "🔴 $*"; hata=1; }

printf '%s\n' '"kdl.tasi.d.s"' '"kdl.tasi.d.y.Kutu"' '"kdl.tasi.y.Dugum"' '"kdl.tasi.y.Etiket"' \
    '"kdl.tasi.y.Kok"' '"kdl.tasi.y.Kutu"' '"kdl.tasi.y.Etiketli"' '"kdl.tasi.c.Olay"' \
    '"kdl.tasi.o(d.s)"' '"kdl.tasi.r(m,d.s)"' '"kdl.tasi.r(d.s,m)"' | LC_ALL=C sort > "$W/bek.txt"

kapi() {   # $1 = etiket (C|S), $2 = derleyici
    local et="$1" dr="$2" h0=$hata
    # 1) yapı
    "$dr" --llvm "$FIX" > "$W/$et.tah.ll" 2> "$W/$et.err" || kirmizi "[$et] bayraksız derlenemedi: $(head -3 "$W/$et.err")"
    # [D-833] `--tahliye-uret`: bütün yürüyücüler, metin yerleşiklerine dokunmadan
    "$dr" --llvm --tahliye --tahliye-uret "$FIX" > "$W/$et.ll" 2>/dev/null || kirmizi "[$et] iki bayrakla derlenemedi"
    "$dr" --llvm --tahliye-uret "$FIX" > "$W/$et.uret.ll" 2>/dev/null || kirmizi "[$et] --tahliye-uret derlenemedi"
    if grep -q 'call ptr @kdl_[a-z_]*_r(' "$W/$et.uret.ll"; then kirmizi "[$et] --tahliye-uret metin _r çağırıyor"; fi
    if ! grep -q 'call ptr @kdl_metin_birlestir_r(ptr %rho' "$W/$et.tah.ll"; then
        kirmizi "[$et] bayraksız: metin_birlestir çağıranın bölgesine (_r) gitmiyor"; fi
    grep -o '^define void @"kdl\.tasi\.[^"]*"' "$W/$et.ll" | sed 's/^define void @//' | LC_ALL=C sort > "$W/$et.tanim"
    if ! diff -u "$W/bek.txt" "$W/$et.tanim" > "$W/$et.fark"; then
        kirmizi "[$et] yürüyücü kümesi beklenenden farklı:"; cat "$W/$et.fark"
    fi
    for ad in Opt Sarar; do
        grep -q "^; \[D-829\] tahliye: $ad desteklenmiyor" "$W/$et.ll" || kirmizi "[$et] desteksiz $ad için not yok"
    done
    [ "$hata" = "$h0" ] && echo "✓ [$et] yapı: 11 yürüyücü (yapı/dizi/çeşit/seçimlik/sonuç), desteksiz Opt + Sarar notlu"
    # 2) [D-1047] başvurulmayan yürüyücü yazılmaz (fikstürde ömür boyu döngü yok); `--tahliye-yok` iz bırakmaz
    if grep -q '^define.*kdl\.tasi' "$W/$et.tah.ll"; then kirmizi "[$et] bayraksız çıktıda başvurulmayan yürüyücü var"; fi
    "$dr" --llvm --tahliye-yok "$FIX" > "$W/$et.duz.ll" 2>/dev/null || kirmizi "[$et] --tahliye-yok derlenemedi"
    if grep -q 'kdl\.tasi\|kdl_tahliye\|@kdl_[a-z_]*_r(' "$W/$et.duz.ll"; then kirmizi "[$et] --tahliye-yok çıktısında tahliye izi var"
    else echo "✓ [$et] --tahliye-yok çıktısı tahliye içermiyor"; fi
    # 3) davranış (ASan)
    python3 tools/derleme/ir_isaretle.py address "$W/$et.ll" || kirmizi "[$et] IR işaretlenemedi"
    if ! $CC_ASAN $ASAN_FLAGS -g -w -c "$W/$et.ll" -o "$W/$et.o" 2> "$W/$et.cc"; then
        kirmizi "[$et] IR derlenemedi: $(head -3 "$W/$et.cc")"
    elif ! $CC_ASAN -std=c11 -Wall -Wextra -Wpedantic -g $ASAN_FLAGS -Iruntime -o "$W/$et.tt${EXE}" \
            test/test_tahliye_uret.c "$W/$et.o" -lpthread 2> "$W/$et.cc"; then
        kirmizi "[$et] test bağlanamadı: $(head -5 "$W/$et.cc")"
    else
        timeout 180 $ASAN_RUN "$W/$et.tt${EXE}" > "$W/$et.kosum" 2>&1
        local rc=$?
        sed "s/^/  [$et] /" "$W/$et.kosum" | grep -E '✗|===|tasinan'
        if [ "$rc" != 0 ]; then
            kirmizi "[$et] test rc=$rc"; grep -m5 -E 'ERROR: AddressSanitizer|SUMMARY|runtime error' "$W/$et.kosum"
        fi
    fi
}
kapi S "$CODEGEN"
if [ "$hata" = 0 ]; then rm -rf "$W"; echo "✓ tahliye_uret: TÜMÜ GEÇTİ"; exit 0; fi
echo "🔴 tahliye_uret BAŞARISIZ (çalışma dizini $W)"; exit 1
