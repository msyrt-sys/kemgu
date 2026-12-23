#!/usr/bin/env bash
# ============================================================================
# codegen_bootstrap_harness.sh — AŞAMA 5 SELF-HOST BOOTSTRAP FIXPOINT (D-084/085).
# ----------------------------------------------------------------------------
# KEMGU-yazılı codegen (selfhost/codegen.kem) gerçekten self-host eden bir
# derleyici mi? Dört bağımsız kanıt:
#   1) LEXER bootstrap: codegen.exe ile derlenen lexer == C-codegen lexer (çıktı).
#   2) PARSER bootstrap: codegen.exe ile derlenen parser == C-codegen parser (--ast).
#   3) CHECKER bootstrap: iki checker aynı tanı ve döküm çıktısını verir.
#   4) CODEGEN FIXPOINT: codegen.exe codegen.kem'i derler → codegen2.exe;
#      codegen2.exe codegen.kem'i derler → stage2 IR == stage1 IR (byte-identik).
#      = derleyici kendini sabit-nokta olarak yeniden üretiyor.
#
# Kullanım: bash test/codegen_bootstrap_harness.sh [lexer|parser|checker|fixpoint]
# Parametre olmadan dört aşama da çalışır (make calistir_codegen_bootstrap).
# ============================================================================
set -u
# [D-469] EXE uzantisi: Makefile `export EXE` ile gelir. Dogrudan cagrimda
# (make'siz) TANIMSIZ olurdu ve `set -u` altinda harness COKERDI -> ikilinin
# varligindan TESPIT et. Windows: .exe, Linux/macOS: bos.
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU=${KEMGU:-build/kemgu${EXE}}
RT=${RT:-build/kdl_runtime.o}
case "${1:-tumu}:$#" in
    tumu:0) asamalar=(lexer parser checker fixpoint) ;;
    lexer:1|parser:1|checker:1|fixpoint:1) asamalar=("$1") ;;
    *) echo "Kullanım: $0 [lexer|parser|checker|fixpoint]" >&2; exit 2 ;;
esac

# [D-562] GECICI DIZIN DEPO-GORELI. `/tmp` KULLANILAMAZ: Windows'ta
# recipe kabugu (Git-for-Windows sh) ile MSYS2 araclari (diff, cmp)
# AYRI `/tmp` baglamalari cozer -> ayni dizgi iki farkli gercek dizine
# isaret eder ve dosya 'yok' gorunur. D-561'de olculdu: `[ -f ]` VAR
# derken `diff` 'No such file' diyordu ve bu 'STDOUT farkli' diye
# YANLIS ATFEDILIYORDU. build/ zaten .gitignore'da.
source test/calisma_dizini.sh
TMP=$(calisma_ac build/cgboot) || exit 1
calisma_izle "$TMP"
hata=0

link() {  # $1=ll $2=exe ; Win11 .exe yeniden-yazım yarışına 3 deneme
    clang -x ir "$1" -x none "$RT" -o "$2" 2>/dev/null; [ -x "$2" ] && return 0
    clang -x ir "$1" -x none "$RT" -o "$2" 2>/dev/null; [ -x "$2" ] && return 0
    clang -x ir "$1" -x none "$RT" -o "$2" 2>/dev/null; [ -x "$2" ] && return 0
    return 1
}
# C-codegen ile bir self-host aracı derle (referans).
ref_derle() {  # $1=kaynak $2=exe-out
    "$KEMGU" --llvm "$1" > "$TMP/ref.ll" 2>/dev/null && link "$TMP/ref.ll" "$2"
}
# KEMGU-codegen (codegen.exe) ile bir self-host aracı derle.
cg_derle() {   # $1=kaynak $2=exe-out
    "$stage0" --llvm "$1" > "$TMP/cg.ll" 2>/dev/null && link "$TMP/cg.ll" "$2"
}
# İki aracın aynı korpusta çıktısını diff'le.
ciktilari_diff() {  # $1=ref-exe $2=cg-exe $3=etiket
    local a=0 f=0
    for src in selfhost/*.kem test/ornekler/*.kem; do
        [ -f "$src" ] || continue
        "$1" "$src" > "$TMP/r.txt" 2>/dev/null
        "$2" "$src" > "$TMP/c.txt" 2>/dev/null
        if diff -q "$TMP/r.txt" "$TMP/c.txt" >/dev/null 2>&1; then a=$((a+1));
        else echo "    🔴 $3: $(basename "$src")"; f=$((f+1)); fi
    done
    echo "  $3: $a birebir, $f fark"
    [ "$f" -ne 0 ] && hata=1
}

# Make dört bölüm için C ile kurulan stage0 ikilisini ortak hazırlar.
# Doğrudan çağrı aynı ikiliyi kendi çalışma dizininde üretir.
stage0=${CGBOOT_STAGE0:-$TMP/codegen.exe}
if [[ -z ${CGBOOT_STAGE0:-} ]]; then
    "$KEMGU" --llvm selfhost/codegen.kem > "$TMP/stage0.ll" 2>/dev/null &&
        link "$TMP/stage0.ll" "$stage0" || { echo "🔴 codegen.exe derlenemedi"; exit 1; }
elif [[ ! -x "$stage0" ]]; then
    echo "🔴 Bootstrap ikilisi çalıştırılamıyor $stage0"
    exit 1
fi

# İki derleyiciyle aynı aracı kurup korpus çıktılarının tümünü karşılaştır.
karsilastir() {
    local kaynak=$1 etiket=$2
    ref_derle "$kaynak" "$TMP/${etiket}_ref.exe" || { echo "🔴 ref $etiket"; exit 1; }
    cg_derle "$kaynak" "$TMP/${etiket}_cg.exe" || { echo "🔴 cg $etiket link"; exit 1; }
    ciktilari_diff "$TMP/${etiket}_ref.exe" "$TMP/${etiket}_cg.exe" "$etiket"
}

# İkinci nesil derleyici birinci neslin IR çıktısını bayt bayt üretmeli.
fixpoint() {
    "$stage0" --llvm selfhost/codegen.kem > "$TMP/stage1.ll" 2>/dev/null
    if ! link "$TMP/stage1.ll" "$TMP/codegen2.exe"; then echo "🔴 codegen2 link"; exit 1; fi
    "$TMP/codegen2.exe" --llvm selfhost/codegen.kem > "$TMP/stage2.ll" 2>/dev/null
    if diff -q "$TMP/stage1.ll" "$TMP/stage2.ll" >/dev/null 2>&1; then
        echo "  CODEGEN FIXPOINT: stage1 IR == stage2 IR ($(wc -l < "$TMP/stage1.ll") satır) — BİREBİR ✓"
    else
        echo "  🔴 CODEGEN FIXPOINT farkı:"; diff "$TMP/stage1.ll" "$TMP/stage2.ll" | head -4; hata=1
    fi
}

for asama in "${asamalar[@]}"; do
    case "$asama" in
        lexer) karsilastir selfhost/lexer.kem LEXER ;;
        parser) karsilastir selfhost/parser.kem PARSER ;;
        checker) karsilastir selfhost/checker.kem CHECKER ;;
        fixpoint) fixpoint ;;
    esac
done

echo "=== SELF-HOST BOOTSTRAP (${asamalar[*]}): $([ "$hata" -eq 0 ] && echo 'BAŞARILI' || echo 'BAŞARISIZ') ==="
[ "$hata" -eq 0 ]
