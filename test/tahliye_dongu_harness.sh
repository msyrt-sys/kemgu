#!/usr/bin/env bash
# [D-834] E4k-A2b kapısı — `iken doğru` döngü bölgesi R + geri dönüş kenarında eşik tetikli tahliye
# (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §9.1-9.2). test/tahliye/dongu.kem kabuk benzeri bir
# döngüdür: her tur çöp üretir, küçük bir kalıcı durum günceller, `ver` ile çıkar.
#   1. SONUÇ: `--tahliye-yok` ve bayraksız derleme aynı sonucu verir (n = 1000, 4000).
#   2. BELLEK: bayraksızda bölge baytı turla BÜYÜR (n=4000 ≥ 3 × n=1000 — ölçümün ayırt ediciliği);
#      bayraksız derlemede SINIRLI kalır (n=4000 ≤ 1,5 × n=1000) ve tahliye gerçekten olur (> 0).
#   3. ASan: bayraksız + KEMGU_TAHLIYE_ESIK=0 (her turda tahliye) → aynı sonuç, UAF yok.
#   4. `--tahliye-yok` IR'da döngü bölgesi izi yok; bayraksız IR'da 3 döngü bölgesi + kapanışlı döngü notlu.
#   Ayrıca kök `&değişken` parametresi (dolaylı) ve `ver` ile R'deki metni döndüren döngü ölçülür.
set -u
EXE="${EXE=}"
if [ -z "${EXE}" ] && [ -x build/kemgu.exe ] && [ ! -x build/kemgu ]; then EXE=.exe; fi
KEMGU="${KEMGU:-build/codegen${EXE}}"
CC="${CC_ASAN:-clang}"
ASAN_FLAGS="${ASAN_FLAGS:--fsanitize=address,undefined -fno-omit-frame-pointer}"
ASAN_RUN="${ASAN_RUN:-}"
FIX=test/tahliye/dongu.kem
[ -x "$KEMGU" ] || { echo "🔴 $KEMGU yok"; exit 2; }
mkdir -p build
W=$(mktemp -d build/tahliye_dongu.XXXXXX)
hata=0
kirmizi() { echo "🔴 $*"; hata=1; }
deger() { sed -n "s/.*n=$2 .*$3=\([0-9]*\).*/\1/p" "$1"; }

for v in duz tah; do
    f=--tahliye-yok; [ "$v" = tah ] && f=""   # [D-1047] konakta varsayılan açık
    "$KEMGU" --llvm $f "$FIX" > "$W/$v.ll" 2> "$W/$v.err" || { kirmizi "$v derlenemedi: $(head -3 "$W/$v.err")"; continue; }
    $CC -O0 -w -c "$W/$v.ll" -o "$W/$v.o" 2> "$W/$v.cc" || { kirmizi "$v IR derlenemedi: $(head -3 "$W/$v.cc")"; continue; }
    $CC -std=c11 -Wall -Wextra -Wpedantic -Iruntime test/test_tahliye_dongu.c "$W/$v.o" -o "$W/$v${EXE}" -lpthread 2> "$W/$v.cc" \
        || { kirmizi "$v bağlanamadı: $(head -3 "$W/$v.cc")"; continue; }
    timeout 120 "$W/$v${EXE}" 1000 4000 > "$W/$v.out" 2>&1 || kirmizi "$v koşum rc=$?"
    sed "s/^/  [$v] /" "$W/$v.out"
done
if [ ! -s "$W/duz.out" ] || [ ! -s "$W/tah.out" ]; then
    echo "🔴 tahliye_dongu BAŞARISIZ: derleme/koşum (çalışma dizini $W)"; exit 1
fi
if grep -q 'kdl_tahliye\|kdl_bolge_ekle\|kdl_bolge_kullanim' "$W/duz.ll" 2>/dev/null; then
    kirmizi "kapalı IR'da döngü bölgesi izi var"
fi
for n in 1000 4000; do
    for alan in sonuc ref dizi ham ic; do
        a=$(deger "$W/duz.out" $n $alan); b=$(deger "$W/tah.out" $n $alan)
        [ -n "$a" ] && [ "$a" = "$b" ] || kirmizi "n=$n $alan farklı (kapalı $a, tahliye $b)"
    done
    a=$(sed -n "s/.*n=$n .*son=\(.*\)$/\1/p" "$W/duz.out"); b=$(sed -n "s/.*n=$n .*son=\(.*\)$/\1/p" "$W/tah.out")
    [ -n "$a" ] && [ "$a" = "$b" ] || kirmizi "n=$n son farklı (kapalı '$a', tahliye '$b')"
