# Dalga 56 bulguları

## C56-001 · Kaynak üreten programda tırnaklar

[Lexer belirtimi](../../belgeler/KEMGU_Lexer_Spesifikasyonu.md#L172)
`\"` kaçışı için çift tırnak tanımlar. Spark'ta iki derleyici de
ters eğik çizgileri çıktıda korudu. Tekrar için aşağıdaki kaynağı
`build/tirnak.kem` olarak kaydedin.

```kem
işlev main() -> tam32 {
    yazdir_metin("\"a\"");
    ver 0;
}
```

```sh
make build/kdl_runtime.o
for d in kemgu codegen; do
    build/$d --llvm build/tirnak.kem > build/$d.ll
    clang -O0 -x ir build/$d.ll -x none build/kdl_runtime.o -o build/$d-tirnak
    build/$d-tirnak
done
```

C ve self-host çıkışı 0, her iki stdout `\"a\"` ve satır sonu.
Beklenen `"a"` ve satır sonu. Konukta üretilen ulke.kem dosyasında
bu yüzden 3. satır 35. sütunda P010 ve P150 görüldü. Örnek kurucusu
tırnağı `kod_metin(34)` ile üretiyor.

## C56-002 · Ham metin ifadesi

`işlev main() -> tam32 { yazdir_metin(r#"a"#); ver 0; }` kaynağı
`build/ham.kem` içindeyken `build/kemgu --llvm build/ham.kem`
ve `build/codegen --llvm build/ham.kem` çıkışı 1. C ilk tanısı
`hata[P010]: ifade bekleniyor` konumu 1:39, self-host ilk tanısı
`P010 1 39`. Belirtimdeki ham metin örneği genel ifade konumunda
kabul edilmiyor. Satıriçi asm şablonları ayrı yoldan geçiyor.
Bu iki kayıtta da derleyiciye müdahale edilmedi.
