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
# [D-822] D7e2: BİRİM+ARAYÜZ(C) — her modülün `--arayuz` çıktısı `.kemi`ye; ana birim
#   `--llvm --birim --arayuz-dizini` ile (modül KAYNAĞI yerine arayüzü okunur; çevrilemeyen arayüz
#   — JENERIK/YENIDEN/`?` sabit — kaynağa düşer). C modül birimleriyle bağlanır → TEK(C) ile aynı.
#   Arayüzden okunan modül sayısı `--bagimliliklar --arayuz-dizini` çıktısının 3. sütunundan (`arayuz`)
#   sayılır [D-823]; korpus genelinde 0 ise kapı kanıt değildir (kırmızı). [D-823] Kaynağa düşme yalnız
#   arayüzü JENERIK ya da `?` sabit taşıyan modüle izinlidir (K4 gövde / katlanamayan değer); başka bir
#   modül kaynağa düşerse kırmızı — yoksa çeviricinin bir kaydı (ITHAL, YENIDEN …) bozulduğunda sayı
#   sessizce düşer, kapı yeşil kalırdı.
#   NEGATİF yön: kaynak yolda tip denetiminden geçemeyen program arayüz yolunda da geçemez
#   (arayüz bir modülün gizlediğini — `opak` alanı, `genel` olmayan üye — AÇAMAZ; loud→silent
#   olmasın). Tanı kodları birebir istenmez: arayüzde gizli üye hiç yoktur (T041 yerine T002).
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
hata=0; n=0; bildirimli=0; baglama=0; arayuzden=0; ayprog=0; negatif=0; bag_es=0
adlar() { command grep -hoE '^define [^@]*@[^ (]+' "$@" | sed -E 's/.*@//' | command grep -v '^lambda' ; }
cc_yol() { if [ "$1" = C ]; then printf '%s' "$KOK/$KEMGU"; else printf '%s' "$KOK/$CODEGEN"; fi; }
cd test/moduller || exit 2
for f in *.kem; do
    command grep -q "işlev main" "$f" || continue
    b=$(basename "$f" .kem)
    if ! "$KOK/$KEMGU" --llvm "$f" > "$W/$b.tekC.ll" 2>/dev/null; then
        # [D-822] NEGATİF: kaynak yolu reddediyorsa arayüz yolu da reddetmeli.
        "$KOK/$KEMGU" --bagimliliklar "$f" > "$W/$b.dep" 2>/dev/null || continue
        AY="$W/$b.ayd"; mkdir -p "$AY"; nk=0
        while IFS=$'\t' read -r yol dosya _kip; do
            dosya="${dosya%$'\r'}"   # Windows: metin kipi CRLF
            [ -n "$yol" ] || continue
            yf="${yol//:://}"; mkdir -p "$AY/$(dirname "$yf")"
            "$KOK/$KEMGU" --arayuz "$dosya" > "$AY/$yf.kemi" 2>/dev/null || rm -f "$AY/$yf.kemi"
        done < "$W/$b.dep"
        nk=$("$KOK/$KEMGU" --bagimliliklar --arayuz-dizini "$AY" "$f" 2>/dev/null | tr -d '\r' | command grep -c $'\tarayuz$')
        [ "$nk" -gt 0 ] || continue
        # [D-929] Red MODÜLÜN KENDİ gövdesinden geliyorsa (G48 fikstürü) arayüz yolunun kabul etmesi
        # loud→silent DEĞİLDİR: ayrık derlemede o modülün KENDİ birimi reddedilir. Yalnız arayüz yolu
        # kabul ettiğinde sorulur; bağımlı modül tek başına `--check`ten geçiyorsa kırmızı korunur.
        govde_red=0
        while IFS=$'\t' read -r _y dosya _k; do
            dosya="${dosya%$'\r'}"; [ -n "$dosya" ] || continue
            "$KOK/$KEMGU" --check "$dosya" > /dev/null 2>&1 || govde_red=1
        done < "$W/$b.dep"
        if [ $govde_red -eq 1 ] && "$KOK/$KEMGU" --check --arayuz-dizini "$AY" "$f" > /dev/null 2>&1; then
            echo "  ⚪ $b: red bağımlı modülün KENDİ biriminde (ayrık derlemede orada reddedilir)"; continue
        fi
        negatif=$((negatif+1))
        if "$KOK/$KEMGU" --check --arayuz-dizini "$AY" "$f" > /dev/null 2>&1; then
            echo "  🔴 $b: kaynak yolu REDDEDİYOR, arayüz yolu KABUL ediyor (loud→silent)"; hata=1
        fi
        # [D-824] self: `--check` tanı basınca da çıkış 0 olabilir → "OK" satırına bak.
        if [ "$("$KOK/$CODEGEN" --checkdump --arayuz-dizini "$AY" "$f" 2>/dev/null | head -1 | tr -d '\r')" = OK ]; then
            echo "  🔴 $b: self — kaynak yolu REDDEDİYOR, arayüz yolu KABUL ediyor (loud→silent)"; hata=1
        fi
        continue
    fi
    n=$((n+1))
    if ! "$KOK/$CODEGEN" --llvm "$f" > "$W/$b.tekS.ll" 2> "$W/$b.tekS.err"; then
        echo "  🔴 $b: self TEK derlenemedi"; hata=1; continue
    fi
    if ! "$KOK/$KEMGU" --bagimliliklar "$f" > "$W/$b.dep" 2>/dev/null; then
        echo "  🔴 $b: --bagimliliklar başarısız"; hata=1; continue
    fi
    # [D-991] H1: self `--bagimliliklar` aynı listeyi AYNI sırada ve aynı yollarla basar.
    # Karşılaştırma DOSYADAN: Windows'ta `cmp <(..)` /dev/fd açamaz (D-562 sınıfı; CI'da 53/53 sahte fark).
    tr -d '\r' < "$W/$b.dep" > "$W/$b.depC"
    if ! "$KOK/$CODEGEN" --bagimliliklar "$f" 2>/dev/null | tr -d '\r' > "$W/$b.depS" \
       || ! cmp -s "$W/$b.depC" "$W/$b.depS"; then
        echo "  🔴 $b: --bagimliliklar C ↔ self AYRIŞIYOR"; diff "$W/$b.depC" "$W/$b.depS" | head -4; hata=1
    fi
    [ -s "$W/$b.depS" ] && bag_es=$((bag_es+1))
    dh=0; i=0
    for et in C S; do
        if ! clang -O0 -w "$W/$b.tek$et.ll" "$KOK/$RT" -o "$W/$b.tek$et$EXE" 2> "$W/$b.tek$et.lerr"; then
            echo "  🔴 $b: TEK($et) bağlanamadı: $(head -c 200 "$W/$b.tek$et.lerr")"; dh=1; continue
        fi
        timeout 20 "$W/$b.tek$et$EXE" > "$W/$b.tek$et.out" 2>&1; echo $? > "$W/$b.tek$et.rc"
        i=0
        while IFS=$'\t' read -r yol dosya _kip; do
            dosya="${dosya%$'\r'}"   # Windows: metin kipi CRLF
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
    # [D-822] BİRİM+ARAYÜZ(C)
    if [ "$dh" -eq 0 ] && [ "$i" -gt 0 ]; then
        AY="$W/$b.ayd"; mkdir -p "$AY"
        while IFS=$'\t' read -r yol dosya _kip; do
            dosya="${dosya%$'\r'}"   # Windows: metin kipi CRLF
            [ -n "$yol" ] || continue
            yf="${yol//:://}"
            mkdir -p "$AY/$(dirname "$yf")"
            "$KOK/$KEMGU" --arayuz "$dosya" > "$AY/$yf.kemi" 2>/dev/null || rm -f "$AY/$yf.kemi"
        done < "$W/$b.dep"
        "$KOK/$KEMGU" --bagimliliklar --arayuz-dizini "$AY" "$f" 2>/dev/null | tr -d '\r' > "$W/$b.aydep"
        "$KOK/$CODEGEN" --bagimliliklar --arayuz-dizini "$AY" "$f" 2>/dev/null | tr -d '\r' > "$W/$b.aydepS"
        if ! cmp -s "$W/$b.aydep" "$W/$b.aydepS"; then
            echo "  🔴 $b: --bagimliliklar --arayuz-dizini C ↔ self AYRIŞIYOR"; dh=1   # [D-991]
        fi
        k=$(command grep -c $'\tarayuz$' "$W/$b.aydep")
        while IFS=$'\t' read -r yol dosya kip; do
            [ "$kip" = kaynak ] || continue
            yf="${yol//:://}"
            if [ -f "$AY/$yf.kemi" ] && ! command grep -qE $'^JENERIK\t|^SABIT\t.*\t\\?\r?$' "$AY/$yf.kemi"; then
                echo "  🔴 $b: '$yol' arayüzü çevrilebilir (JENERIK/? yok) ama KAYNAĞA düştü"; dh=1
            fi
        done < "$W/$b.aydep"
        if ! "$KOK/$KEMGU" --llvm --birim --arayuz-dizini "$AY" "$f" > "$W/$b.ay.ana.ll" 2> "$W/$b.ay.ana.err"; then
            echo "  🔴 $b: BİRİM+ARAYÜZ ana birim derlenemedi: $(head -c 200 "$W/$b.ay.ana.err")"; dh=1
        else
            mlls=()
            for ((q = 1; q <= i; q++)); do mlls+=("$W/$b.C.m$q.ll"); done
            if ! clang -O0 -w "${mlls[@]}" "$W/$b.ay.ana.ll" "$KOK/$RT" -o "$W/$b.ay$EXE" 2> "$W/$b.ay.lerr"; then
                echo "  🔴 $b: BİRİM+ARAYÜZ bağlanamadı: $(command grep -m2 -E 'error|undefined|multiple' "$W/$b.ay.lerr" | tr '\n' ' ' | head -c 300)"; dh=1
            else
                timeout 20 "$W/$b.ay$EXE" > "$W/$b.ay.out" 2>&1; r=$?
                baglama=$((baglama+1))
                if [ "$r" -ne "$rc_ref" ] || ! cmp -s "$W/$b.tekC.out" "$W/$b.ay.out"; then
                    echo "  🔴 $b: BİRİM+ARAYÜZ çıkış $r / stdout ≠ TEK(C) ($rc_ref)"; dh=1
                fi
                arayuzden=$((arayuzden + k)); [ "$k" -gt 0 ] && ayprog=$((ayprog+1))
            fi
        fi
        # [D-824] BİRİM+ARAYÜZ(S): self ana birim arayüzle, self modül birimleriyle bağlanır.
        if ! "$KOK/$CODEGEN" --llvm --birim --arayuz-dizini "$AY" "$f" > "$W/$b.ays.ana.ll" 2> "$W/$b.ays.ana.err"; then
            echo "  🔴 $b: BİRİM+ARAYÜZ(S) ana birim derlenemedi: $(head -c 200 "$W/$b.ays.ana.err")"; dh=1
        else
            mlls=()
            for ((q = 1; q <= i; q++)); do mlls+=("$W/$b.S.m$q.ll"); done
            if ! clang -O0 -w "${mlls[@]}" "$W/$b.ays.ana.ll" "$KOK/$RT" -o "$W/$b.ays$EXE" 2> "$W/$b.ays.lerr"; then
                echo "  🔴 $b: BİRİM+ARAYÜZ(S) bağlanamadı: $(command grep -m2 -E 'error|undefined|multiple' "$W/$b.ays.lerr" | tr '\n' ' ' | head -c 300)"; dh=1
            else
                timeout 20 "$W/$b.ays$EXE" > "$W/$b.ays.out" 2>&1; r=$?
                baglama=$((baglama+1))
                if [ "$r" -ne "$rc_ref" ] || ! cmp -s "$W/$b.tekC.out" "$W/$b.ays.out"; then
                    echo "  🔴 $b: BİRİM+ARAYÜZ(S) çıkış $r / stdout ≠ TEK(C) ($rc_ref)"; dh=1
                fi
            fi
        fi
    fi
    [ "$dh" -eq 0 ] || hata=1