done
# yapı: 3 döngü bölgesi (calis, dongu_ref, calis_son) + kapanışlı döngü notlu
nd=$(grep -c 'call i64 @kdl_tahliye_esik_ilk()' "$W/tah.ll"); nk=$(grep -c '; \[D-834\] tahliye: dongu kapali (s: desteksiz tip)' "$W/tah.ll")
nd=$((nd - 4))   # dongu_dizi (D-835) + calis_ham/ic_dongu/calis_ic (D-840); yapı denetimi ilk üçü sayar
# [D-838] her döngü bölgesi elle-başlık kuralını etkinleştirir (runtime bayrağı)
ne=$(grep -c 'call void @kdl_tahliye_etkinlestir()' "$W/tah.ll")
[ "$ne" = 7 ] || kirmizi "kdl_tahliye_etkinlestir çağrısı $ne (beklenen 7: her döngü bölgesinde bir)"
[ "$nd" = 3 ] && [ "$nk" = 1 ] && echo "✓ yapı: 3 döngü bölgesi + kapanışlı döngü kapalı (notlu)" \
    || kirmizi "yapı: döngü bölgesi $nd (beklenen 3), kapalı notu $nk (beklenen 1)"
# [D-840] ham yazımda yükseltme: R açıkken her turda TAM bir (yığın dışı yazım), yığın yazımı sayılmaz; kapalıda 0.
# [D-1166] Eşik 0'da R ilk turun sonunda açılır: ilk yazım sıradan döngüdeki gibi çağıranın bölgesindedir, sayı n - 1.
KEMGU_TAHLIYE_ESIK=0 timeout 120 "$W/tah${EXE}" 1000 4000 > "$W/tah0.out" 2>&1 || kirmizi "tah (eşik 0) koşum rc=$?"
for n in 1000 4000; do
    ty=$(deger "$W/tah0.out" $n yukselt); dy=$(deger "$W/duz.out" $n yukselt)
    [ "$ty" = $((n - 1)) ] && [ "$dy" = 0 ] || kirmizi "n=$n yükseltme sayısı: tahliye $ty (beklenen $((n - 1))), kapalı $dy (beklenen 0)"
done
# Ölçüt TEPE canlı blok baytı (bitişte ölçülen bayt, dönüşte serbest kalan ρ_yerel büyümesini görmez)
d1=$(deger "$W/duz.out" 1000 tepe); d4=$(deger "$W/duz.out" 4000 tepe)
t1=$(deger "$W/tah.out" 1000 tepe); t4=$(deger "$W/tah.out" 4000 tepe)
tk=$(deger "$W/tah.out" 4000 tahliye); dk=$(deger "$W/duz.out" 4000 tahliye)
if [ -n "$d1" ] && [ -n "$d4" ] && [ -n "$t1" ] && [ -n "$t4" ]; then
    [ "$d4" -ge $((3 * d1)) ] || kirmizi "kapalı bölge büyümüyor ($d1 → $d4) — ölçüm ayırt edici değil"
    [ $((2 * t4)) -le $((3 * t1)) ] || kirmizi "tahliye ile bölge SINIRLI değil ($t1 → $t4)"
    [ "${tk:-0}" -gt 0 ] || kirmizi "tahliye hiç olmadı"
    [ "${dk:-1}" = 0 ] || kirmizi "kapalı derlemede tahliye oldu ($dk)"
    [ "$hata" = 0 ] && echo "✓ bellek (tepe): kapalı $d1 → $d4 bayt (büyür) · tahliye $t1 → $t4 bayt (sınırlı, $tk tahliye)"
else
    kirmizi "ölçüm okunamadı"
