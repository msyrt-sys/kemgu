#!/usr/bin/env bash
# [D-751] stdlib MODÜL OLARAK içe alınabiliyor mu? (G8). D-590'dan beri gizlilik her yolda
# zorunlu ve stdlib'in hiçbir bildirimi `genel` değildi → hiçbir modül başka dosyadan
# kullanılamıyordu; kapılar bunu GÖREMİYORDU çünkü stdlib_check modül + testi `cat` ile
# birleştirir (birleşik dosyada gizlilik yoktur). Bu kapı her modülün KENDİ testini modül
# sistemi üzerinden derler: başlık = `kullan stdlib::<yol>::{ <modülün genel adları> };`
# (adlar MODÜL dosyasından okunur), gövde = test dosyası. Her örnek temiz geçmeli.
# [D-1782] kripto/* testleri birleştirme ile bağlıdır: orada modülün kendisi ve genel adlarının ithali denetlenir.
set -u
cd "$(dirname "$0")/.."
CODEGEN="${CODEGEN:-build/codegen}"
[ -x "$CODEGEN" ] || { echo "  🔴 derleyici ikilisi yok"; exit 2; }
source test/calisma_dizini.sh
W=$(calisma_ac build/_stdlib_ithal) || exit 1
calisma_izle "$W"
# MUAFİYET = AÇIK BORÇ ENVANTERİ. Satır silinince kapı onu ölçer; muaf modül
# EŞLEŞİRSE kapı uyarır ("artık geçiyor, satırı sil").
# [D-756] BOŞ: `karsilastir` (modülle aynı adlı üye, T024) ve `sonuc` (imzada seçili
# generic tip, C T011) E4m'de kapandı.
MUAF=""
gecti=0; kirmizi=0; muaf=0
for f in stdlib/*.kem stdlib/temel/*.kem; do
  m=$(basename "$f" .kem); [ "$m" = kripto ] && continue
  t="test/stdlib/test_$m.kem"; [ -f "$t" ] || { echo "  🔴 $f: testi yok"; kirmizi=$((kirmizi+1)); continue; }
  yol=$(echo "${f%.kem}" | sed 's#/#::#g')
  adlar=$(grep -oE '^genel (işlev|yapı( tekkez)?|çeşit|sabit) [^ (<:{]+' "$f" | awk '{print $NF}' | paste -sd, | sed 's/,/, /g')
  [ -n "$adlar" ] || { echo "  🔴 $f: hiç genel ad yok"; kirmizi=$((kirmizi+1)); continue; }
  { echo "kullan $yol::{ $adlar };"; cat "$t"; } > "$W/$m.kem"
  "$CODEGEN" --checkdump "$W/$m.kem" > "$W/$m.c" 2>&1; rc=$?
  em=0; for x in $MUAF; do [ "$x" = "$m" ] && em=1; done
  if [ $em -eq 1 ]; then
    if [ $rc -eq 0 ] && grep -qx "OK" "$W/$m.c"; then echo "  ⚠ $m MUAF ama artık geçiyor — MUAF satırını sil"; fi
    muaf=$((muaf+1)); continue
  fi
  # --checkdump tanı bassa da 0 döner → "OK" satırı ŞART.
  if [ $rc -ne 0 ] || ! grep -qx "OK" "$W/$m.c"; then
    echo "  🔴 $m: modül olarak içe alınamıyor (rc=$rc)"; head -3 "$W/$m.c" | sed 's/^/       codegen: /'
    kirmizi=$((kirmizi+1))
  else gecti=$((gecti+1)); fi
done
for f in $(find stdlib/kripto -name '*.kem' | LC_ALL=C sort); do
  m=kripto_$(basename "$f" .kem)
  yol=$(echo "${f%.kem}" | sed 's#/#::#g')
  adlar=$(grep -oE '^genel (işlev|yapı( tekkez)?|çeşit|sabit) [^ (<:{]+' "$f" | awk '{print $NF}' | paste -sd, | sed 's/,/, /g')
  if [ -n "$adlar" ]; then echo "kullan $yol::{ $adlar };"; else echo "kullan $yol;"; fi > "$W/$m.kem"
  echo "işlev main() -> tam32 { ver 0; }" >> "$W/$m.kem"
  "$CODEGEN" --checkdump "$W/$m.kem" > "$W/$m.c" 2>&1; rc=$?
  if [ $rc -ne 0 ] || ! grep -qx "OK" "$W/$m.c"; then
    echo "  🔴 $m: modül olarak içe alınamıyor (rc=$rc)"; head -3 "$W/$m.c" | sed 's/^/       codegen: /'
    kirmizi=$((kirmizi+1))
  else gecti=$((gecti+1)); fi
done
echo "=== stdlib modül içe alma: $gecti/$((gecti+kirmizi)) modül ($muaf muaf; test modül sistemiyle derlendi) ==="
[ $kirmizi -eq 0 ]
