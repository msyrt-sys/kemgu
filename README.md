# KEMGU

KEMGU, Türkçe sözdizimiyle sistem programları yazmak için geliştirilen bir
dil. Derleyici de KEMGU ile yazıldı. KEMGU-OS, bu dille geliştirilen ve
QEMU'da deneyebileceğin araştırma işletim sistemi.

## Beş dakikada ilk program

[Konak paketlerini hazırla](belgeler/KEMGU_Kurulum.md). Depo kökünde
Linux için `make all build/kdl_runtime.o`, Windows MSYS2 için
`mingw32-make all build/kdl_runtime.o` çalıştır. İlk derleme depodaki
tohumu kullanır. Süre makineye bağlıdır.

`ilk.kem` dosyasına şunu yaz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(6 * 7);
    ver 0;
}
```
```cikti
42
```

Aynı kabukta derle ve çalıştır. Tek satırda `42` görmelisin.

```bash
./build/kemgu --llvm ilk.kem > build/ilk.ll
clang build/ilk.ll build/kdl_runtime.o -o build/ilk.exe
./build/ilk.exe
```

## Devam et

- [Kurulum ve QEMU'da ilk açılış](belgeler/KEMGU_Kurulum.md)
- [Dil kitabı](belgeler/kitap/01-baslangic.md) ve [dil tanımı](belgeler/dil/KEMGU_Dil_Tanimi_1.0.md)
- [KEMGU-OS kullanıcı kılavuzu](belgeler/KEMGU_OS_Kullanici_Kilavuzu.md)
- [KEMGU-OS için program yazma](belgeler/KEMGU_OS_Program_Yazma.md)
- [1.0 sürüm notları taslağı](belgeler/Surum_Notlari_1.0.md)
- [Katkı rehberi](CONTRIBUTING.md)
