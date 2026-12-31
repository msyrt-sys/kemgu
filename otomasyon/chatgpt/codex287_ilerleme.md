# Dalga 287 · Yerel koşum

31 Aralık, TSİ. Dal codex/dalga287, taban h0/k121 (5864f59f7),
görev 215b5d9b3. ARM64 Linux, Clang ve LLVM 18.1.3. Elle üretilen
programları sinirli.sh içinde çalıştırdım. En çok -j2 ve tek QEMU.

## 1. Makine kodu · 05.14–05.21

[İki hedefin dökümü](../../docs/drivers/codex287_dokum.md). Geçici
x86_64 Linux konaklı üreticide tarama IR farkı yalnız triple satırı.
`make -j2 test_secili TABAN=h0/k121` çıkış 0. Belge kapısı 9/9,
BELGE15 QEMU 8 kaynak ve 178 komut, üretilen 65 dosya güncel.
Küçük tur sayısı 123'ü önce tohum sanmıştım. tools/hiz/olc.py'deki
24 ile 3.500 turda bağımsız toplam, KEMGU ve C 12.751.000.

## 2. Beş tarama · 05.16–05.21

İlk kapının derleme ve QEMU süresinde ayrı dizinde hazırlandı.
Beş iş × (2.048 girdi × 6 başlangıç + 1 uzun girdi) her birinde
-O0, -O2 ve -O3'te C ile eşleşti. LF 10→11, son rakam 57→56,
ters bölü 92→91, bölü 47→46, boşluk 32→31 tek tek değişince
-O2'de derlendiler ve sırayla 10, 11, 12, 13, 14 ile düştüler.
Başlangıç ARM64 adetleri 46.099, 41.233, 44.312, 33.809, 34.960.
Seçicinin ön izlemesi yeni tests/tarama287 yollarına test_tumu
verdi. Paralel koşum eki gereği bu seçim çalıştırılmadı.
