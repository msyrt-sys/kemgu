#!/usr/bin/env bash
# [D-834] E4k-A2b kapısı — `iken doğru` döngü bölgesi R + geri dönüş kenarında eşik tetikli tahliye
# (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §9.1-9.2). test/tahliye/dongu.kem kabuk benzeri bir
# döngüdür: her tur çöp üretir, küçük bir kalıcı durum günceller, `ver` ile çıkar.
#   1. SONUÇ: bayraksız ve `--tahliye` derleme aynı sonucu verir (n = 1000, 4000).
#   2. BELLEK: bayraksızda bölge baytı turla BÜYÜR (n=4000 ≥ 3 × n=1000 — ölçümün ayırt ediciliği);
#      `--tahliye`de SINIRLI kalır (n=4000 ≤ 1,5 × n=1000) ve tahliye gerçekten olur (> 0).
#   3. ASan: `--tahliye` + KEMGU_TAHLIYE_ESIK=0 (her turda tahliye) → aynı sonuç, UAF yok.
#   4. Bayraksız IR'da döngü bölgesi izi yok; `--tahliye` IR'da 3 döngü bölgesi + kapanışlı döngü notlu.
#   Ayrıca kök `&değişken` parametresi (dolaylı) ve `ver` ile R'deki metni döndüren döngü ölçülür.
#   [D-835] İKİ derleyici: betik kendini C (kemgu) ve self (codegen) için ayrı koşturur; sonra iki
#   derleyicinin `--tahliye` sonuçlarını (sonuç/ref/dizi/son) karşılaştırır.
set -u
EXE="${EXE=}"
if [ -z "${EXE}" ] && [ -x build/kemgu.exe ] && [ ! -x build/kemgu ]; then EXE=.exe; fi
if [ -z "${TD_DERLEYICI:-}" ]; then
    mkdir -p build
    O=$(mktemp -d build/tahliye_dongu_ust.XXXXXX)
    rc=0
    # [D-839] A3b gizli kanal SAYIMI (C ölçüm aracı, IR notu): test/tahliye/kanal.kem'in çağrı ağacında
    # 2 saklanan + 1 geçici adres dönüşümü ve 2 ham işaretçi yazımı; aynı tipe ve skaler dönüşüm sayılmaz.
    KC="${KEMGU:-build/kemgu${EXE}}"   # C derleyicisi (IR notunu yalnız o basar)
    kn=$("$KC" --llvm --tahliye test/tahliye/kanal.kem 2>/dev/null | grep '\[D-839\] tahliye: cagri agaci')
    if echo "$kn" | grep -q '2 islev, gizli kanal adayi: 2 saklanan, 1 gecici, 2 ham isaretci yazimi'; then
        echo "✓ gizli kanal sayımı: $kn" | sed 's/  ; //'
    else echo "🔴 gizli kanal sayımı beklenenden farklı: '$kn'"; rc=1; fi
    for et in C S; do
        dr="$KC"; [ "$et" = S ] && dr="build/codegen${EXE}"
        echo "== [$et] $dr"
        TD_DERLEYICI="$dr" TD_ETIKET="$et" TD_CIKTI="$O/$et.out" bash "$0" || rc=1
    done
    if [ "$rc" = 0 ]; then
        a=$(sed 's/ bayt=[0-9]* tepe=[0-9]* tahliye=[0-9]*//; s/ yukselt=[0-9]*//' "$O/C.out"); b=$(sed 's/ bayt=[0-9]* tepe=[0-9]* tahliye=[0-9]*//; s/ yukselt=[0-9]*//' "$O/S.out")
        if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "✓ C ve self --tahliye sonuçları aynı"
        else echo "🔴 C ve self --tahliye sonuçları farklı"; diff <(echo "$a") <(echo "$b"); rc=1; fi
    fi
    if [ "$rc" = 0 ]; then rm -rf "$O"; echo "✓ tahliye_dongu: TÜMÜ GEÇTİ (C + self)"; exit 0; fi
    echo "🔴 tahliye_dongu BAŞARISIZ (C + self; çıktılar $O)"; exit 1
fi
KEMGU="$TD_DERLEYICI"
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
    f=""; [ "$v" = tah ] && f=--tahliye
    "$KEMGU" --llvm $f "$FIX" > "$W/$v.ll" 2> "$W/$v.err" || { kirmizi "$v derlenemedi: $(head -3 "$W/$v.err")"; continue; }
    $CC -O0 -w -c "$W/$v.ll" -o "$W/$v.o" 2> "$W/$v.cc" || { kirmizi "$v IR derlenemedi: $(head -3 "$W/$v.cc")"; continue; }
    $CC -std=c11 -Wall -Wextra -Wpedantic -Iruntime test/test_tahliye_dongu.c "$W/$v.o" -o "$W/$v${EXE}" -lpthread 2> "$W/$v.cc" \
        || { kirmizi "$v bağlanamadı: $(head -3 "$W/$v.cc")"; continue; }
    timeout 120 "$W/$v${EXE}" 1000 4000 > "$W/$v.out" 2>&1 || kirmizi "$v koşum rc=$?"
    sed "s/^/  [$v] /" "$W/$v.out"
