# Dalga 231 ilerlemesi

Taban `a3d28d855` (ebeveyn `699d706f7`). Başlangıç 12.38 TSİ.
Paylaşımlı koşumda seri QEMU, make -j1 veya -j2 kullanıldı.
Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 12.41 — ARM64 ve x86_64 TCG, 12 olay × 2, ilk kare dahil
   1280×800 RGB tam çizimle eşit. ARM64 ilk çizim 8675104 komut,
   imleç 130807 komut ve 28 piksel. x86 ilk denemede altı nesne eksikti.
   X86_KAHIN_ON nesnelerini kurduktan sonra koşum geçti. Seçici yeni
   ölçüm dosyasına test_tumu seçtiği için test_secili başlatılmadı.
