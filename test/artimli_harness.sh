#!/usr/bin/env bash
# [D-825] D7e3 ARTIMLI DERLEME KAPISI — tools/kemgu_artimli.py (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md D7e3).
# Fikstür test/artimli/ (ana → orta → alt) geçici dizine kopyalanır; kopyada değişiklik yapılarak
# her adımda hangi birimin yeniden derlendiği ve ikilinin davranışı ölçülür. İki derleyici (C, self).
#   (1) temiz yapım      → dört birim DERLENDI, çıkış 42
#   (2) değişiklik yok   → hepsi ATLANDI (önbellek tutuyor)
#   (3) alt GÖVDE değişir (40 → 41) → YALNIZ alt DERLENDI, çıkış 43                           [K3]
#   (4) alt `sabit` DEĞERİ değişir (arayüz değişir; değer kullanım yerinde katlanır) → alt + onu
#       okuyanlar (orta, giriş) DERLENDI, çıkış 44 — bağımlı atlanırsa eski değer kalır, çıkış tutmaz
#   (5) jen (JENERİK — arayüzü çevrilemez, KAYNAKTAN okunur) GÖVDE değişir → jen + onu okuyanlar
#       DERLENDI, çıkış 45 — gövdeyi içe aktaran somutlaştırır; atlanırsa eski gövde kalır
#   (6) orta GÖVDE değişir → YALNIZ orta DERLENDI, çıkış 46                                   [K3]
# (3) ve (5) gövde duyarsızlığının (K3) davranışsal kanıtıdır: yanlışlıkla atlanan bir birim
# eski davranışı korurdu (çıkış tutmaz); yanlışlıkla derlenen birim DERLENDI satırında görünür.
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
[ -x "$KEMGU" ] || KEMGU="build/kemgu"
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
RT="${RT:-build/kdl_runtime.o}"
for x in "$KEMGU" "$CODEGEN" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
PY="${PYTHON:-python3}"
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/artimli") || exit 1
calisma_izle "$W"
hata=0; olcum=0
adim() {   # $1 et  $2 açıklama  $3 beklenen DERLENDI kümesi (boşlukla, sıralı)  $4 beklenen çıkış
    local et=$1 aciklama=$2 bek=$3 bekcik=$4 cc
    if [ "$et" = C ]; then cc="$KOK/$KEMGU"; else cc="$KOK/$CODEGEN"; fi
    if ! (cd "$W/$et/proje" && "$PY" "$KOK/tools/kemgu_artimli.py" --derleyici "$cc" --kemgu "$KOK/$KEMGU" \
            --runtime "$KOK/$RT" --onbellek "$W/$et/ob" --cikti "$W/$et/prog$EXE" ana.kem) > "$W/$et.out" 2> "$W/$et.err"; then
        echo "  🔴 $et $aciklama: sürücü başarısız: $(head -c 300 "$W/$et.err")"; hata=1; return
    fi
    local der
    der=$(tr -d '\r' < "$W/$et.out" | command grep '^DERLENDI ' | cut -d' ' -f2 | LC_ALL=C sort | tr '\n' ' ' | sed 's/ $//')
    local atl
    atl=$(tr -d '\r' < "$W/$et.out" | command grep -c '^ATLANDI ')
    timeout 20 "$W/$et/prog$EXE" > /dev/null 2>&1; local r=$?
    olcum=$((olcum+1))
    if [ "$der" != "$bek" ]; then
        echo "  🔴 $et $aciklama: DERLENDI [$der], beklenen [$bek]"; hata=1
    elif [ "$r" -ne "$bekcik" ]; then
        echo "  🔴 $et $aciklama: çıkış $r, beklenen $bekcik"; hata=1
    else
        echo "  ✅ $et $aciklama: DERLENDI [$der] · ATLANDI $atl · çıkış $r"
    fi
}
for et in C S; do
    mkdir -p "$W/$et/proje"
    cp test/artimli/*.kem "$W/$et/proje/"
    P="$W/$et/proje"
    adim $et "temiz yapım" "__giris__ alt jen orta" 42
    adim $et "değişiklik yok" "" 42
    sed -i 's/ver 40;/ver 41;/' "$P/alt.kem"
    adim $et "alt gövdesi (K3)" "alt" 43
    sed -i 's/ALT_EK: tam32 = 1;/ALT_EK: tam32 = 2;/' "$P/alt.kem"
    adim $et "alt sabit değeri (imza)" "__giris__ alt orta" 44
    sed -i 's/ver x + x;/ver x + x + 1;/' "$P/jen.kem"
    adim $et "jen gövdesi (kaynaktan okunan)" "__giris__ jen orta" 45
    sed -i 's/jen_ikile(0); }/jen_ikile(0) + 1; }/' "$P/orta.kem"
    adim $et "orta gövdesi (K3)" "orta" 46
done
if [ "$hata" -eq 0 ]; then
    echo "=== artımlı derleme: $olcum adım (C + self) · gövde değişikliği bağımlıları yeniden derletmiyor (K3) ==="
    exit 0
fi
echo "=== artımlı derleme: BAŞARISIZ ==="
exit 2
