#!/usr/bin/env bash
# [D-1071] BELLEK BİTİNCE PANİK. Bölge ayırma boş işaretçi dönünce dizi ve metin işlemleri sessizce boş değerle sürüyordu.
# Her program adres alanı sınırıyla koşar: çıkış 134 + `PANIK:` beklenir; 3 = yanlış değerle sürdü, 0 = bellek yetti.
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
RT="${RT:-build/kdl_runtime.o}"
for x in "$KEMGU" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
if [ "$(uname -s)" != Linux ]; then echo "ATLANDI (adres alanı sınırı yalnız Linux'ta): bellek bitti"; exit 0; fi
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/bellek_bitti") || exit 1
calisma_izle "$W"
hata=0; n=0
for p in metin dizi sayi; do
    for kip in --tahliye-yok --tahliye; do
        "$KEMGU" --llvm $kip test/bellek_bitti/$p.kem > "$W/$p.ll" && clang -O1 -w "$W/$p.ll" "$RT" -lm -lpthread -o "$W/$p" || { echo "🔴 kurulamadı: $p"; exit 2; }
        for sinir in 60000 90000 150000; do
            { (ulimit -c 0; ulimit -v $sinir; exec "$W/$p") > "$W/cikti" 2> "$W/hata"; rc=$?; } 2>/dev/null
            n=$((n+1))
            if [ $rc -ne 134 ] || ! command grep -q "^PANIK: " "$W/hata"; then
                echo "  🔴 $p $kip sınır=$sinir: çıkış $rc (134 beklenir) · $(head -c 160 "$W/hata")"; hata=1
            fi
        done
    done
done
[ $hata = 0 ] && echo "BELLEK BİTTİ OK: $n koşu panikle durdu"
exit $hata
