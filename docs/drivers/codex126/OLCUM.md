# H0 ölçümü

Her satır ayrı bir süreç. 0 taban, 1 aday. Çift numarası sıfırdan başlar.
Çift sayılarda önce taban, tek sayılarda önce aday çalıştı. CPU 19,
monotonik saat, wait4 kullanıcı ve sistem süreleri toplamı, ru_maxrss.
Küçük örneklerde başlatıcının RSS değeri alt sınır olabilir.
Süreler ve RSS için ortanca kullanıldı. Ham sonuçlar tek.tsv ve son.tsv içinde.

| Girdi ve kip | Duvar ms | CPU ms | Tepe KiB |
|---|---:|---:|---:|
| x86_64 check | 596,197 → 584,269 | 578,536 → 572,246 | 89920 → 89700 |
| x86_64 llvm | 1117,973 → 1098,265 | 1083,104 → 1074,580 | 120140 → 119668 |
| ARM64 check | 657,905 → 655,116 | 633,708 → 632,310 | 111972 → 111788 |
| ARM64 llvm | 1026,347 → 991,350 | 1004,205 → 972,804 | 111028 → 110984 |

x86 girdisi test/olcum/derleme_harness.sh kabuk bileşimi, --mimari x86_64-none.
ARM girdisi Makefile kem_os_comb.kem bileşimi, --mimari arm64, LLVM'de
ayrıca --tahliye. İkisinde de test/x86_heap_bagla.py uygulandı.
Her kipte çıktılar karşılaştırıldıktan sonra 41 çift çalıştı.
Her iki ikili de clang -O2 -flto ve build/kdl_runtime_lto.o ile bağlandı.
Ölçüm paylaşılan makinede yapıldı. Küçük farklar istatistiksel kesinlik taşımaz.

## Tek başına ölçümler

Her biri doğrudan tabana uygulanmış kopya. İki taraf da clang -O0 ve
build/kdl_runtime.o ile bağlandı. 7 çift. İlk sütun Dalga 124 numarası.
Aileler aile.kaynak(ad, n, False) ile üretildi. Son satır ortak kapasite
değişikliği ve x86 kabuğudur. Kazançsız bir öneri kalmadı.

| No | Aile | n | Kip | CPU ms |
|---|---|---:|---|---:|
| 1 | çeşit | 4000 | check | 323.53 → 21.80 |
| 2 | özellik | 4800 | llvm | 276.05 → 68.31 |
| 3 | somut | 4800 | llvm | 311.39 → 242.69 |
| 4 | bağ | 10000 | llvm | 223.54 → 97.35 |
| 5 | modül | 6400 | check | 301.96 → 260.01 |
| 6 | modüller | 1600 | check | 200.14 → 162.75 |
| 8 | iç_dizi | 2400 | llvm | 417.32 → 46.25 |
| 9 | desen_yapı | 4800 | check | 305.07 → 55.09 |
| 10 | gerçekzamanlı | 6400 | check | 274.30 → 59.38 |
| 11 | opak | 9600 | check | 165.82 → 52.99 |
| 13 | modül | 9600 | check | 623.68 → 234.38 |
| 14 | değişebilir | 8000 | check | 278.83 → 109.79 |
| 15 | imha | 8000 | check | 328.05 → 152.18 |
| ortak | tablo | kabuk | check | 1358.44 → 1344.69 |