fi
# ASan, her turda tahliye
cp "$W/tah.ll" "$W/tah_a.ll"
python3 tools/derleme/ir_isaretle.py address "$W/tah_a.ll" || kirmizi "IR işaretlenemedi"
if $CC $ASAN_FLAGS -g -w -c "$W/tah_a.ll" -o "$W/tah_a.o" 2> "$W/a.cc" && \
   $CC -std=c11 -g $ASAN_FLAGS -Iruntime test/test_tahliye_dongu.c "$W/tah_a.o" -o "$W/tah_a${EXE}" -lpthread 2>> "$W/a.cc"; then
    KEMGU_TAHLIYE_ESIK=0 timeout 300 $ASAN_RUN "$W/tah_a${EXE}" 1000 > "$W/a.out" 2>&1
    rc=$?
    ak=$(deger "$W/a.out" 1000 tahliye); as=$(deger "$W/a.out" 1000 sonuc); ds=$(deger "$W/duz.out" 1000 sonuc)
    if [ "$rc" != 0 ]; then kirmizi "ASan koşum rc=$rc"; grep -m5 -E 'ERROR: AddressSanitizer|SUMMARY|runtime error' "$W/a.out"
    elif [ "${ak:-0}" -lt 6000 ]; then kirmizi "ASan (eşik 0): tahliye $ak (< 6000: altı dış döngü × 1000 tur)"
    else
        ao=$(sed 's/ bayt=[0-9]* tepe=[0-9]* tahliye=[0-9]*//; s/ yukselt=[0-9]*//' "$W/a.out")
        do_=$(grep 'n=1000 ' "$W/duz.out" | sed 's/ bayt=[0-9]* tepe=[0-9]* tahliye=[0-9]*//; s/ yukselt=[0-9]*//')
        if [ "$ao" = "$do_" ]; then echo "✓ ASan: her turda tahliye ($ak), sonuç/ref/dizi/son aynı, UAF yok"
        else kirmizi "ASan (eşik 0) sonuçları farklı: '$ao' / kapalı '$do_'"; fi
    fi
else
    kirmizi "ASan derlemesi başarısız: $(head -3 "$W/a.cc")"
fi
# [D-1166] geç açılan R: sonuç eşikten bağımsız, ASan temiz
gec_bek="7898 1 60685 700 4294 639 900 $(printf 'a%.0s' 1)$(printf 'b%.0s' 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20) ab"
if "$KEMGU" --llvm test/tahliye/gec.kem > "$W/g.ll" 2> "$W/g.err" && python3 tools/derleme/ir_isaretle.py address "$W/g.ll" && \
   $CC $ASAN_FLAGS -g -w -Iruntime "$W/g.ll" runtime/kdl_runtime.c -o "$W/g${EXE}" -lpthread -lm 2>> "$W/g.err"; then
    gt=1
    for e in 0 3000 60000 ""; do
        KEMGU_TAHLIYE_ESIK=$e timeout 300 $ASAN_RUN "$W/g${EXE}" > "$W/g.out" 2>&1; rc=$?
        [ "$rc" = 0 ] && [ "$(tr -s '\r\n' '  ' < "$W/g.out" | sed 's/ $//')" = "$gec_bek" ] || { gt=0; kirmizi "geç bölge (eşik '${e}'): çıkış $rc, $(head -c 300 "$W/g.out")"; }
    done
    [ "$gt" = 1 ] && echo "✓ geç açılan bölge: dört eşikte aynı sonuç, ASan temiz"
else
    kirmizi "gec.kem derlenemedi: $(head -3 "$W/g.err")"
fi
# [D-1956] Aynı örnek tohumla kurulan `kurucu` ile de sınanır: eski tohum bu belleği erken bırakıyordu ve derleyicinin KENDİSİ
# tohumun ürettiği kodla koştuğu için Windows'ta çekirdek denetiminde düşüyordu. Kırmızıysa: tools/tohum/yenile.sh
for d in "$KEMGU" "build/kurucu${EXE}"; do
    [ -x "$d" ] || { kirmizi "parametre_ata: $d yok"; continue; }
    if "$d" --llvm test/tahliye/parametre_ata.kem > "$W/p.ll" 2> "$W/p.err" && python3 tools/derleme/ir_isaretle.py address "$W/p.ll" && \
       $CC $ASAN_FLAGS -g -w -Iruntime "$W/p.ll" runtime/kdl_runtime.c -o "$W/p${EXE}" -lpthread -lm 2>> "$W/p.err"; then
        KEMGU_TAHLIYE_ESIK=0 timeout 300 $ASAN_RUN "$W/p${EXE}" > "$W/p.out" 2>&1; rc=$?
        if [ "$rc" = 42 ]; then echo "✓ yeniden atanan parametre ($d): her turda tahliye, ASan temiz"
        else kirmizi "parametre_ata ($d): çıkış $rc, $(grep -m1 ERROR "$W/p.out")"; fi
    else
        kirmizi "parametre_ata ($d) derlenemedi: $(head -3 "$W/p.err")"
    fi
