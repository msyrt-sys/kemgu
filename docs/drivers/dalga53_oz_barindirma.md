# Dalga 53 · Konukta LLVM IR üretimi

`kemgu.elf --llvm` var olan self-host sürücüsünün `llvm_ana`
işlevini çağırır. Konuk hedefi `x86_64-unknown-none-elf`.
Konak karşılaştırması aynı hedefle yapılır.

```sh
build/codegen --llvm --mimari x86_64-none kaynak.kem
make -f tests/drivers/Makefile.drivers dalga53-llvm
```

C derleyicisiyle hazırlanan kullanıcı ELF'i 650.424 B, self-host
derleyicisiyle hazırlanan ELF 675.200 B oldu. Her ELF üç yükleme
segmentiyle bağlandı. Kâhin iki ELF'te de bir tamsayı programını,
bir Türkçe tanımlayıcıyı ve bir `kesirli64` sabitini bayt bayt
denetledi. Eksik dosyada, tip hatasında ve sözdizimi hatasında
çıkış 1 ve tanı geldi. Konak tip ve sözdizimi tanılarıyla metin aynıydı.

`kesirli32` sabit yuvarlama yolu yazılım aritmetiği gerektirir.
Bağlayıcıda görülen yerleşikler `metin_kesirli_gecerli`,
`metin_kesirli`, `kesirli_metin` ve `__adddf3` gibi on
yazılım aritmetiği işlevidir. Konuk bu yola girerse tanı verip
çıkış 1 ile durur. Hedeflenen küçük IR örnekleri bu yolu kullanmaz.

Binary64 sözcük dönüşümü için aynı C yordamı konak kâhinine ve
iki x86_64 kullanıcı ELF'ine bağlanır. Kâhin Python'un `float()`
ve `repr()` gidiş dönüşünü kullanır. Metin baytları KEMGU
konak biçiminin 15–17 hanelik `%g` kuralını izler. Bu kuralın
tam sayı ve üs yazımı Python'un `repr()` yazımından farklıdır.
