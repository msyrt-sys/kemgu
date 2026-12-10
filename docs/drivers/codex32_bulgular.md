# Dalga 32 bulguları

## ext3 kâhini

- `debugfs` 1.47.0, iç günlükteki tanımlayıcı etiketine sıfır UUID
  yazdı. Gerçek UUID günlük süper bloğunda kaldı. KEMGU iç günlükte
  sıfır UUID'yi ve süper bloktaki UUID'yi kabul ediyor.
- `e2fsck -fn` kirli imajda günlük oynatmayı atladığını yazıyor.
  Kâhin önce kopyada `debugfs journal_run`, ardından `e2fsck -fn`
  çalıştırıyor. Konuk diski ayrı tutuluyor ve SHA-256 ile doğrulanıyor.

## FAT32 konak aracı

- `mtype`, `mdir` ve `mcopy` bu makinenin PATH'inde bulunmadı. Yerel
  Python FAT okuyucusu ve `fsck.fat` ile imaj doğrulandı. `mtype`
  karşılaştırması kâhinde araç bulunduğunda çalışır.

## C32-001 · Öz derleyicide yapı işaretçisini doğrudan dönüştürüp okuma

Şu en küçük ARM64 örneğinde dönüştürmenin sonucu önce bir
değişkene bağlanınca iki derleyici de geçerli IR üretiyor.

```kem
yapı Kare { x: tam64; }
işlev main() -> tam32 {
    güvensiz {
        değişken nesne: Kare=Kare {x:42};
        değişken kaynak: &değişken Kare=&değişken nesne;
        değişken adres: tam64=(kaynak olarak *Kare) olarak tam64;
        değişken oku: Kare=*(adres olarak *Kare);
        ver oku.x olarak tam32;
    }
}
```

`build/kemgu --llvm --mimari arm64` ve
`build/codegen --llvm --mimari arm64` çıktıları
`clang -target aarch64-none-elf -x ir -c` ile sınandı.
C çıktısı rc=0. Öz derleyici i32 yükünü `store %Kare %14`
içinde kullandı ve Clang rc=1 verdi. ARM çiziminde
`değişken kayıt: *Kare=adres olarak *Kare` biçiminden sonra
`*kayıt` okuması kullanıldı. Ham kayıt `build/d32-15-struct-ir.log`.
