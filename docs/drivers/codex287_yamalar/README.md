# C287-001 · Boyu sorulan metinde gereksiz atlama

[On iki satırlık örnekte](C287-001.kem.in) iki nokta ile ayrılan
parçalar 7 tabanında katlanıyor. Başlangıç indisi dışarıdan geliyor.
Clang 18.1.3 x86_64 Linux -O2 çıktısında iki geçerli yük içeren
tur 34 komuttu. İkinci yükten sonraki atlama ile bir yazmaç kopyası
kalkınca 32 komut oldu. ARM64'te tek yükte 13 komut korundu.

Uygulanan yama [üreticide](../../../selfhost/codegen.kem).
`bg_topla` hem boyu hem baytı kullanılan adları zaten işaretliyor.
Döngüdeki okumada aynı yardımcının ağırlıklı kopyasını çağır.
İşaretsiz indis karşılaştırması, NUL araması, sıfır dönüşü ve
negatif boy tuzağı yerlerinde kalır. Bu bir kod yerleşimi kusuru.
Yanlış hesap veya eksik sınır denetimi gözlemlenmedi.

İki konak ikilisini sırasıyla DERLEYICI olarak kullanın.

```sh
/home/msyrt/sinirli.sh "$DERLEYICI" --llvm docs/drivers/codex287_yamalar/C287-001.kem.in > build/d287/ornek.ll
clang --target=x86_64-linux-gnu -O2 -S build/d287/ornek.ll -o -
```
