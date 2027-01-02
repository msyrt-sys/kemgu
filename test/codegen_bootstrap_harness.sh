#!/usr/bin/env bash
# Kendini derleme sabit noktası (D-084/D-1018): build/codegen selfhost/codegen.kem'i derler → codegen2;
# codegen2 aynı kaynağı derler. İki IR BAYT BAYT aynı olmalı, codegen2 gerçek girdilerde aynı tanıları vermeli.
# build/codegen'i tohum derleyicisi (build/kurucu) kurar; tohum eski olabilir, sabit nokta onu eler.
set -u
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
CODEGEN=${CODEGEN:-build/codegen${EXE}}
RT=${RT:-build/kdl_runtime.o}
source test/calisma_dizini.sh
TMP=$(calisma_ac build/cgboot) || exit 1
calisma_izle "$TMP"

derle() { "$1" --llvm --tahliye selfhost/codegen.kem > "$2" || { echo "🔴 $1 codegen.kem'i derleyemedi"; exit 1; }; }
derle "$CODEGEN" "$TMP/a.ll"
clang -x ir "$TMP/a.ll" -x none "$RT" -o "$TMP/codegen2$EXE" || { echo "🔴 codegen2 bağlanamadı"; exit 1; }
# codegen2 -O0'dır ve 900 KB yığınla koşar: Windows'un varsayılan yığını 1 MB'tır, Linux'un 8 MB'ı taşmayı gizliyordu (D-1194).
# Ölçülen ihtiyaç 477 KB. MSYS'te ulimit yalnız kabuğu bağlar, orada sınır ikilinin kendisindedir.
(ulimit -s 900 2>/dev/null; derle "$TMP/codegen2$EXE" "$TMP/b.ll") || exit 1
[ "$(grep -c '^define ' "$TMP/a.ll")" -gt 500 ] || { echo "🔴 IR beklenenden küçük; ölçüm geçersiz"; exit 1; }
if ! cmp -s "$TMP/a.ll" "$TMP/b.ll"; then
    echo "🔴 SABİT NOKTA farkı:"; diff "$TMP/a.ll" "$TMP/b.ll" | head -6; exit 1
fi
n=0; hatali=0
for f in test/check_korpus/*.kem; do
    "$CODEGEN" --checkdump "$f" > "$TMP/x" 2>&1; a=$?
    (ulimit -s 900 2>/dev/null; "$TMP/codegen2$EXE" --checkdump "$f") > "$TMP/y" 2>&1; b=$?   # [D-1952] uzun zincir
    n=$((n+1))
    if [ "$a" -ne "$b" ] || ! cmp -s "$TMP/x" "$TMP/y"; then echo "🔴 $f: iki kuşak ayrıştı ($a/$b)"; exit 1; fi
    grep -q '^OK' "$TMP/x" || hatali=$((hatali+1))
done
[ "$hatali" -gt 0 ] || { echo "🔴 hiçbir girdide tanı ölçülmedi"; exit 1; }
echo "=== kendini derleme sabit noktası: $(wc -l < "$TMP/a.ll") IR satırı birebir, $n dosyada aynı tanılar ($hatali hatalı) ==="
