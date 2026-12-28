#!/usr/bin/env bash
# Depo kökünde çalıştırılır. Derleyici kopyaları sırayla kurulur.
set -eu
ulimit -c 0
export PYTHONDONTWRITEBYTECODE=1
kos121() {
    while [ "$(grep MemAvailable /proc/meminfo | tr -cd 0-9)" -lt 10485760 ]; do sleep 15; done
    systemd-run --quiet --user --scope -p MemoryMax=2G taskset -c "${CEKIRDEK:-16}" "$@"
}
d=build/oneri
t=tools/derleme
y=docs/drivers/codex121
kos121 python3 "$t/hazir121.py"
kos121 clang -O2 -c runtime/kdl_runtime.c -o "$d/taban/rt.o"
kos121 clang -O1 -fsanitize=address -c runtime/kdl_runtime.c -o "$d/taban/as.o"
yamalar=()
for a in A1 A2 A3; do
    yamalar+=("$a")
    kos121 python3 "$t/kur121.py" "${a}ara" "${yamalar[@]}" --o1
    kos121 python3 "$t/deney121.py" "$d/${a}ara"
done
kos121 python3 "$t/kur121.py" ses121 A1 A2 A3 A4
kos121 python3 "$t/deney121.py" "$d/ses121"
kos121 python3 "$t/kur121.py" alan121 B
kos121 python3 "$t/metin121.py" "$d/alan121"
for f in alan goz yakalanan pgm; do
    for v in 0 1; do
        k="$d/alan121/$f$v"
        kos121 /usr/bin/time -f "$f$v n %M" "$k" >/dev/null
        if [ "$f" != pgm ]; then kos121 /usr/bin/time -f "$f$v 4n %M" "$k" x >/dev/null; fi
    done
done
kos121 python3 "$t/kur121.py" bellek121 C6 --lto
kos121 python3 "$t/kabuk121.py" "$d/bellek121"
kos121 python3 "$t/kur121.py" sure121 C7 --lto
kos121 python3 "$t/kabuk121.py" "$d/sure121"
kos121 python3 "$t/olcek121.py" "$d/olcek121"
kos121 python3 "$t/ir121.py" "$d/ir121" build/codegen
kos121 python3 "$t/iz121.py"
kos121 build/codegen --llvm --tahliye "$d/iz121/iz.kem" > "$d/iz121/iz.ll"
kos121 clang -O0 "$d/iz121/iz.ll" "$d/taban/rt.o" -o "$d/iz121/iz"
for a in comb ic; do kos121 "$d/iz121/iz" --check --mimari x86_64-none "$d/taban/$a.kem"; done
cp build/codegen "$d/say"
kos121 clang -O2 -shared -fPIC "$y/sayac.c" -o "$d/say.so"
kos121 python3 "$t/profil121.py" "$d/say" "$d/taban"

# C7 elendi, ancak diğerleriyle uyumu da aynı kopyada sınanır.
kos121 python3 "$t/kur121.py" birlik121 A1 A2 A3 A4 B C6 C7
kos121 python3 "$t/deney121.py" "$d/birlik121"
kos121 python3 "$t/metin121.py" "$d/birlik121"
kos121 python3 "$t/ir121.py" "$d/birlikD121" "$d/birlik121/k"

# Yalnız öneri sırasına girenlerle denetimi yinele.
kos121 python3 "$t/kur121.py" aday121 A1 A2 A3 A4 B C6
kos121 python3 "$t/deney121.py" "$d/aday121"
kos121 python3 "$t/ir121.py" "$d/adayD121" "$d/aday121/k"
kos121 python3 "$t/metin121.py" "$d/aday121"
