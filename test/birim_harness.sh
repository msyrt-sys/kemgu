#!/usr/bin/env bash
# [D-820] D7e1 AYRI BİRİM KAPISI (K5) — belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2 K5.
#
# Aynı program İKİ yoldan derlenir ve AYNI davranmalıdır:
#   TEK   : `kemgu --llvm ana.kem` (kaynak birleştirme; tüm modül gövdeleri tek IR'da)
#   BİRİM : `--bagimliliklar` listesindeki her modül `--llvm --birim-modul <yol> <dosya>` ile
#           kendi IR'ına; ana dosya `--llvm --birim` ile (modüller yalnız `declare`); hepsi bağlanır.
# Ölçümler (dosya başına):
#   (1) iki yol da derlenir ve bağlanır (bağlama hatası = eksik/çift sembol),
#   (2) çıkış kodu + stdout AYNI,
#   (3) `define` AD kümesi AYNI (lambda adları birim başına numaralandığı için dışarıda; birimde
#       bir ad iki kez tanımlıysa yalnız `linkonce_odr` jenerik örnek olabilir),
#   (4) BİRİM yolunda ana IR'da içe aktarılan modülün en az bir `declare`'ı var (bayrak
#       ateşlenmezse (2) ve (3) tek yolu kendisiyle karşılaştırır — kanıt DEĞİL).
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
[ -x "$KEMGU" ] || KEMGU="build/kemgu"
[ -x "$KEMGU" ] || { echo "🔴 ikili yok: $KEMGU"; exit 2; }
RT="${RT:-build/kdl_runtime.o}"
[ -f "$RT" ] || { echo "🔴 runtime nesnesi yok: $RT"; exit 2; }
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/birim") || exit 1
calisma_izle "$W"
hata=0; n=0; bildirimli=0
adlar() { command grep -hoE '^define [^@]*@[^ (]+' "$@" | sed -E 's/.*@//' | command grep -v '^lambda' ; }
dizin=test/moduller
cd "$dizin" || exit 2
for f in *.kem; do
    command grep -q "işlev main" "$f" || continue
    b=$(basename "$f" .kem)
    # Tip hatasıyla reddedilen negatif fikstürler bu kapının konusu değil (ikisi de IR üretmez).
    "$KOK/$KEMGU" --llvm "$f" > "$W/$b.tek.ll" 2>/dev/null || continue
    n=$((n+1))
    if ! "$KOK/$KEMGU" --bagimliliklar "$f" > "$W/$b.dep" 2>/dev/null; then
        echo "  🔴 $b: --bagimliliklar başarısız"; hata=1; continue
    fi
    lls=()
    ok=1; i=0
    while IFS=$'\t' read -r yol dosya; do
        [ -n "$yol" ] || continue
        i=$((i+1))
        if ! "$KOK/$KEMGU" --llvm --birim-modul "$yol" "$dosya" > "$W/$b.m$i.ll" 2> "$W/$b.m$i.err"; then
            echo "  🔴 $b: modül birimi derlenemedi ($yol $dosya): $(head -c 200 "$W/$b.m$i.err")"; ok=0; break
        fi
        lls+=("$W/$b.m$i.ll")
    done < "$W/$b.dep"
    [ "$ok" -eq 1 ] || { hata=1; continue; }
    if ! "$KOK/$KEMGU" --llvm --birim "$f" > "$W/$b.ana.ll" 2> "$W/$b.ana.err"; then
        echo "  🔴 $b: ana birim derlenemedi: $(head -c 200 "$W/$b.ana.err")"; hata=1; continue
    fi
    if [ "$i" -gt 0 ]; then
        if command grep -q "^declare [^@]*@[^ (]*\." "$W/$b.ana.ll"; then bildirimli=$((bildirimli+1));
        else echo "  🔴 $b: $i modül var ama ana birimde modül 'declare'ı YOK (--birim ateşlenmedi)"; hata=1; continue; fi
    fi
    if ! clang -O0 -w "$W/$b.tek.ll" "$KOK/$RT" -o "$W/$b.tek$EXE" 2> "$W/$b.tek.lerr"; then
        echo "  🔴 $b: TEK bağlanamadı: $(head -c 200 "$W/$b.tek.lerr")"; hata=1; continue
    fi
    if ! clang -O0 -w "${lls[@]}" "$W/$b.ana.ll" "$KOK/$RT" -o "$W/$b.birim$EXE" 2> "$W/$b.birim.lerr"; then
        echo "  🔴 $b: BİRİM bağlanamadı: $(command grep -m2 -E 'error|undefined|multiple' "$W/$b.birim.lerr" | tr '\n' ' ' | head -c 300)"; hata=1; continue
    fi
    timeout 20 "$W/$b.tek$EXE" > "$W/$b.tek.out" 2>&1; r1=$?
    timeout 20 "$W/$b.birim$EXE" > "$W/$b.birim.out" 2>&1; r2=$?
    if [ "$r1" -ne "$r2" ]; then echo "  🔴 $b: çıkış TEK=$r1 BİRİM=$r2"; hata=1; continue; fi
    if ! cmp -s "$W/$b.tek.out" "$W/$b.birim.out"; then echo "  🔴 $b: stdout FARKLI"; diff "$W/$b.tek.out" "$W/$b.birim.out" | head -4; hata=1; continue; fi
    adlar "$W/$b.tek.ll" | sort -u > "$W/$b.tek.ad"
    adlar "${lls[@]}" "$W/$b.ana.ll" | sort -u > "$W/$b.birim.ad"
    if ! cmp -s "$W/$b.tek.ad" "$W/$b.birim.ad"; then
        echo "  🔴 $b: define AD kümesi FARKLI"; diff "$W/$b.tek.ad" "$W/$b.birim.ad" | head -6; hata=1; continue
    fi
    cift=$(command grep -hoE '^define [^@]*@[^ (]+' "${lls[@]}" "$W/$b.ana.ll" | command grep -v 'linkonce_odr' | sed -E 's/.*@//' | command grep -v '^lambda' | sort | uniq -d | head -1)
    if [ -n "$cift" ]; then echo "  🔴 $b: '$cift' iki birimde güçlü tanımlı"; hata=1; continue; fi
done
cd "$KOK" || exit 2
[ "$n" -gt 0 ] || { echo "🔴 hiç program ölçülmedi"; hata=1; }
[ "$bildirimli" -gt 0 ] || { echo "🔴 hiçbir programda modül bildirimi yok — kapı kanıt değil"; hata=1; }
if [ "$hata" -eq 0 ]; then
    echo "=== ayrı birim (K5): $n program TEK = BİRİM (çıkış + stdout + define kümesi; $bildirimli modüllü) ==="
    exit 0
fi
echo "=== ayrı birim (K5): BAŞARISIZ ==="
exit 2
