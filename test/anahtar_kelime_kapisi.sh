#!/usr/bin/env bash
# [D-492] Derleyicinin sözcük tablosundaki (`anahtar_tip`, selfhost/codegen.kem) HER anahtar sözcük EBNF gramerinde
# (belgeler/KEMGU_Grammar_EBNF.md) geçiyor mu? İlk koşumda sözcüklerin %39'u gramerde yoktu.
# Yalnız "sözcük gramerde GEÇİYOR mu" ölçülür; kuralın doğruluğunu parser kapıları ve dil tanımı örnekleri ölçer.
set -u
GRAMER=${GRAMER:-belgeler/KEMGU_Grammar_EBNF.md}
[ -f "$GRAMER" ] || { echo "🔴 HATA: $GRAMER yok"; exit 1; }
LISTE=$(python3 -B -X utf8 -c 'import sys; sys.path.insert(0, "tools/belge")
from dil_uret import anahtarlar
print("\n".join(ad for ad, _ in anahtarlar()))' | tr -d '\r') || { echo "🔴 HATA: sözcük tablosu okunamadı"; exit 1; }
say=$(echo "$LISTE" | grep -c .)
[ "$say" -ge 40 ] || { echo "🔴 HATA: yalnız $say anahtar sözcük çözüldü"; exit 1; }
eksik=0
for k in $LISTE; do
    grep -q -- "$k" "$GRAMER" || { echo "  🔴 gramerde YOK: $k"; eksik=$((eksik+1)); }
done
if [ "$eksik" -ne 0 ]; then
    echo "=== anahtar kelime kapısı: $eksik/$say sözcük GRAMERDE YOK (gramer dili tarif etmiyor) ==="; exit 1
fi
echo "=== anahtar kelime kapısı: $say sözcüğün tamamı gramerde geçiyor ==="
