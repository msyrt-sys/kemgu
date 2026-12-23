#!/usr/bin/env bash
# [D-813/D-1018] MODÜL ARAYÜZÜ KAPISI (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §3.3).
# Ayrık derleme `--arayuz` çıktısının yalnız imza değişince değişmesine dayanır:
#   GÖVDE: test/arayuz/govde_*.kem → arayüz `taban.kem` ile AYNI (gövde, yorum, boşluk, parametre adı, gizli öğe).
#   İMZA : test/arayuz/imza_*.kem → arayüz tabandan ve birbirinden FARKLI (her biri tek bir imza özelliğini değiştirir).
# Çıktının kendisi calistir_altin_cikti'da donuktur.
set -u
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
[ -x "$CODEGEN" ] || { echo "🔴 ikili yok: $CODEGEN"; exit 2; }
source test/calisma_dizini.sh
W=$(calisma_ac build/arayuz) || exit 1
calisma_izle "$W"
hata=0; govde=0; imza=0; d=test/arayuz
"$CODEGEN" --arayuz "$d/taban.kem" > "$W/taban" && [ "$(wc -l < "$W/taban")" -gt 1 ] || { echo "🔴 taban arayüzü üretilemedi"; exit 2; }
for f in "$d"/govde_*.kem; do
    b=$(basename "$f" .kem); govde=$((govde+1))
    if ! "$CODEGEN" --arayuz "$f" > "$W/$b" || ! cmp -s "$W/taban" "$W/$b"; then
        echo "  🔴 GÖVDE $b: arayüz tabandan FARKLI (gövde/biçim arayüze sızıyor)"; diff "$W/taban" "$W/$b" | head -4; hata=1
    fi
done
: > "$W/karmalar"
for f in "$d"/imza_*.kem; do
    b=$(basename "$f" .kem); imza=$((imza+1))
    if ! "$CODEGEN" --arayuz "$f" > "$W/$b"; then echo "  🔴 İMZA $b: üretilemedi"; hata=1; continue; fi
    if cmp -s "$W/taban" "$W/$b"; then echo "  🔴 İMZA $b: arayüz tabanla AYNI (bu imza özelliği arayüze girmiyor)"; hata=1; fi
    printf '%s %s\n' "$(md5sum < "$W/$b" | cut -c1-32)" "$b" >> "$W/karmalar"
done
for k in $(cut -d' ' -f1 "$W/karmalar" | sort | uniq -d); do
    echo "  🔴 İMZA: iki ikiz AYNI arayüzü verdi: $(command grep "^$k" "$W/karmalar" | cut -d' ' -f2 | tr '\n' ' ')"; hata=1
done
[ "$govde" -gt 1 ] && [ "$imza" -gt 1 ] || { echo "🔴 test/arayuz ikizleri eksik (govde=$govde imza=$imza)"; hata=1; }
[ "$hata" -eq 0 ] && { echo "=== modül arayüzü: gövde ikizi $govde · imza ikizi $imza ==="; exit 0; }
echo "=== modül arayüzü: BAŞARISIZ ==="; exit 2
