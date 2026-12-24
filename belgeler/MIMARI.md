# KEMGU derleyicisinin yapısı

Derleyicinin giriş noktası [codegen.kem](../selfhost/codegen.kem).
[Tohum açıcı](../tools/tohum/ac.py) sıkıştırılmış LLVM ara kodunu
doğrular. [Derleme kuralları](../Makefile) bu kod ile çalışma zamanını
bağlar ve ilk derleyiciyi kurar. Bu araç aynı KEMGU kaynağından
`build/codegen` üretir. `build/kemgu` onun kopyasıdır.

## Kaynaktan programa

`--check` ile kaynağı denetle. `--llvm` ile üretilen ara kodu bir
dosyaya yönlendir. Konak için Clang ile bağlarken
[çalışma zamanı](../runtime/kdl_runtime.c) nesnesini ekle.
[İlk örnek](../README.md) bu yolu gösterir.

## ARM64 ve x86_64

Çekirdek ve konuk programlarının giriş adresleri ve çalışma zamanları
konak programından farklıdır. [İşletim sistemi mimarisine](KEMGU_OS_Mimari.md)
ve [x86_64 kullanıcı ELF aracına](../tests/qemu/surec_elf.py) bak.
C derleyicisinin [eski yapısı](arsiv/MIMARI.md) tarihsel başvurudur.