done
[ -s "$W/tah.out" ] && cp "$W/tah.out" "$TD_CIKTI"
if [ ! -s "$W/duz.out" ] || [ ! -s "$W/tah.out" ]; then
    echo "🔴 tahliye_dongu BAŞARISIZ: derleme/koşum (çalışma dizini $W)"; exit 1
fi
if grep -q 'kdl_tahliye\|kdl_bolge_ekle\|kdl_bolge_kullanim' "$W/duz.ll" 2>/dev/null; then
    kirmizi "bayraksız IR'da döngü bölgesi izi var"
fi
for n in 1000 4000; do
    for alan in sonuc ref dizi ham ic; do
        a=$(deger "$W/duz.out" $n $alan); b=$(deger "$W/tah.out" $n $alan)
        [ -n "$a" ] && [ "$a" = "$b" ] || kirmizi "n=$n $alan farklı (bayraksız $a, tahliye $b)"
    done
    a=$(sed -n "s/.*n=$n .*son=\(.*\)$/\1/p" "$W/duz.out"); b=$(sed -n "s/.*n=$n .*son=\(.*\)$/\1/p" "$W/tah.out")
    [ -n "$a" ] && [ "$a" = "$b" ] || kirmizi "n=$n son farklı (bayraksız '$a', tahliye '$b')"
done
# yapı: 3 döngü bölgesi (calis, dongu_ref, calis_son) + kapanışlı döngü notlu
nd=$(grep -c 'call i64 @kdl_tahliye_esik_ilk()' "$W/tah.ll"); nk=$(grep -c '; \[D-834\] tahliye: dongu kapali (f: desteksiz tip)' "$W/tah.ll")
nd=$((nd - 4))   # dongu_dizi (D-835) + calis_ham/ic_dongu/calis_ic (D-840); yapı denetimi ilk üçü sayar
# [D-838] her döngü bölgesi elle-başlık kuralını etkinleştirir (runtime bayrağı)
ne=$(grep -c 'call void @kdl_tahliye_etkinlestir()' "$W/tah.ll")
[ "$ne" = 7 ] || kirmizi "kdl_tahliye_etkinlestir çağrısı $ne (beklenen 7: her döngü bölgesinde bir)"
[ "$nd" = 3 ] && [ "$nk" = 1 ] && echo "✓ yapı: 3 döngü bölgesi + kapanışlı döngü kapalı (notlu)" \
    || kirmizi "yapı: döngü bölgesi $nd (beklenen 3), kapalı notu $nk (beklenen 1)"
# [D-840] ham yazımda yükseltme: tahliyede her turda TAM bir (yığın dışı yazım), yığın yazımı sayılmaz; bayraksızda 0
for n in 1000 4000; do
    ty=$(deger "$W/tah.out" $n yukselt); dy=$(deger "$W/duz.out" $n yukselt)
    [ "$ty" = "$n" ] && [ "$dy" = 0 ] || kirmizi "n=$n yükseltme sayısı: tahliye $ty (beklenen $n), bayraksız $dy (beklenen 0)"
done
# Ölçüt TEPE canlı blok baytı (bitişte ölçülen bayt, dönüşte serbest kalan ρ_yerel büyümesini görmez)
d1=$(deger "$W/duz.out" 1000 tepe); d4=$(deger "$W/duz.out" 4000 tepe)
t1=$(deger "$W/tah.out" 1000 tepe); t4=$(deger "$W/tah.out" 4000 tepe)
tk=$(deger "$W/tah.out" 4000 tahliye); dk=$(deger "$W/duz.out" 4000 tahliye)
if [ -n "$d1" ] && [ -n "$d4" ] && [ -n "$t1" ] && [ -n "$t4" ]; then
    [ "$d4" -ge $((3 * d1)) ] || kirmizi "bayraksız bölge büyümüyor ($d1 → $d4) — ölçüm ayırt edici değil"
    [ $((2 * t4)) -le $((3 * t1)) ] || kirmizi "tahliye ile bölge SINIRLI değil ($t1 → $t4)"
    [ "${tk:-0}" -gt 0 ] || kirmizi "tahliye hiç olmadı"
    [ "${dk:-1}" = 0 ] || kirmizi "bayraksız derlemede tahliye oldu ($dk)"
    [ "$hata" = 0 ] && echo "✓ bellek (tepe): bayraksız $d1 → $d4 bayt (büyür) · tahliye $t1 → $t4 bayt (sınırlı, $tk tahliye)"
else
    kirmizi "ölçüm okunamadı"
fi
# ASan, her turda tahliye
if $CC $ASAN_FLAGS -g -w -c "$W/tah.ll" -o "$W/tah_a.o" 2> "$W/a.cc" && \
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
        else kirmizi "ASan (eşik 0) sonuçları farklı: '$ao' / bayraksız '$do_'"; fi
    fi
else
    kirmizi "ASan derlemesi başarısız: $(head -3 "$W/a.cc")"
fi
if [ "$hata" = 0 ]; then rm -rf "$W"; echo "✓ [$TD_ETIKET] tahliye_dongu geçti"; exit 0; fi
echo "🔴 [$TD_ETIKET] tahliye_dongu BAŞARISIZ (çalışma dizini $W)"; exit 1
