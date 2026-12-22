# Dalga 81 · Ölçülen ayrışmalar

AArch64 Linux, b39c4ad8 derleyici tabanı. Her örneği ayrı ayrı UTF-8
olarak `build/olcu.kem` içine koy. C için `d=kemgu`, KEMGU için
`d=codegen` seç. İlk iki komut tanı, sonraki üçü yürütme ölçümüdür.
Bir adım başarısızsa o dosyanın devamını çalıştırma.

```sh
build/$d --check build/olcu.kem
build/$d --checkdump build/olcu.kem
build/$d --llvm build/olcu.kem > build/olcu-$d.ll
clang -x ir build/olcu-$d.ll -x none build/kdl_runtime.o -o build/olcu-$d.exe
build/olcu-$d.exe
```

## C81-001 · Sözcük sayısı

H2 metnindeki 41 sayısı eskimiş. `src/anahtar_kelime.c` içinde
46 kayıt var. Eski `make calistir_anahtar_kelime_kapisi` rc 0 ile 41
bildiriyor. Yorum sütununda ek açıklaması olan `genel`, `küresel`,
`satıriçi_asm`, `çeşit` ve `çıplak` kalıba uymuyor.
İki derleyicinin `--token` çıktısında 46 ad da beklenen simgeyi verdi. `python3 -B tools/belge/dil_uret.py` ile her adı
bitişik C dizgilerinden çöz ve bayt uzunluğuyla karşılaştır.
`işlev main() -> tam32 { değişken için = 7; ver 0; }` biçiminde
ayrılmış bir ad kullanıldığında iki ayrıştırıcı da P080 verir.

## C81-002 · Metin kaçışları

```kemgu
işlev main() -> tam32 { yazdir_metin("a\nb"); ver 0; }
```

Eski lexer belgesi §3'te satır sonu vaat eder. İki derleyicide
`--checkdump` OK. Her iki çıktı tek satır `a\nb`, rc 0.

## C81-003 · Karakter literali

```kemgu
işlev main() -> tam32 { yazdir_tam('ç' olarak tam32); ver 0; }
```

İki derleyicide OK, çıktı 195, rc 0. Python ile
`"ç".encode()[0] == 195` ve `ord("ç") == 231`. Çok baytlı karakterin
ilk baytı kullanılıyor.

## C81-004 · Türkçe küresel ad ve işlev değeri

```kemgu
küresel değişken ç: tam32 = 2;
işlev main() -> tam32 { güvensiz { ver ç; } }
```

İki `--check` ve `--llvm` rc 0. C bağlanır ve 2 döner. KEMGU çıktısında
`@ç = internal global i32 2` için Clang rc 1, `expected top-level entity`.

```kemgu
işlev artı(n: tam32) -> tam32 { ver n + 1; }
işlev main() -> tam32 {
    değişken f: işlev(tam32) -> tam32 = artı;
    yazdir_tam(f(3));
    ver 0;
}
```

Her iki denetim ve IR üretimi başarılı. C çıktısı 4, rc 0.
KEMGU çıktısında `ptr @artı` için Clang rc 1,
`expected ',' as start of index list`. Çalışan örnekler bu iki
konumda ASCII ad kullanır.

## C81-005 · Tanı metinleri

```kemgu
işlev f(x: Dizi<tam32, tam32>) {}
```

Her iki `--check` rc 1, döküm `P318b 1 13`. C iletisi
`Dizi<T> tam olarak bir tip argumani gerektirir`. KEMGU
`hata[P318b]:` sonrasında boş metin yazıyor. P000 ise yalnız KEMGU
ileti tablosunda. DT-TIP-001'in olumsuz örneğinde C
`degisken tip annot ile baslangic uyumsuz`, KEMGU `tip uyumsuz`
veriyor. İki konum da T001, satır 2, sütun 5.

## C81-006 · Yığın dizisi paniği

```kemgu
işlev main() -> tam32 { değişken d = [4]; ver d[1]; }
```

İki derleyicide denetim ve bağlama başarılı. İki süreç de SIGABRT
ile sonlanıyor. C stderr `PANIK: dizi sinir ihlali (stack)`, KEMGU
stderr `PANIK: dizi sınır ihlali (i=1, boyut=1)`. Açık `Dizi<tam32>`
bildiriminde her ikisi ikinci iletiyi veriyor.

## C81-007 · Parametrede kanal yönü

```kemgu
işlev gönder(k: alan<tam32>) { kanal_gönder(k, 5); }
```

C `--check` rc 1, DRF007 1:48. KEMGU `--check` OK, rc 0.
`alan(k)` ile üretilen yerel uçta iki derleyici de reddediyor.
Yerel biçim DT-ES-004 altında kapılıdır.

## C81-008 · Sabite atama

```kemgu
sabit BOY: tam32 = 4;
işlev main() -> tam32 { BOY = 3; ver BOY; }
```

İki `--check` ve `--llvm` rc 0. C sonucu 4, atama etkisiz.
KEMGU için Clang rc 1, `ret i32 4` öncesinde `expected value token`.

## C81-009 · BOM ve kapanmayan yorum

```sh
printf '\357\273\277işlev main() -> tam32 { ver 0; }\n' > build/olcu.kem
```

Eski lexer belgesine göre BOM atlanır. Dökümde C sırasıyla
`L005 1 1`, `P001 1 1`, `L005 1 2`, `L005 1 3` veriyor.
KEMGU yalnız `P001 1 1` veriyor.

```kemgu
işlev main() -> tam32 { ver 0; } /* son
```

Lexer belgesi §5.3 hata öngörür. Her iki döküm OK.

## Eski belgeler için yönlendirme önerisi

Tanımda listelenen eski belirtimlerin başına konabilecek tek satır
aşağıdadır. Dosyalar değiştirilmedi.

> 1.0 dil kuralları için [KEMGU Dil Tanımı 1.0](dil/KEMGU_Dil_Tanimi_1.0.md) belgesine bakın.

## 1.0 sonrası

Dinamik yöntem çağrısı (D8e) ve öğretici kitaba doğrudan kural
bağlantıları bu değişikliğin dışındadır.

## Önerilen LOOP metni

H2 için sürümlü dil tanımı, numaralı kurallar ve iki derleyiciyle
çalışan örnekler eklendi. `make calistir_dil_tanimi` üretim
tablolarını, iç bağlantıları ve örnekleri denetler. Açık kararlar
ve C81 bulguları kapanmadan donma kararı verilmedi.
