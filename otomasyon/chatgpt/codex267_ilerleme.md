# Dalga 267 · H7 sürücü konak süresi

31 Aralık 2026, İstanbul. Başlangıç 00.03. Dal `codex/dalga267`, görev 88267896b, taban `h0/k121` (0cb08bb52).
Son paralel koşum eki geçerli. Seçimi `python3 -B tools/kapi/kapi_secici.py --taban h0/k121` ile önizledim. Yalnız görev ve kapanış kapılarını çalıştırdım. Tam, geniş ve dayanıklılık takımları çalışmadı. Makine sınırı nedeniyle en çok iki make işçisi, aynı anda tek QEMU kullandım.

- [x] 1. Süre ve işlemci. 00.04’te başlayan `make -k -j1 calistir_surucu_konak` 702.08 sn, 00.15’te başlayan `-j2` 449.10 sn. Her ikisi de 77/77 tarif, çıkış 0. Alt hedefler [taban tablosunda](../../docs/drivers/codex267_once.tsv). En uzun üç seri iş Araç 222, dil kuralı 134 ve Paket 263.
