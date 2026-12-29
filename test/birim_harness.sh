#!/usr/bin/env bash
# [D-820/D-1018] AYRI BİRİM KAPISI (K5) — belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2 K5.
# test/moduller'deki her program üç yoldan derlenir ve AYNI davranmalıdır:
#   TEK          : `--llvm ana.kem` (tüm modül gövdeleri tek IR'da)
#   BİRİM        : her modül `--llvm --birim-modul <yol> <dosya>`, ana dosya `--llvm --birim`; hepsi bağlanır
#   BİRİM+ARAYÜZ : ana birim modül KAYNAĞI yerine `--arayuz` çıktısını (`.kemi`) okur
# Ölçümler: (1) her yol derlenir ve bağlanır · (2) çıkış kodu + stdout TEK ile aynı · (3) birimlerin `define` ad
# kümesi TEK'inkiyle aynı, hiçbir güçlü tanım iki birimde yok (lambda adları birim başına numaralanır, dışarıda) ·
# (4) ana birimde modülün `declare`'ı var (yoksa bayrak ateşlenmemiştir ve (2)-(3) kanıt değildir) · (5) arayüzü
# çevrilebilen modül kaynağa düşmez (yalnız JENERIK ya da `?` sabit taşıyan düşebilir) · (6) NEGATİF: kaynak yolda
# reddedilen program arayüz yolunda da reddedilir (arayüz `opak`/gizli olanı açamaz) · (7) [D-1066] tahliyeli program
# modüller `--tahliye-yok`, ana birim bayraksız (ve tersi) derlenince de TEK ile aynı davranır.
set -u
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
RT="${RT:-build/kdl_runtime.o}"
for x in "$CODEGEN" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
KOK=$(pwd); K="$KOK/$CODEGEN"
source test/calisma_dizini.sh
W=$(calisma_ac "$KOK/build/birim") || exit 1
calisma_izle "$W"
hata=0; n=0; baglama=0; modullu=0; arayuzden=0; ayprog=0; negatif=0; karisik=0; kacan=0
kirmizi() { echo "  🔴 $b: $*"; hata=1; }
# [D-1603] TEK yolunda `dışa` olmayan işlevler `internal`dır, birimlerde dış simge: ad kümesi bağlantı türünden bağımsız karşılaştırılır.
adlar() { command grep -hE '^define ' "$@" | command grep -vE '^define internal [^@]*@"?(kdl\.|lambda)' | command grep -oE '^define [^@]*@[^ (]+' | sed -E 's/.*@//' | command grep -v '^lambda'; }
arayuzleri_yaz() {   # $1 bağımlılık listesi  $2 hedef dizin
    local yol dosya _k yf
    mkdir -p "$2"
    while IFS=$'\t' read -r yol dosya _k; do
        [ -n "$yol" ] || continue
        yf="${yol//:://}"; mkdir -p "$2/$(dirname "$yf")"
        "$K" --arayuz "$dosya" > "$2/$yf.kemi" 2>/dev/null || rm -f "$2/$yf.kemi"
    done < "$1"
}
bagla_kos() {   # $1 etiket  $2… IR dosyaları; çıkış ve stdout TEK ile karşılaştırılır
    local et=$1 r; shift
    if ! clang -O0 -w "$@" "$KOK/$RT" -o "$W/$b.$et$EXE" 2> "$W/$b.$et.lerr"; then
        kirmizi "$et bağlanamadı: $(command grep -m2 -E 'error|undefined|multiple' "$W/$b.$et.lerr" | tr '\n' ' ' | head -c 300)"; return
    fi
    timeout 20 "$W/$b.$et$EXE" > "$W/$b.$et.out" 2>&1; r=$?
    baglama=$((baglama+1))
    if [ "$et" = tek ]; then rc_tek=$r; return; fi
    [ "$r" -eq "$rc_tek" ] && cmp -s "$W/$b.tek.out" "$W/$b.$et.out" || kirmizi "$et çıkış $r / stdout ≠ TEK ($rc_tek)"
}
cd test/moduller || exit 2
for f in *.kem; do
    command grep -q "işlev main" "$f" || continue
    b=$(basename "$f" .kem); AY="$W/$b.ayd"
    "$K" --bagimliliklar "$f" 2>/dev/null | tr -d '\r' > "$W/$b.dep"; deprc=${PIPESTATUS[0]}
    if ! "$K" --llvm "$f" > "$W/$b.tek.ll" 2>/dev/null; then
        [ "$deprc" -eq 0 ] || continue
        arayuzleri_yaz "$W/$b.dep" "$AY"
        "$K" --bagimliliklar --arayuz-dizini "$AY" "$f" 2>/dev/null | tr -d '\r' | command grep -q $'\tarayuz$' || continue
        govde_red=0
        while IFS=$'\t' read -r _y dosya _k; do
            [ -n "$dosya" ] && ! "$K" --check "$dosya" > /dev/null 2>&1 && govde_red=1
        done < "$W/$b.dep"
        if "$K" --check --arayuz-dizini "$AY" "$f" > /dev/null 2>&1; then
            if [ $govde_red -eq 1 ]; then echo "  ⚪ $b: red bağımlı modülün KENDİ biriminde (ayrık derlemede orada reddedilir)"; continue; fi
            kirmizi "kaynak yolu REDDEDİYOR, arayüz yolu KABUL ediyor (loud→silent)"
        fi
        negatif=$((negatif+1)); continue
    fi
    n=$((n+1))
    [ "$deprc" -eq 0 ] || { kirmizi "--bagimliliklar başarısız"; continue; }
    rc_tek=-1; bagla_kos tek "$W/$b.tek.ll"
    [ "$rc_tek" -ge 0 ] || continue
    mll=(); i=0; tam=1
    while IFS=$'\t' read -r yol dosya _k; do
        [ -n "$yol" ] || continue
        i=$((i+1)); mll+=("$W/$b.m$i.ll")
        "$K" --llvm --birim-modul "$yol" "$dosya" > "$W/$b.m$i.ll" 2> "$W/$b.err" || { kirmizi "modül birimi derlenemedi ($yol): $(head -c 200 "$W/$b.err")"; tam=0; }
    done < "$W/$b.dep"
    "$K" --llvm --birim "$f" > "$W/$b.ana.ll" 2> "$W/$b.err" || { kirmizi "ana birim derlenemedi: $(head -c 200 "$W/$b.err")"; tam=0; }
    [ $tam -eq 1 ] || continue
    if [ "$i" -gt 0 ]; then
        modullu=$((modullu+1))
        command grep -q "^declare [^@]*@[^ (]*\." "$W/$b.ana.ll" || kirmizi "$i modül var ama ana birimde modül 'declare'ı YOK (--birim ateşlenmedi)"
    fi
    bagla_kos birim "${mll[@]}" "$W/$b.ana.ll"
    adlar "$W/$b.tek.ll" | sort -u > "$W/$b.tek.ad"; adlar "${mll[@]}" "$W/$b.ana.ll" | sort -u > "$W/$b.birim.ad"
    cmp -s "$W/$b.tek.ad" "$W/$b.birim.ad" || { kirmizi "define ad kümesi TEK ↔ BİRİM FARKLI"; diff "$W/$b.tek.ad" "$W/$b.birim.ad" | head -6; }
    cift=$(command grep -hE '^define ' "${mll[@]}" "$W/$b.ana.ll" | command grep -vE 'linkonce_odr|^define internal ' | sed -E 's/^define [^@]*@([^ (]+).*/\1/' \
           | command grep -v '^lambda' | sort | uniq -d | tr '\n' ' ')
    [ -z "$cift" ] || kirmizi "'$cift' iki birimde güçlü tanımlı"
    if [ "$i" -gt 0 ] && command grep -q '^define internal void @"kdl.tasi.y' "${mll[@]}" && command grep -q 'kdl_tahliye_esik_ilk()$' "$W/$b.ana.ll"; then
        yok=(); j=0
        while IFS=$'\t' read -r yol dosya _k; do
            [ -n "$yol" ] || continue
            j=$((j+1)); yok+=("$W/$b.y$j.ll")
            "$K" --llvm --tahliye-yok --birim-modul "$yol" "$dosya" > "$W/$b.y$j.ll" 2> /dev/null || kirmizi "--tahliye-yok modül birimi derlenemedi ($yol)"
        done < "$W/$b.dep"
        "$K" --llvm --tahliye-yok --birim "$f" > "$W/$b.yana.ll" 2> /dev/null || kirmizi "--tahliye-yok ana birim derlenemedi"
        bagla_kos modulyok "${yok[@]}" "$W/$b.ana.ll"
        bagla_kos anayok "${mll[@]}" "$W/$b.yana.ll"
        karisik=$((karisik+1))
    fi
    [ "$i" -gt 0 ] || continue
    arayuzleri_yaz "$W/$b.dep" "$AY"
    "$K" --bagimliliklar --arayuz-dizini "$AY" "$f" 2>/dev/null | tr -d '\r' > "$W/$b.aydep"
    k=$(command grep -c $'\tarayuz$' "$W/$b.aydep")
    # [D-1280] Programda kapsayıcıyı kaçıran kapanış varsa denetim gövdeleri KAYNAKTAN okur; girdi listesi bunu söyler.
    aday=0; { "$K" --arayuz "$f" 2>/dev/null; find "$AY" -name '*.kemi' -exec cat {} +; } | command grep -q $'^GOREV\t[*]deger' && aday=1
    # [D-1332] Programda görev başlatan işlev değeri varsa onu çağırabilen modül de kaynaktan okunur (hangisi: arayuz_harness).
    tetik=0; "$K" --arayuz "$f" > "$W/$b.anaay" 2>/dev/null
    command grep -q $'^GOREV\t[*][0-9?]' "$W/$b.anaay" && command grep -q $'^GOREV\t.*\tgörev_başlat' "$W/$b.anaay" && tetik=1
    if [ $aday -eq 1 ]; then
        [ "$k" -eq 0 ] || kirmizi "kaçıran kapanış var ama $k modül arayüzden okundu diyor"
        kacan=$((kacan+1))
    fi
    while IFS=$'\t' read -r yol dosya kip; do
        yf="${yol//:://}"
        [ $aday -eq 0 ] && [ $tetik -eq 0 ] && [ "$kip" = kaynak ] && [ -f "$AY/$yf.kemi" ] && ! command grep -qE $'^JENERIK\t|^SABIT\t.*\t\\?\r?$' "$AY/$yf.kemi" \
            && kirmizi "'$yol' arayüzü çevrilebilir (JENERIK/? yok) ama KAYNAĞA düştü"
    done < "$W/$b.aydep"
    if ! "$K" --llvm --birim --arayuz-dizini "$AY" "$f" > "$W/$b.ay.ll" 2> "$W/$b.err"; then
        kirmizi "BİRİM+ARAYÜZ ana birim derlenemedi: $(head -c 200 "$W/$b.err")"; continue
    fi
    bagla_kos arayuz "${mll[@]}" "$W/$b.ay.ll"
    arayuzden=$((arayuzden+k)); [ "$k" -gt 0 ] && ayprog=$((ayprog+1))
