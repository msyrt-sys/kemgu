# Dalga 138 · Tekrar ölçümü

Linux ARM64, depo kökü. Bütün süreçler aynı kullanıcı kapsamında, 8 MiB
yığınla çalıştırılabilir. Boş bir deney dizini seçin. Aşağıdaki örnekte
`d` oturum boyunca aynı dizindir. İşlemci 17 ölçüm makinesine aittir.

```bash
systemd-run --user --scope -p MemoryMax=2G bash
set -e
ulimit -s 8192
export PYTHONDONTWRITEBYTECODE=1
python3 -c 'assert int(open("/proc/meminfo").read().split("MemAvailable:")[1].split()[0]) >= 10485760'
make -j2 build/kemgu build/kdl_runtime.o
d=$(mktemp -d build/olcum138-XXXXXX)
for ikili in eski taban; do
    rev=2a4bbc52
    if [ "$ikili" = eski ]; then rev=9ef6234a; fi
    mkdir "$d/$ikili-src"
    cp selfhost/konak.kem "$d/$ikili-src/"
    git show "$rev:selfhost/codegen.kem" > "$d/$ikili-src/codegen.kem"
    build/kurucu --llvm --tahliye "$d/$ikili-src/codegen.kem" > "$d/$ikili.ll"
    clang -O2 -flto -x ir "$d/$ikili.ll" -x none build/kdl_runtime_lto.o -o "$d/$ikili"
done
python3 -B tools/derleme/olcum138.py "$d/eski" "$d/taban" 17 9 > "$d/ilk.tsv"
python3 -B tools/derleme/ozet138.py "$d/ilk.tsv" 9 --tarihsel
python3 -B tools/derleme/olcum138.py "$d/taban" build/codegen 17 11 > "$d/son.tsv"
python3 -B tools/derleme/ozet138.py "$d/son.tsv" 11
cp "$d/taban" "$d/ayriA"
cp build/codegen "$d/ayriB"
python3 -B tools/derleme/olcum138.py "$d/ayriA" "$d/ayriB" 17 11 > "$d/ayri.tsv"
python3 -B tools/derleme/ozet138.py "$d/ayri.tsv" 11
python3 -B tools/derleme/olcum138.py "$d/eski" build/codegen 17 11 kabuk > "$d/eski2.tsv"
python3 -B tools/derleme/ozet138.py "$d/eski2.tsv" 11 --tarihsel
python3 -B tools/derleme/dokum138.py "$d/taban-src/codegen.kem" "$d/taban.ll" "$d/taban"
python3 -B tools/derleme/dokum138.py selfhost/codegen.kem build/codegen.ll build/codegen
python3 -B tools/derleme/dogrula138.py "$d/taban" build/codegen
ASAN_OPTIONS=detect_leaks=0:halt_on_error=1 python3 -B tools/derleme/asan138.py "$d/taban" build/codegen.ll
python3 -B tools/derleme/bozma138.py
make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_yukleyici138
```

Her derlemeye başlamadan önce kullanılabilir belleğin 10 GiB üstünde
olduğunu doğrulayın. Ölçümlere özgü betikler bunu ayrıca denetler.
`--tarihsel` yalnız Dalga 130 öncesi IR farkına izin verir.
Özet sütunları girdi, kip, ilk CPU µs ve KiB, ikinci CPU µs ve KiB,
çift oranı ortancası, ikinci ikilinin hızlı olduğu çift sayısı ve ikinci
ikilinin en yüksek KiB değeridir. Ham tablolarda ikinci ikili
`aday=1` ile işaretlenmiştir. `eşit` ilk süreçte boş karşılaştırmayı
`-` ile gösterir. İkinci süreçte 1 iki akışın ve çıkış kodunun aynı
olduğunu, 0 farkı gösterir.

Kapı sayaçları sırasıyla okuma, sözcükleme, ayrıştırma, imza aktarımı,
modül yükleme ve imza hazırlığıdır. Kapasite, ana yükleme dönüşünde
geçici KEMGU kopyasında ölçülür. Sınır ilk ölçümde 135000000 bayttı; 02.01.2027'den beri kaynak baytı başına 85 bayttır.
Zaman yalnız raporlanır. Süreç CPU ve RSS için küçük C başlatıcısı
`wait4` kullanır. Sayaçlı derleyici geçici dizinle birlikte silinir.

Sıfır ve tek modül için iki sürümün ikişer kopyası yalnız süre
ölçümüne ayrılır. Bir turda A1, B1, B2, A2 dizisi çalışır. Her tur
başlangıcı bir konum kayar. Her kopyanın işlemci süresi µs cinsindendir.
Özetin son iki sütunu aynı turdaki B ortalaması eksi A ortalamasının
ortancası ve aynı sürümün kopyaları arasındaki mutlak farkların
ortancasıdır.

```bash
python3 -B tools/derleme/sig138.py "$d/taban" build/codegen 17 128 > "$d/kisa.tsv"
python3 -B tools/derleme/sig138.py özet "$d/kisa.tsv"
```