done
# [D-1066] Ölçek: üç yol da doğrusal olmalı. Sınır İŞLEMCİ saniyesidir (`ulimit -t`, makine yükünden bağımsız); doğrusal
# hâlleri 0,1-2 sn sürer, karesel hâlleri 14 sn'yi geçiyordu. `c` kipinde sanal bellek de sınırlı: kısa döngü bölge açmaz
# ([D-1166]; ölçülen 18 MB, her çağrıda açınca 222 MB).
if "$KEMGU" --llvm test/tahliye/olcek.kem > "$W/o.ll" 2> "$W/o.err" && printf '%s\n' '#include <stdio.h>' '#include "kdl_runtime.c"' '__attribute__((destructor)) static void say(void) { fprintf(stderr, "tahliye=%llu\n", (unsigned long long)kdl_tahliye_sayisi); }' > "$W/say.c" && $CC -O0 -w -Iruntime "$W/o.ll" "$W/say.c" -o "$W/o${EXE}" -lpthread -lm 2>> "$W/o.err"; then
    # [D-1166] Tahliye sayısı süre gibi oynamaz: `k`de eşik, R açılmadan kurulan canlı duruma göre büyümezse 365 olur.
    for ks in c:200000:0 y:22888890:26 k:55888890:16 h:100000:1000 b:4194304:0; do
        k=${ks%%:*}; tt=${ks##*:}; b=${ks#*:}; b=${b%:*}
        g=$( ulimit -t 8 2>/dev/null; { [ "$k" = c ] || [ "$k" = h ]; } && ulimit -v 120000 2>/dev/null; "$W/o${EXE}" $k 2> "$W/o.say" ); rc=$?
        ts=$(sed -n 's/^tahliye=\([0-9]*\).*/\1/p' "$W/o.say")
        if [ "$rc" = 0 ] && [ "$g" = "$b" ] && [ "${ts:-999999}" -le "$tt" ]; then echo "✓ ölçek ($k): 8 işlemci saniyesi içinde, sonuç doğru, $ts tahliye (tavan $tt)"
        else kirmizi "ölçek ($k): çıkış $rc, sonuç '$g' (beklenen $b), tahliye ${ts:-?} (tavan $tt)"; fi
    done
    # Tahsissiz döngüde bölge açılmaz (döngü başına çağrı bedeli); aynı dosyadaki tahsisli döngüler açar.
    awk '/^define/{ad=$0; sub(/\(.*/, "", ad); sub(/.*@/, "", ad); n[ad]=0} /@kdl_tahliye_esik_ilk\(\)/{n[ad]++} END{print n["bosluk"], n["adla"], n["canli"]}' "$W/o.ll" > "$W/o.say"
    [ "$(cat "$W/o.say")" = "0 1 1" ] && echo "✓ tahsissiz döngüde bölge yok" || kirmizi "döngü bölgesi sayısı (bosluk adla canli): $(cat "$W/o.say") (beklenen 0 1 1)"
else
    kirmizi "olcek.kem derlenemedi: $(head -3 "$W/o.err")"
fi
# [D-1622]-[D-1625] Birikme: her kip 5 milyon tur döner, 120 MB sanal belleğe sığar (önceki hâlleri 154-1069 MB tutuyordu).
if "$KEMGU" --llvm test/tahliye/birikme.kem > "$W/b.ll" 2> "$W/b.err" && $CC -O1 -w -Iruntime "$W/b.ll" runtime/kdl_runtime.c -o "$W/b${EXE}" -lpthread -lm 2>> "$W/b.err"; then
    bk=0
    for k in $(sed -n 's/.*kip == "\([a-zA-Z_]*\)".*/\1/p' test/tahliye/birikme.kem); do
        ( ulimit -v 120000 2>/dev/null; timeout 120 "$W/b${EXE}" $k > /dev/null 2>&1 ); rc=$?
        [ "$rc" = 42 ] && bk=$((bk + 1)) || kirmizi "birikme ($k): çıkış $rc"
    done
    [ "$bk" = 15 ] && echo "✓ birikme: 15 kip 120 MB'a sığar" || kirmizi "birikme: $bk kip geçti (beklenen 15)"
else
    kirmizi "birikme.kem derlenemedi: $(head -3 "$W/b.err")"
fi
if [ "$hata" = 0 ]; then rm -rf "$W"; echo "✓ tahliye_dongu geçti"; exit 0; fi
echo "🔴 tahliye_dongu BAŞARISIZ (çalışma dizini $W)"; exit 1
