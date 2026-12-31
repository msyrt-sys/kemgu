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
