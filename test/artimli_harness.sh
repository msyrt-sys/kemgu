#!/usr/bin/env bash
# [D-825] D7e3 ARTIMLI DERLEME KAPISI — tools/kemgu_artimli.py (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md D7e3).
# Fikstür test/artimli/ (ana → orta → alt) geçici dizine kopyalanır; kopyada değişiklik yapılarak
# her adımda hangi birimin yeniden derlendiği ve ikilinin davranışı ölçülür.
#   (1) temiz yapım      → dört birim DERLENDI, çıkış 42
#   (2) değişiklik yok   → hepsi ATLANDI (önbellek tutuyor)
#   (3) alt GÖVDE değişir (40 → 41) → YALNIZ alt DERLENDI, çıkış 43                           [K3]
#   (4) alt `sabit` DEĞERİ değişir (arayüz değişir; değer kullanım yerinde katlanır) → alt + onu
#       okuyanlar (orta, giriş) DERLENDI, çıkış 44 — bağımlı atlanırsa eski değer kalır, çıkış tutmaz
#   (5) jen (JENERİK — arayüzü çevrilemez, KAYNAKTAN okunur) GÖVDE değişir → jen + onu okuyanlar
#       DERLENDI, çıkış 45 — gövdeyi içe aktaran somutlaştırır; atlanırsa eski gövde kalır
#   (6) orta GÖVDE değişir → YALNIZ orta DERLENDI, çıkış 46                                   [K3]
#   (7) `--tahliye-yok` seçilir → hepsi DERLENDI, aynı önbellekte; tekrarı ATLANDI  [D-1066]
# (3) ve (5) gövde duyarsızlığının (K3) davranışsal kanıtıdır: yanlışlıkla atlanan bir birim
# eski davranışı korurdu (çıkış tutmaz); yanlışlıkla derlenen birim DERLENDI satırında görünür.
set -u
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
RT="${RT:-build/kdl_runtime.o}"
for x in "$CODEGEN" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
PY="${PYTHON:-python3}"
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/artimli") || exit 1
calisma_izle "$W"
hata=0; olcum=0; EK=""
adim() {   # $1 açıklama  $2 beklenen DERLENDI kümesi (boşlukla, sıralı)  $3 beklenen çıkış
    local aciklama=$1 bek=$2 bekcik=$3 cc="$KOK/$CODEGEN"
    if ! (cd "$W/proje" && "$PY" "$KOK/tools/kemgu_artimli.py" --derleyici "$cc" --kemgu "$cc" \
            --runtime "$KOK/$RT" --onbellek "$W/ob" --cikti "$W/prog$EXE" $EK ana.kem) > "$W/surucu.out" 2> "$W/surucu.err"; then
        echo "  🔴 $aciklama: sürücü başarısız: $(head -c 300 "$W/surucu.err")"; hata=1; return
    fi
    local der
    der=$(tr -d '\r' < "$W/surucu.out" | command grep '^DERLENDI ' | cut -d' ' -f2 | LC_ALL=C sort | tr '\n' ' ' | sed 's/ $//')
    local atl
    atl=$(tr -d '\r' < "$W/surucu.out" | command grep -c '^ATLANDI ')
    timeout 20 "$W/prog$EXE" > /dev/null 2>&1; local r=$?
    olcum=$((olcum+1))
    if [ "$der" != "$bek" ]; then
        echo "  🔴 $aciklama: DERLENDI [$der], beklenen [$bek]"; hata=1
    elif [ "$r" -ne "$bekcik" ]; then
        echo "  🔴 $aciklama: çıkış $r, beklenen $bekcik"; hata=1
    else
        echo "  ✅ $aciklama: DERLENDI [$der] · ATLANDI $atl · çıkış $r"
    fi
}
mkdir -p "$W/proje"
cp test/artimli/*.kem "$W/proje/"
P="$W/proje"
adim "temiz yapım" "__giris__ alt jen orta" 42
adim "değişiklik yok" "" 42
sed -i 's/ver 40;/ver 41;/' "$P/alt.kem"
adim "alt gövdesi (K3)" "alt" 43
sed -i 's/ALT_EK: tam32 = 1;/ALT_EK: tam32 = 2;/' "$P/alt.kem"
adim "alt sabit değeri (imza)" "__giris__ alt orta" 44
sed -i 's/ver x + x;/ver x + x + 1;/' "$P/jen.kem"
adim "jen gövdesi (kaynaktan okunan)" "__giris__ jen orta" 45
sed -i 's/jen_ikile(0); }/jen_ikile(0) + 1; }/' "$P/orta.kem"
adim "orta gövdesi (K3)" "orta" 46
EK=--tahliye-yok
adim "--tahliye-yok (bayrak girdi karmasında)" "__giris__ alt jen orta" 46
adim "--tahliye-yok, değişiklik yok" "" 46
# [D-1069] Modülün kimliği dosyasıdır: iki yoldan alınan modül tek birimdir; ayrı derlemede iki ad gerektiren karışım sessiz kopya değil hatadır.
artimli() { "$PY" tools/kemgu_artimli.py --derleyici "$CODEGEN" --kemgu "$CODEGEN" --runtime "$RT" --onbellek "$W/ob_$1" --cikti "$W/$1$EXE" "$2" > "$W/surucu.out" 2> "$W/surucu.err"; }
r=-1; if artimli ucyol test/moduller/ana_d1069_uc_yol.kem; then timeout 20 "$W/ucyol$EXE" > /dev/null 2>&1; r=$?; fi
olcum=$((olcum+1)); [ "$r" -eq 75 ] || { echo "  🔴 iki yoldan alınan modül: çıkış $r, beklenen 75"; hata=1; }
if artimli kok test/ornekler/d1069_kok.kem || ! command grep -q "iki ayri yolla aliniyor" "$W/surucu.err"; then
    echo "  🔴 komşu ve kök yolu karışımı ayrı derlemede söylenmedi"; hata=1
fi
olcum=$((olcum+1))
if [ "$hata" -eq 0 ]; then
    echo "=== artımlı derleme: $olcum adım · gövde değişikliği bağımlıları yeniden derletmiyor (K3) ==="
    exit 0
fi
echo "=== artımlı derleme: BAŞARISIZ ==="
exit 2
