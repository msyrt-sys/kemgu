# KEMGU Tree-sitter taslağı

Bu klasör bağımsız ayrıştırıcı üretimi için bir başlangıçtır. Üst dizindeki
`kemgu_sozcukler.json` dosyası gerekir. CLI ve Node kurulu olmadığından
ayrıştırıcı üretilmedi. `dugumler.json` gözden geçirilecek adlandırılmış
düğüm ve alan listesidir. Üretecin gerçek `src/node-types.json` çıktısı
ayrıca karşılaştırılmalıdır.

Yerel araçlar hazır olduğunda klasörde `tree-sitter generate` çalıştırın.
`tree-sitter parse ../../linguist/samples/KEMGU/*.kem` ile örneklerde
ERROR ve MISSING düğümlerini inceleyin. `yol` ile `cagri` arasında
`::` önekini paylaşan yol ve tür argümanı durumları özellikle sınanmalı.
Türkçe isimleri, ikili işlem önceliklerini ve bir karakter silindikten
sonra artımlı toparlanmayı ayrı örneklerde karşılaştırın.

Kapsam işlev, yapı, çeşit, modül, değişken, eşleşme, temel ifadeler ve
tiplerdir. `islev.ad` tanım adını, `cagri.hedef` çağrılan ifadeyi,
`ikili.sol` ve `ikili.sag` işlem taraflarını gösterir. `_` ile başlayan
kurallar görünmez. Taslakta blok yorum tek düzeyli, ham dizgi sıfır veya
bir # ile sınırlıdır. İç içe yorumlar ve genel ham dizgi sınırlayıcıları
için dış tarayıcı gereksinimi değerlendirilmelidir. Özellik, uygula,
satıriçi_asm ve lambda henüz kapsanmıyor. Bu taslak VS Code paketine
bağlı değildir.
