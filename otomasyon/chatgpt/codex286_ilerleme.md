# Dalga 286 · Kitaplık hızı

31 Aralık 2026, ARM64 Linux, h0/k121 (f577e24ab), görev 273796ff1.
Başlangıç 03.43. Dal codex/dalga286. Komutları depo kökünde, üretilen
programları /home/msyrt/sinirli.sh altında çalıştırdım.

## 1 · 03.49

`python3 -B tests/kithiz286/olc.py --taban h0/k121 --tur 61`
ile [taban](../../docs/drivers/codex286_taban.tsv) ölçüldü. 20 × 3 girdide
T, K ve C her kipte Python ile aynı çıktıyı verdi. Aynı kaynağı iki
ayrı modül adıyla derleyince 60/60 komut ve ayırma sayısı eşit.
İlk denemede tek çağrı 0 ns ölçüldü. Küçük çağrıları grupladım.
CPU 19, bir dakikalık yük 27,49. `test_secili` ön seçimi h0/k121
için test_tumu verdi. Paralel koşum kuralı gereği başlatılmadı.

## 2 · 03.50

[Beş fark](../../docs/drivers/codex286_neden.md) için Clang -O3 LLVM
çıktısı ve ayırma sayıları incelendi. Seçim yine test_tumu, çalıştırılmadı.