done
cd "$KOK" || exit 2
# [D-824] KAYNAKSIZ ARAYÜZ: modülün kaynağı yok, yalnız `.kemi` — arayüzü OKUMANIN kanıtı (kaynağa
# sessizce düşen bir derleyici burada T040 verir). İki derleyici: geçerli program OK + `declare`,
# opak alan erişimi T045, bayraksız T040.
KT=test/arayuz_tuketim
for et in C S; do
    cc=$(cc_yol $et)
    if [ "$("$cc" --check --arayuz-dizini "$KT" "$KT/ana.kem" 2>/dev/null | head -1 | tr -d '\r' | cut -c1-2)" != OK ]; then
        echo "🔴 $et: kaynaksız arayüz — geçerli program reddedildi"; hata=1; fi
    if ! "$cc" --check --arayuz-dizini "$KT" "$KT/ana_hata.kem" 2>&1 | command grep -q T045; then
        echo "🔴 $et: kaynaksız arayüz — opak alan erişimi T045 VERMEDİ"; hata=1; fi
    if ! "$cc" --check "$KT/ana.kem" 2>&1 | command grep -q T040; then
        echo "🔴 $et: kaynaksız arayüz — bayraksız T040 vermedi (fikstür kaynağı sızmış)"; hata=1; fi
    if ! "$cc" --llvm --birim --arayuz-dizini "$KT" "$KT/ana.kem" 2>/dev/null | command grep -q '^declare [^@]*@kaynaksiz\.kasa_ac'; then
        echo "🔴 $et: kaynaksız arayüz — 'declare @kaynaksiz.kasa_ac' yok"; hata=1; fi
