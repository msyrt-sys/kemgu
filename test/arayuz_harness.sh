#!/usr/bin/env bash
# [D-813] D7a MODÜL ARAYÜZÜ KAPISI — C ↔ self (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §3.3).
#
# `--arayuz` modülün `genel` öğelerinin imzalarını satır/sekme biçiminde basar. Ayrık derleme
# (D7e) bu çıktının iki özelliğine dayanacak: iki derleyicide AYNI olması ve yalnız imza
# değişince değişmesi. Üç ölçüm:
#   (1) PARİTE   : her depo `.kem` dosyasında C ve self çıktısı (ve çıkış kodu) BAYT BAYT aynı.
#                  En az bir dosyada kayıt olmalı (boş çıktıların eşitliği kanıt DEĞİL).
#   (2) GÖVDE    : test/arayuz/govde_*.kem → arayüz `taban.kem` ile AYNI (gövde, yorum, boşluk,
#                  parametre adı, gizli öğe değişikliği arayüzü etkilememeli).
#   (3) İMZA     : test/arayuz/imza_*.kem → arayüz tabandan FARKLI ve imza ikizleri birbirinden
#                  FARKLI (her biri tek bir imza özelliğini değiştirir; biri tabana eşit kalırsa o
#                  özellik arayüze girmiyor demektir).
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
[ -x "$KEMGU" ] || KEMGU="build/kemgu"
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
for x in "$KEMGU" "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 ikili yok: $x"; exit 2; }; done
source test/calisma_dizini.sh
W=$(calisma_ac build/arayuz) || exit 1
calisma_izle "$W"
hata=0

# (1) PARİTE — yalnız depo dosyaları; `-z`/`xargs -0` ASCII dışı yollar için ŞART (D-807).
git ls-files -z '*.kem' 2>/dev/null | xargs -0 -n1 echo > "$W/liste"
n=0; kayitli=0
while IFS= read -r f; do
    timeout 30 "$KEMGU" --arayuz "$f" > "$W/c" 2>/dev/null; rc1=$?
    timeout 60 "$CODEGEN" --arayuz "$f" > "$W/s" 2>/dev/null; rc2=$?
    n=$((n+1))
    if [ "$rc1" -eq 124 ] || [ "$rc2" -eq 124 ]; then echo "  🔴 ZAMAN AŞIMI $f (C=$rc1 self=$rc2)"; hata=1; continue; fi
    if [ "$rc1" -ne "$rc2" ]; then echo "  🔴 ÇIKIŞ KODU $f: C=$rc1 self=$rc2"; hata=1; continue; fi
    if ! cmp -s "$W/c" "$W/s"; then
        echo "  🔴 PARİTE $f"; diff "$W/c" "$W/s" | head -4; hata=1; continue
    fi
    [ "$rc1" -eq 0 ] && [ "$(wc -l < "$W/c")" -gt 1 ] && kayitli=$((kayitli+1))
done < "$W/liste"
[ "$n" -gt 0 ] || { echo "🔴 PARİTE: hiç dosya ölçülmedi"; hata=1; }
[ "$kayitli" -gt 0 ] || { echo "🔴 PARİTE: hiçbir dosya kayıt üretmedi — eşitlik kanıt değil"; hata=1; }

# (2)+(3) — taban ve ikizler, İKİ derleyicide ayrı ayrı.
d=test/arayuz
[ -f "$d/taban.kem" ] || { echo "🔴 $d/taban.kem yok"; exit 2; }
govde=0; imza=0
for et in C S; do
    cc="$KEMGU"; [ "$et" = S ] && cc="$CODEGEN"
    "$cc" --arayuz "$d/taban.kem" > "$W/$et.taban" || { echo "  🔴 $et taban üretilemedi"; hata=1; continue; }
    for f in "$d"/govde_*.kem; do
        [ -f "$f" ] || continue
        b=$(basename "$f" .kem)
        if ! "$cc" --arayuz "$f" > "$W/$et.$b" || ! cmp -s "$W/$et.taban" "$W/$et.$b"; then
            echo "  🔴 $et GÖVDE $b: arayüz tabandan FARKLI (gövde/biçim arayüze sızıyor)"
            diff "$W/$et.taban" "$W/$et.$b" | head -4; hata=1
        fi
        [ "$et" = C ] && govde=$((govde+1))
    done
    : > "$W/$et.imza_karmalari"
    for f in "$d"/imza_*.kem; do
        [ -f "$f" ] || continue
        b=$(basename "$f" .kem)
        if ! "$cc" --arayuz "$f" > "$W/$et.$b"; then echo "  🔴 $et İMZA $b: üretilemedi"; hata=1; continue; fi
        if cmp -s "$W/$et.taban" "$W/$et.$b"; then
            echo "  🔴 $et İMZA $b: arayüz tabanla AYNI (bu imza özelliği arayüze girmiyor)"; hata=1
        fi
        printf '%s %s\n' "$(md5sum < "$W/$et.$b" | cut -c1-32)" "$b" >> "$W/$et.imza_karmalari"
        [ "$et" = C ] && imza=$((imza+1))
    done
    tek=$(cut -d' ' -f1 "$W/$et.imza_karmalari" | sort | uniq -d | head -1)
    if [ -n "$tek" ]; then
        echo "  🔴 $et İMZA: iki ikiz AYNI arayüzü verdi: $(command grep "^$tek" "$W/$et.imza_karmalari" | cut -d' ' -f2 | tr '\n' ' ')"; hata=1
    fi
done
[ "$govde" -gt 0 ] && [ "$imza" -gt 0 ] || { echo "🔴 test/arayuz ikizleri eksik (govde=$govde imza=$imza)"; hata=1; }

if [ "$hata" -eq 0 ]; then
    echo "=== modül arayüzü: parite $n dosya ($kayitli kayıtlı) · gövde ikizi $govde · imza ikizi $imza (C + self) ==="
    exit 0
fi
echo "=== modül arayüzü: BAŞARISIZ ==="
exit 2
