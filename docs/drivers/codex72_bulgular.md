# Dalga 72 bulguları

## C72-001 · Bağımsız eski lexer ile güncel derleyiciler ayrışıyor

`make calistir_lexer_bootstrap` ayrı bir deneydir. `selfhost/lexer.kem`
ile C arasında 1880/2108 eşit, 228 dosya farklı (rc=2). İlk beş farkta
`çıplak` görüldü. Editör korpusu bu listede yok. En küçük tekrar aşağıda.

```sh
printf 'çıplak\n' >build/tek.kem
build/kemgu --token build/tek.kem
build/codegen --token build/tek.kem
build/kemgu --llvm selfhost/lexer.kem >build/lex.ll
clang -x ir build/lex.ll -x none build/kdl_runtime.o -o build/lex
build/lex build/tek.kem
```

C ve güncel self ilk satırda `CIPLAK 1 1 0 8`, bağımsız eski lexer
`TANIMLAYICI 1 1 0 8` üretti. Üçünde de son satır `DOSYA_SONU 2 1 9 0`.
Derleyici kaynakları değişmedi. `EDITOR_SELF=1 make calistir_editor_gramer`
güncel iki derleyicinin tam dökümlerini karşılaştırır.

## Doğrulama sınırları

Çalışma alanında Node, npm, VS Code ve tree-sitter CLI yoktu. İndirme
yapılmadı. Vim 9.1 ve GJS vardı. Paketlerin gerçek editör içindeki
görünümü ile Windows koşumu doğrulanmadı. Dil istatistiği Git nesnelerini
sayar. Linguist kataloğuyla karşılaştırma ve lisans kararı bekliyor.
