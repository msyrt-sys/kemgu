#!/usr/bin/env bash
# [D-820] D7e1 AYRI BİRİM KAPISI (K5) — belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2 K5.
# [D-821] D7e1s: iki derleyici + KARIŞIK bağlama (A3 bağlama-adı/ABI sözleşmesinin ölçüsü).
#
# Aynı program birden çok yoldan derlenir ve AYNI davranmalıdır:
#   TEK(X)    : `X --llvm ana.kem` (kaynak birleştirme; tüm modül gövdeleri tek IR'da)
#   BİRİM(M,A): `--bagimliliklar` (C) listesindeki her modül M derleyicisinde
#               `--llvm --birim-modul <yol> <dosya>`, ana dosya A derleyicisinde `--llvm --birim`;
#               hepsi tek ikiliye bağlanır. M,A ∈ {C, S(self)} → CC · SS · CS · SC.
# Ölçümler (dosya başına):
#   (1) her yol derlenir ve bağlanır (bağlama hatası = eksik/çift sembol ya da ad/ABI ayrışması),
#   (2) çıkış kodu + stdout TEK(C) ile AYNI (TEK(S) ve dört birim yapılandırması),
#   (3) aynı derleyicinin birimli yolu kendi TEK'iyle aynı `define` AD kümesini verir (lambda adları
#       birim başına numaralandığı için dışarıda; güçlü tanım iki birimde olamaz — yalnız
#       `linkonce_odr` jenerik örnek). Kümeler derleyiciler ARASINDA karşılaştırılmaz: self jenerik
#       taban gövdelerini de yayar (D-401, K4).
#   (4) ana birimde içe aktarılan modülün en az bir `declare`'ı var (bayrak ateşlenmezse (2)-(3)
#       tek yolu kendisiyle karşılaştırır — kanıt DEĞİL).
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
[ -x "$KEMGU" ] || KEMGU="build/kemgu"
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
for x in "$KEMGU" "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 ikili yok: $x"; exit 2; }; done
RT="${RT:-build/kdl_runtime.o}"
[ -f "$RT" ] || { echo "🔴 runtime nesnesi yok: $RT"; exit 2; }
KOK=$(pwd)
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/birim") || exit 1
calisma_izle "$W"
hata=0; n=0; bildirimli=0; baglama=0
adlar() { command grep -hoE '^define [^@]*@[^ (]+' "$@" | sed -E 's/.*@//' | command grep -v '^lambda' ; }
cc_yol() { if [ "$1" = C ]; then printf '%s' "$KOK/$KEMGU"; else printf '%s' "$KOK/$CODEGEN"; fi; }
cd test/moduller || exit 2
for f in *.kem; do
    command grep -q "işlev main" "$f" || continue
    b=$(basename "$f" .kem)
    # Tip hatasıyla reddedilen negatif fikstürler bu kapının konusu değil (IR üretilmez).
    "$KOK/$KEMGU" --llvm "$f" > "$W/$b.tekC.ll" 2>/dev/null || continue
    n=$((n+1))
    if ! "$KOK/$CODEGEN" --llvm "$f" > "$W/$b.tekS.ll" 2> "$W/$b.tekS.err"; then
        echo "  🔴 $b: self TEK derlenemedi"; hata=1; continue
    fi
    if ! "$KOK/$KEMGU" --bagimliliklar "$f" > "$W/$b.dep" 2>/dev/null; then
        echo "  🔴 $b: --bagimliliklar başarısız"; hata=1; continue
    fi
    dh=0; i=0
    for et in C S; do
        if ! clang -O0 -w "$W/$b.tek$et.ll" "$KOK/$RT" -o "$W/$b.tek$et$EXE" 2> "$W/$b.tek$et.lerr"; then
            echo "  🔴 $b: TEK($et) bağlanamadı: $(head -c 200 "$W/$b.tek$et.lerr")"; dh=1; continue
        fi
        timeout 20 "$W/$b.tek$et$EXE" > "$W/$b.tek$et.out" 2>&1; echo $? > "$W/$b.tek$et.rc"
        i=0
        while IFS=$'\t' read -r yol dosya; do
            [ -n "$yol" ] || continue
            i=$((i+1))
            if ! "$(cc_yol $et)" --llvm --birim-modul "$yol" "$dosya" > "$W/$b.$et.m$i.ll" 2> "$W/$b.$et.m$i.err"; then
                echo "  🔴 $b: $et modül birimi derlenemedi ($yol $dosya): $(head -c 200 "$W/$b.$et.m$i.err")"; dh=1
            fi
        done < "$W/$b.dep"
        if ! "$(cc_yol $et)" --llvm --birim "$f" > "$W/$b.$et.ana.ll" 2> "$W/$b.$et.ana.err"; then
            echo "  🔴 $b: $et ana birim derlenemedi: $(head -c 200 "$W/$b.$et.ana.err")"; dh=1
        elif [ "$i" -gt 0 ] && ! command grep -q "^declare [^@]*@[^ (]*\." "$W/$b.$et.ana.ll"; then
            echo "  🔴 $b: $et — $i modül var ama ana birimde modül 'declare'ı YOK (--birim ateşlenmedi)"; dh=1
        fi
    done
    [ "$dh" -eq 0 ] || { hata=1; continue; }
    [ "$i" -gt 0 ] && bildirimli=$((bildirimli+1))
    rc_ref=$(cat "$W/$b.tekC.rc")
    if [ "$(cat "$W/$b.tekS.rc")" -ne "$rc_ref" ] || ! cmp -s "$W/$b.tekC.out" "$W/$b.tekS.out"; then
        echo "  🔴 $b: TEK(S) ≠ TEK(C) (çıkış $(cat "$W/$b.tekS.rc") / $rc_ref)"; hata=1; continue
    fi
    for mm in C S; do
        mlls=()
        for ((k = 1; k <= i; k++)); do mlls+=("$W/$b.$mm.m$k.ll"); done
        for aa in C S; do
            et="$mm$aa"
            if ! clang -O0 -w "${mlls[@]}" "$W/$b.$aa.ana.ll" "$KOK/$RT" -o "$W/$b.$et$EXE" 2> "$W/$b.$et.lerr"; then
                echo "  🔴 $b: BİRİM($et) bağlanamadı: $(command grep -m2 -E 'error|undefined|multiple' "$W/$b.$et.lerr" | tr '\n' ' ' | head -c 300)"; dh=1; continue
            fi
            timeout 20 "$W/$b.$et$EXE" > "$W/$b.$et.out" 2>&1; r=$?
            baglama=$((baglama+1))
            if [ "$r" -ne "$rc_ref" ]; then echo "  🔴 $b: BİRİM($et) çıkış $r, TEK(C) $rc_ref"; dh=1; continue; fi
            if ! cmp -s "$W/$b.tekC.out" "$W/$b.$et.out"; then
                echo "  🔴 $b: BİRİM($et) stdout FARKLI"; diff "$W/$b.tekC.out" "$W/$b.$et.out" | head -4; dh=1
            fi
        done
        adlar "$W/$b.tek$mm.ll" | sort -u > "$W/$b.tek$mm.ad"
        adlar "${mlls[@]}" "$W/$b.$mm.ana.ll" | sort -u > "$W/$b.$mm$mm.ad"
        if ! cmp -s "$W/$b.tek$mm.ad" "$W/$b.$mm$mm.ad"; then
            echo "  🔴 $b: $mm define AD kümesi TEK ↔ BİRİM FARKLI"; diff "$W/$b.tek$mm.ad" "$W/$b.$mm$mm.ad" | head -6; dh=1
        fi
        cift=$(command grep -hoE '^define [^@]*@[^ (]+' "${mlls[@]}" "$W/$b.$mm.ana.ll" | command grep -v 'linkonce_odr' | sed -E 's/.*@//' | command grep -v '^lambda' | sort | uniq -d | head -1)
        if [ -n "$cift" ]; then echo "  🔴 $b: $mm '$cift' iki birimde güçlü tanımlı"; dh=1; fi
    done
    [ "$dh" -eq 0 ] || hata=1
done
cd "$KOK" || exit 2
[ "$n" -gt 0 ] || { echo "🔴 hiç program ölçülmedi"; hata=1; }
[ "$bildirimli" -gt 0 ] || { echo "🔴 hiçbir programda modül bildirimi yok — kapı kanıt değil"; hata=1; }
if [ "$hata" -eq 0 ]; then
    echo "=== ayrı birim (K5): $n program · TEK(C)=TEK(S)=BİRİM(CC/SS/CS/SC) · $baglama birim bağlaması · $bildirimli modüllü ==="
    exit 0
fi
echo "=== ayrı birim (K5): BAŞARISIZ ==="
exit 2
