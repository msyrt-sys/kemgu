#!/usr/bin/env bash
# [D-919 → D-926] D7c2 alan gizliliği kapısı. 2. adım (D-926): yapı alanları VARSAYILAN gizli — `genel`
# işaretsiz alana modül DIŞINDAN erişim (okuma, yapı literali, yapı deseni) T045 HATASI (eskiden U045
# uyarısıydı). Modül İÇİ erişim ve `genel` alan serbest. Hata metni yapı ve alan adını taşımaz (T045 ortak);
# konumlar C ile self arasında checker_diff'te ayrıca birebir denetlenir.
set -u
EXE=${EXE=}
[ -z "$EXE" ] && [ -f build/kemgu.exe ] && EXE=.exe
KEMGU=${KEMGU:-$(pwd)/build/kemgu${EXE}}
[ -x "$KEMGU" ] || { echo "🔴 $KEMGU yok"; exit 2; }
cd test/moduller || exit 2
fail=0
"$KEMGU" --check ana_alan_uyari.kem >/dev/null 2>&1; rc=$?
[ $rc -eq 1 ] || { echo "🔴 --check rc=$rc (T045 hata olmalı → 1)"; fail=1; }
d=$("$KEMGU" --checkdump ana_alan_uyari.kem 2>/dev/null | tr -d '\r' | tr '\n' ' ')   # Windows: CRLF
[ "$d" = "T045	6	42 T045	7	17 T045	8	19 " ] || { echo "🔴 T045 konumları beklenmedik: [$d] (beklenen 6:42 7:17 8:19)"; fail=1; }
m=$("$KEMGU" --checkdump uy_mod.kem 2>/dev/null | tr -d '\r')
[ "$m" = "OK" ] || { echo "🔴 modül İÇİ erişim reddedildi: $m"; fail=1; }
e=$("$KEMGU" --check ana_alan_uyari.kem 2>&1 >/dev/null)
printf '%s\n' "$e" | grep -q 'uyari\[' && { echo "🔴 eski U045 uyarısı hâlâ basılıyor"; fail=1; }
# [G48] İçe aktarılan modülün GÖVDE tanısı modülün dosya adıyla (satır/sütun ve kod satırı da ondan).
# Eskiden ana dosyanın adı + modülün satırı basılıyordu (yanlış konum). checkdump değişmez (T001 3 5).
g=$("$KEMGU" --check ana_g48_konum.kem 2>&1 >/dev/null | tr -d '\r')
printf '%s\n' "$g" | grep -qE -- '--> (\./)?g48_mod\.kem:3:5' || { echo "🔴 G48: modül gövde tanısı modül dosyasıyla basılmıyor: $(printf '%s' "$g" | grep -- '-->')"; fail=1; }
printf '%s\n' "$g" | grep -q 'değişken x: tam32 = "a";' || { echo "🔴 G48: kod satırı modülün kaynağından değil"; fail=1; }
[ $fail -eq 0 ] || exit 2
echo "=== alan gizliliği (D7c2 2. adım): T045 3/3 site, modül içi ve \`genel\` serbest · G48 modül tanı konumu ==="
