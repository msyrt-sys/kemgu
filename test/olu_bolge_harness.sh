#!/usr/bin/env bash
# [D-827] E4e ÖLÜ BÖLGE KAPISI (C). Tahsis etmeyen işlev çağrı başına bölge açıp kapatmamalı
# (Codex profili D-739: `oku_le32` 9,3 M çağrı); kullanan işlev açmalı. İşlev başına
# `call ptr @kdl_bolge_olustur()` sayılır + program çalıştırılır (davranış korunur).
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
[ -x "$KEMGU" ] || KEMGU="build/kemgu"
RT="${RT:-build/kdl_runtime.o}"
for x in "$KEMGU" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/olu_bolge") || exit 1
calisma_izle "$W"
hata=0
"$KEMGU" --llvm test/olu_bolge/fikstur.kem > "$W/f.ll" || { echo "🔴 derlenemedi"; exit 2; }
tr -d '\r' < "$W/f.ll" | awk '/^define/{ad=$0; sub(/\(.*/, "", ad); sub(/.*@/, "", ad); n[ad]=0} /call ptr @kdl_bolge_olustur\(\)/{n[ad]++} END{for (a in n) print a, n[a]}' | LC_ALL=C sort > "$W/sayim"
for bek in "topla 0" "dongulu 0" "uzun 0" "dizili 1" "main 0"; do
    if ! command grep -qx "$bek" "$W/sayim"; then
        echo "  🔴 '$bek' bekleniyor, ölçülen: $(command grep "^${bek% *} " "$W/sayim" || echo yok)"; hata=1
    fi
done
clang -O0 -w "$W/f.ll" "$RT" -o "$W/f$EXE" || { echo "🔴 bağlanamadı"; exit 2; }
# [D-1031] Skaler çağrı: çağrılan (geçişli) `%rho` okumuyorsa çağıran bölge açmaz; okuyorsa açar. İki kipte de.
for kip in --tahliye-yok --tahliye; do
    m=0; [ "$kip" = --tahliye ] && m=1   # metin yerleşikleri `%rho`dan yalnız tahliye kipinde ayırır
    "$KEMGU" --llvm $kip test/olu_bolge/cagri_skaler.kem > "$W/c.ll" || { echo "🔴 cagri_skaler derlenemedi ($kip)"; exit 2; }
    tr -d '\r' < "$W/c.ll" | awk '/^define/{ad=$0; sub(/\(.*/, "", ad); sub(/.*@/, "", ad); n[ad]=0} /call ptr @kdl_bolge_olustur\(\)/{n[ad]++} END{for (a in n) print a, n[a]}' > "$W/sayimc"
    for bek in "kare 0" "zincir 0" "oku 0" "dongude 0" "ic.ikiz 0" "modulde 0" "uret 1" "fib 0" "uretici 0" "ic.kopya 1" "modul_uretici 1" "lit_c 1" "uzn_c $m" "main 1"; do
        if ! command grep -qx "$bek" "$W/sayimc"; then
            echo "  🔴 cagri_skaler ($kip) '$bek' bekleniyor, ölçülen: $(command grep "^${bek% *} " "$W/sayimc" || echo yok)"; hata=1
        fi
    done
    clang -O0 -w "$W/c.ll" "$RT" -o "$W/c$EXE" || { echo "🔴 cagri_skaler bağlanamadı ($kip)"; exit 2; }
    "$W/c$EXE"; r=$?
    [ "$r" -eq 42 ] || { echo "  🔴 cagri_skaler ($kip) çıkış $r, beklenen 42"; hata=1; }
done
# Belirteç sınırı: `main`de ρ_yerel `%1`, gövdede `%10`… var (bkz. main_tahsissiz.kem).
"$KEMGU" --llvm test/olu_bolge/main_tahsissiz.kem > "$W/m.ll" || { echo "🔴 main_tahsissiz derlenemedi"; exit 2; }
mb=$(tr -d '\r' < "$W/m.ll" | command grep -c 'call ptr @kdl_bolge_olustur()')
[ "$mb" -eq 0 ] || { echo "  🔴 main_tahsissiz: bölge açılıyor ($mb) — kullanım sayımı belirteç sınırını gözetmiyor"; hata=1; }
"$W/f$EXE"; r=$?
[ "$r" -eq 42 ] || { echo "  🔴 çıkış $r, beklenen 42"; hata=1; }
if [ "$hata" -eq 0 ]; then
    echo "=== ölü bölge: tahsissiz işlev bölge açmıyor, kullanan açıyor (5 işlev + belirteç sınırı + skaler çağrı 14 işlev × 2 kip), çıkış 42 ==="
    exit 0
fi
echo "=== ölü bölge: BAŞARISIZ ==="
exit 2