done
[ "$arayuzden" -gt 0 ] || { echo "🔴 hiçbir modül arayüzden okunmadı — BİRİM+ARAYÜZ kanıt değil"; hata=1; }
[ "$negatif" -gt 0 ] || { echo "🔴 arayüzden okunan negatif program yok — red yönü kanıt değil"; hata=1; }
[ "$bag_es" -gt 0 ] || { echo "🔴 hiçbir programda self --bagimliliklar kayıt basmadı — eşitlik kanıt değil"; hata=1; }
[ "$n" -gt 0 ] || { echo "🔴 hiç program ölçülmedi"; hata=1; }
[ "$bildirimli" -gt 0 ] || { echo "🔴 hiçbir programda modül bildirimi yok — kapı kanıt değil"; hata=1; }
if [ "$hata" -eq 0 ]; then
    echo "=== ayrı birim (K5): $n program · TEK(C)=TEK(S)=BİRİM(CC/SS/CS/SC)=BİRİM+ARAYÜZ(C/S) · $baglama birim bağlaması · $bildirimli modüllü · $ayprog programda $arayuzden modül arayüzden · $negatif negatif program arayüz yolunda da reddedildi (C + S) · kaynaksız arayüz C + S · $bag_es bağımlılık listesi C = S ==="
    exit 0
fi
echo "=== ayrı birim (K5): BAŞARISIZ ==="
exit 2
