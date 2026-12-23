# Dalga 82 · C emekliliği

23.12.2026, Linux aarch64, başlangıç 16.43 TSİ. Taban f676834b, görev e58d0a5a.
Tüm make çağrılarında KEMGU_TEK=1. build/kemgu ile build/codegen SHA-256
06805e96… eşit, build/kemgu_c e921adb1… ayrı.

## A · Envanter

`python3 tools/altin/envanter.py --iz build/iz82.json` (yenilemek için `--yaz`).
Make tariflerinden 23 bağlı dosya. Geçici test kopyalarındaki onayları çalıştırdım.
12 ölçüm ve 5 dayanıklılık döngüsünü çağrı yerinden saydım. 973 satır, ayrıca 19
bağımsız dosya. 471 denetim ve 21 LSP karşılığı ölçüldü (LSP 58/58).
265 denetim, 5 LSP oturumu ve 22 IR aktarım adayı, 189 iç yapı. Gömülü bir girdinin
tip denetiminden geçmesi tek başına sözcük, AST ya da bölge kanıtı sayılmadı.

Beş LSP oturumunu aynı adlı ancak farklı girdili örneklere eşlemedim.
C testinin gerçek JSON-RPC isteklerini yakaladım. Her beşinde de iki
derleyicinin bütün yanıtları ve çıkışları aynı. Envanter kopyasından bir
başlık silindi, ayrıca bir davranış değiştirildi (birer eşleşme). İkisi
de rc 1, temiz yeniden üretim rc 0.

16.51 TSİ. `make test_secili TABAN=f676834b` rc 0, 5 hedef, kayıt 314,
BELGE15 iki kez 6 kaynak / 178 komut, 115 konu. ATLANDI yok.

## B · C mirası

`make calistir_c_mirasi` iki derleyicide 292/292. 104 sözcük,
100 AST, 5 AST ve tanı, 56 yalnız tanı, 5 LSP, 22 yapı beklentisi.
Açık listedeki 7 tanı ayrışması ayrı sütunda, iki sonuç da denetleniyor.

117 satır önceki gömülü kaynağı kullanıyor. Miras dizininde 176 .kem
(beş LSP belgesi ve matematik modülü dahil). `MIRAS_C=` ile 292/292.
`python3 tests/altin/miras_test.py --derleyici build/codegen` sözcük,
AST, bölge, tanı sütunu ve kayıtlı farkta birer değiştirme, beşi de yakalandı.

Kök include seçiciyi test_tumu'ya geçirdiğinden önce
`BUILD=build C_DERLEYICI=build/kemgu_c MAKEFILES=tests/drivers/mk/82-altin.mk make KEMGU_TEK=1 test_secili TABAN=b2e124a0`.
İlk koşum rc 2, yüzey haritası varsayılan kipte üretilmişti (187).
KEMGU_TEK=1 ile yeniden üretildi (221). İkinci koşum rc 0, 8 hedef,
köprü 319/319, BELGE15 iki kez, ATLANDI 0. 17.12 TSİ.
Include sonrası kök kayıt 315, yüzey ve miras rc 0.
