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

## C28-002 — İçe aktarılan modülün yerel işlevini değer olarak geçirme

`build/d28_c002_mod.kem`:

```kemgu
işlev ekle_iki(x: tam32) -> tam32 { ver x+2; }
işlev cagir(f: işlev(tam32) -> tam32) -> tam32 { ver f(4); }
genel işlev dene() -> tam32 { ver cagir(ekle_iki); }
```

`build/d28_c002.kem`:

```kemgu
kullan build::d28_c002_mod::{ dene };
işlev main() -> tam32 {
    eğer dene()==6 { ver 0; }
    ver 1;
}
```

`build/kemgu --llvm build/d28_c002.kem` çıkış 1 ve
`codegen hatasi (desteklenmeyen sekil): tanimsiz tanimlayici`.
`build/codegen --llvm build/d28_c002.kem` IR üretiyor ve clang ile bağlı
ikili çıkış 0 veriyor. Çerçeve aktarım çağrısını kabuk giriş noktası sağlıyor.

## C28-003 — Çıplak işlevin sıradan geri çağrı olarak geçirilmesi

```kemgu
çıplak işlev ayni(x: tam32) -> tam32 { ver x; }
işlev cagir(f: işlev(tam32) -> tam32) -> tam32 { ver f(23); }
işlev main() -> tam32 {
    eğer cagir(ayni)==23 { ver 0; }
    ver 1;
}
```

Her iki `--llvm` temiz IR üretti. `clang -x ir DOSYA.ll -x none
build/kdl_runtime.o -o IKILI` ile bağlanan ikililerin ikisi de beklenen
0 yerine 1 döndü. IR çağrı yerinde çıplak işlevin imzasında bulunmayan
örtük bölge argümanı var. Gzip, çıplak bayt G/Ç'sini normal işlev
sarmallarıyla çağırıyor.

## C28-004 — İşaretçi çözme ile dönüştürmede tanı paritesi

```kemgu
çıplak işlev oku(p: *tam8) -> tam32 {
    ver *p olarak tam32;
}
işlev main() -> tam32 { ver 0; }
```

C `--llvm` çıkış 1 ve T001 verdi. Self-host `--llvm` çıkış 0
verip `load volatile i32, ptr %3` üretti. `clang -x ir -c`
çıktıyı `'%3' defined with type 'i32' but expected 'ptr'` ile
reddetti. Çalışma zamanı çözme işlemini `(*p) olarak tam32`
biçiminde parantezli yazıyor.
