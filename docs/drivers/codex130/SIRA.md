# H0 · Dalga 130 uygulama sırası

Taban `9ef6234a`. Önce [taban ölçümü](OLCUM.md), sonra
[arşiv ve imza deneyinin notları](P130_01.md) okunmalı.
B126 yamaları önkoşul değildir. Arşiv tek başına geçişli imzaların
sayısını azaltmıyor ve geçici dizi ömrünü uzatıyor. Bu yüzden arşiv
ve imza paylaşımı tek değişiklik olarak denendi.

1. [P130_01.patch](P130_01.patch) tabana doğrudan uygulanır. Daha önceki
   B126 veya ara P130 kopyalarının üzerine uygulanmaz. Yığın düzeltmesi
   dahildir. Bu dalda asıl derleyici kaynağına uygulanmadı.
2. Hızlı denetim için depo kökünde
   `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_modulhiz130`
   kullanılır. Derleyici ikilisi ve çalışma zamanı önceden kurulmalıdır.
3. Tüm izlenen dosya karşılaştırmaları, ASan ve 41 çiftlik deneyler
   ayrıca çalıştırılır. Bunlar uzun doğrulama sınıfındadır.
   Kısa kapı sayaçları ve küçük doğruluk örneklerini çalıştırır.

[Doğrulama sonuçları](DOGRULAMA.md) tanı, bellek ve bozma denetimlerini içerir.

## Yeniden ölçme

Depo kökünde güncel `build/codegen`, `build/codegen.ll`,
`build/kdl_runtime.o` ve `build/kdl_runtime_lto.o` gerekli.
Bu ölçümler ARM64 Linux, clang 18.1.3 ile yapıldı. Kopya için derleyici ile
konağın kaynağı gerekir. Aşağıdaki komutlar aynı kabukta çalışır. Her yeni deneme için yeni dizin açılır.

```bash
systemd-run --user --scope -p MemoryMax=2G bash
set -e
ulimit -s 65536
export PYTHONDONTWRITEBYTECODE=1
python3 -c 'import sys; sys.path.insert(0,"tools/derleme"); from olcum130 import bellek; bellek()'
mkdir -p build/oneri
d=$(mktemp -d build/oneri/d130.XXXXXX)
mkdir "$d/selfhost"
cp selfhost/{codegen,konak}.kem "$d/selfhost/"
git apply --directory="$d" docs/drivers/codex130/P130_01.patch
build/codegen --llvm --tahliye "$d/selfhost/codegen.kem" >"$d/ilk.ll"
clang -O0 "$d/ilk.ll" build/kdl_runtime.o -lpthread -lm -o "$d/x"
"$d/x" --llvm --tahliye "$d/selfhost/codegen.kem" >"$d/iki.ll"
cmp "$d/ilk.ll" "$d/iki.ll"
python3 tools/derleme/dogrula130.py artımlı "$d/x"
python3 tools/derleme/dogrula130.py korpus "$d/x"
python3 tools/derleme/dogrula130.py yığın "$d/x"
python3 tools/derleme/bozma130.py
for tur in aile gerçek
do
    python3 tools/derleme/olcum130.py "$tur" >"$d/$tur.tsv"
    python3 tools/derleme/sayac130.py "$tur" "$d/ilk.ll" >"$d/aday_$tur.tsv"
done
```

Kabuk için önce `make -j2 build/bm_x86_{start,kesme,gorev,uart,yazdir,panik}.o`
kullanıldı. Aşağıda yalnız derleme seçeneği QEMU'yu dışarıda bırakır.
17 numaralı işlemci bu makinedeki deneye aittir. `-O0` karşılaştırması
için taban da `clang -O0 build/codegen.ll build/kdl_runtime.o -lpthread -lm`
ile bağlanır ve aşağıdaki iki ikili yerine bu taban ile `"$d/x"` kullanılır.

```bash
mkdir "$d/uefi"
UEFI_CALISMA_DIZINI="$d/uefi" UEFI_YALNIZ_DERLE=1 \
  UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
python3 tools/derleme/asan130.py "$d/ilk.ll" "$d/uefi/comb.kem"
clang -O2 -flto -x ir "$d/ilk.ll" -x none build/kdl_runtime_lto.o -o "$d/lto"
"$d/lto" --llvm --tahliye "$d/selfhost/codegen.kem" >"$d/son.ll"
cmp "$d/ilk.ll" "$d/son.ll"
python3 tools/derleme/dogrula130.py yığın "$d/lto"
python3 tools/derleme/dogrula130.py artımlı "$d/lto"
python3 tools/derleme/dogrula130.py korpus "$d/lto"
python3 tools/derleme/sayac130.py büyük "$d/lto" >"$d/buyuk.tsv"
python3 tools/derleme/cift130.py build/codegen "$d/lto" "$d/uefi/comb.kem" 17 41 >"$d/cift.tsv"
python3 tools/derleme/cift130.py özet "$d/cift.tsv"
```

Uzun deneyler için `test_dayaniklilik` sınıfı uygundur. Bu dalda
uzun komutlar elle ve ayrı ayrı çalıştırıldı. Tam takım hedeflerine
eklenmedi. Kapanış sonuçları [ilerleme notunda](../codex130_ilerleme.md),
kalan sınırlamalar [bulgularda](../codex130_bulgular.md).
