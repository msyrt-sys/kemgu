# Dalga 28 bulguları

## C28-001 — İç içe yapı alanından işlev çağrısı

```kemgu
yapı A { oku: işlev(tam32) -> sonuç<tam32,metin>; }
yapı B { a: A; }
işlev iki(x: tam32) -> sonuç<tam32,metin> { ver tamam(x+2); }
işlev main() -> tam32 {
    değişken t: B = B {a:A {oku:iki}};
    eşleş t.a.oku(4) {
        hata(e) => { yazdir_metin(e); ver 1; }
        tamam(n) => { eğer n==6 { ver 0; } ver 2; }
    }
}
```

Kaynağı `build/d28-c001.kem` olarak kaydet. `build/kemgu --llvm` ve
`build/codegen --llvm` ile ayrı IR üret. Her IR'yi
`clang -x ir DOSYA.ll -x none build/kdl_runtime.o -o IKILI` ile bağla.
C derleyicisiyle ikili çıkış kodu 0. Self-host IR'sinde
`icmp eq { ptr, ptr } %20, 6` için clang
`error: integer constant must have integer type` veriyor.
ext2 değişiklik planı G/Ç işlevlerini doğrudan parametre olarak alıyor.
