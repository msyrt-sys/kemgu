#!/usr/bin/env bash
# [D-813/D-1018] MODÜL ARAYÜZÜ KAPISI (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §3.3).
# Ayrık derleme `--arayuz` çıktısının yalnız imza değişince değişmesine dayanır:
#   GÖVDE: test/arayuz/govde_*.kem → arayüz `taban.kem` ile AYNI (gövde, yorum, boşluk, parametre adı, gizli öğe).
#   İMZA : test/arayuz/imza_*.kem → arayüz tabandan ve birbirinden FARKLI (her biri tek bir imza özelliğini değiştirir).
#   GÖREV: test/arayuz/gorev.beklenen → test/moduller/ana_d12* yalnız arayüzlerle derlenince beklenen tanılar.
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
# [D-1210] Görev başlatan işlev kaç modül ötede olursa olsun tanı ARAYÜZDEN de aynıdır. Kaynaklar $W/yok'ta yoktur: yalnız .kemi okunur.
gorev=0; mkdir -p "$W/ay/d1210_dizin" "$W/yok"
for f in test/moduller/d1210_*.kem test/moduller/d1259_*.kem test/moduller/d1267_*.kem test/moduller/d1280_*.kem test/moduller/d1308_*.kem test/moduller/d1332_*.kem test/moduller/d1933_*.kem test/moduller/d1934_[ab].kem test/moduller/d1210_dizin/*.kem; do
    m=${f#test/moduller/}; "$CODEGEN" --arayuz "$f" > "$W/ay/${m%.kem}.kemi" || { echo "  🔴 GÖREV $m: arayüz üretilemedi"; hata=1; }
done
while IFS=$'\t' read -r b bek; do
    gorev=$((gorev+1)); cp "test/moduller/$b.kem" "$W/yok/"
    if command grep -q "JENERIK" "$W/ay/d1210_alt.kemi"; then cp test/moduller/d1210_alt.kem "$W/yok/"; fi   # generic ve `uygula` kaynaktan okunur
    ol=$("$CODEGEN" --checkdump --arayuz-dizini "$W/ay" "$W/yok/$b.kem" | tr '\t\n' ': ')
    [ "$ol" = "$bek " ] || { echo "  🔴 GÖREV $b: beklenen '$bek', olan '$ol'"; hata=1; }
done < "$d/gorev.beklenen"
# [D-1280] Kaynak yanındaysa gövde ondan okunur: tanı kaynaktan denetimle aynıdır ve kaynak, girdi listesinde görünür (artımlı araç).
for b in ana_d1280_hata ana_d1280 ana_d1280_adas ana_d1308_hata ana_d1308 ana_d1332_hata ana_d1332_alan_hata; do
    x=$("$CODEGEN" --checkdump "test/moduller/$b.kem"); y=$("$CODEGEN" --checkdump --arayuz-dizini "$W/ay" "test/moduller/$b.kem")
    [ "$x" = "$y" ] || { echo "  🔴 GÖREV $b: kaynaktan '$x', arayüzle '$y'"; hata=1; }
    "$CODEGEN" --bagimliliklar --arayuz-dizini "$W/ay" "test/moduller/$b.kem" | command grep -q "arayuz$" && { echo "  🔴 GÖREV $b: kaynağı okunan modül girdi listesinde arayüz"; hata=1; }
done
# [D-1332] Görev başlatan işlev değeri `f(d, d)`ye ulaşıyorsa L002, ulaşmıyorsa tanı yok.
x=$("$CODEGEN" --checkdump --arayuz-dizini "$W/ay" test/moduller/ana_d1332.kem); [ "$x" = OK ] || { echo "  🔴 GÖREV ana_d1332: arayüzle '$x'"; hata=1; }
x=$("$CODEGEN" --checkdump --arayuz-dizini "$W/ay" test/moduller/ana_d1332_hata.kem); case "$x" in *L002*) ;; *) echo "  🔴 GÖREV ana_d1332_hata: L002 yok ('$x')"; hata=1 ;; esac
x=$("$CODEGEN" --bagimliliklar --arayuz-dizini "$W/ay" test/moduller/ana_d1332_dar.kem | command grep -c "arayuz$"); [ "$x" -eq 2 ] || { echo "  🔴 GÖREV ana_d1332_dar: arayüzden okunan modül $x (beklenen 2)"; hata=1; }
[ "$gorev" -gt 5 ] || { echo "🔴 test/arayuz/gorev.beklenen eksik ($gorev)"; hata=1; }
[ "$govde" -gt 1 ] && [ "$imza" -gt 1 ] || { echo "🔴 test/arayuz ikizleri eksik (govde=$govde imza=$imza)"; hata=1; }
[ "$hata" -eq 0 ] && { echo "=== modül arayüzü: gövde ikizi $govde · imza ikizi $imza · arayüzden görev tanısı $gorev ==="; exit 0; }
echo "=== modül arayüzü: BAŞARISIZ ==="; exit 2
