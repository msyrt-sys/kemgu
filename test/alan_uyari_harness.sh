#!/usr/bin/env bash
# [D-919] D7c2 1. adım kapısı: SAYDAM yapının `genel` işaretsiz alanına modül DIŞINDAN
# erişim U045 UYARISI alır — ÖLÜMCÜL DEĞİL (çıkış 0, "OK"), --checkdump'a GİRMEZ
# (self --check paritesi; self içe aktarılan işlevin `eşleş` bağlamasının tipini her yerde
# bilmiyor, LOOP G46), --llvm'de hiç basılmaz (derleme günlüğü gürültüsü yok).
set -u
EXE=${EXE=}
[ -z "$EXE" ] && [ -f build/kemgu.exe ] && EXE=.exe
KEMGU=${KEMGU:-$(pwd)/build/kemgu${EXE}}
[ -x "$KEMGU" ] || { echo "🔴 $KEMGU yok"; exit 2; }
cd test/moduller || exit 2
fail=0
err=$("$KEMGU" --check ana_alan_uyari.kem 2>&1 >/dev/null); rc=$?
[ $rc -eq 0 ] || { echo "🔴 --check rc=$rc (uyarı ölümcül olmamalı)"; fail=1; }
konum=$(printf '%s\n' "$err" | grep -A1 '^uyari\[U045\]' | grep -o 'ana_alan_uyari.kem:[0-9]*:[0-9]*' | tr '\n' ' ')
[ "$konum" = "ana_alan_uyari.kem:6:42 ana_alan_uyari.kem:7:17 ana_alan_uyari.kem:8:19 " ] \
    || { echo "🔴 U045 konumları beklenmedik: [$konum] (beklenen 6:42 7:17 8:19)"; fail=1; }
[ "$(printf '%s\n' "$err" | grep -c "^uyari\[U045\]: yapi alani 'genel' degil: Kutu\.gizli;")" = 3 ] \
    || { echo "🔴 U045 metni yapi.alan adini (Kutu.gizli) tasimiyor [D-920]"; fail=1; }
printf '%s\n' "$err" | grep -q '^hata\[' && { echo "🔴 stderr'de hata[...] var"; fail=1; }
d=$("$KEMGU" --checkdump ana_alan_uyari.kem 2>/dev/null)
[ "$d" = "OK" ] || { echo "🔴 --checkdump OK değil: $d"; fail=1; }
m=$("$KEMGU" --check uy_mod.kem 2>&1 >/dev/null)
printf '%s\n' "$m" | grep -q 'uyari\[' && { echo "🔴 modül İÇİ erişim uyarı aldı"; fail=1; }
l=$("$KEMGU" --llvm ana_alan_uyari.kem 2>&1 >/dev/null)
printf '%s\n' "$l" | grep -q 'uyari\[' && { echo "🔴 --llvm uyarı bastı"; fail=1; }
[ $fail -eq 0 ] || exit 2
echo "=== alan uyarısı (D7c2 1. adım): U045 3/3 site, ölümcül değil, dump/--llvm temiz ==="