done
cd "$KOK" || exit 2
# Kaynağı depoda OLMAYAN modül: yalnız arayüzü (.kemi) var.
KT=test/arayuz_tuketim; b=kaynaksız
"$K" --check --arayuz-dizini "$KT" "$KT/ana.kem" > /dev/null 2>&1 || kirmizi "geçerli program reddedildi"
"$K" --check --arayuz-dizini "$KT" "$KT/ana_hata.kem" 2>&1 | command grep -q T045 || kirmizi "opak alan erişimi T045 VERMEDİ"
"$K" --check "$KT/ana.kem" 2>&1 | command grep -q T040 || kirmizi "bayraksız T040 vermedi (fikstür kaynağı sızmış)"
"$K" --llvm --birim --arayuz-dizini "$KT" "$KT/ana.kem" 2>/dev/null | command grep -q '^declare [^@]*@kaynaksiz\.kasa_ac' || kirmizi "'declare @kaynaksiz.kasa_ac' yok"
for s in "$n:program" "$modullu:modüllü program" "$arayuzden:arayüzden okunan modül" "$negatif:reddedilen program" "$karisik:karışık tahliye kipi" "$kacan:kaçıran kapanışlı program"; do
    [ "${s%%:*}" -gt 0 ] || { echo "🔴 hiç ${s#*:} ölçülmedi — kapı kanıt değil"; hata=1; }
done
if [ "$hata" -eq 0 ]; then
    echo "=== ayrı birim (K5): $n program · TEK = BİRİM = BİRİM+ARAYÜZ · $baglama bağlama · $modullu modüllü · $ayprog programda $arayuzden modül arayüzden · $negatif negatif · $karisik karışık tahliye kipi · $kacan kaçıran kapanışlı ==="
    exit 0
fi
echo "=== ayrı birim (K5): BAŞARISIZ ==="; exit 2
