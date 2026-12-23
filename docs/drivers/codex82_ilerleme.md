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
