# Dalga 163 · Yer, tip ve işlem

## C163-001 · Açılan metin başvurusunda eşitlik içerikle uyuşmuyor

[DT-BEL-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-001)
uyarınca `*r` gösterilen değeri verir.
[DT-TIP-013](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-013)
metinlerde içeriği karşılaştırır. Aşağıdaki iki karşılaştırmanın da
işlenenleri metindir. İki ayrı birleştirmeyle aynı içerik üretildi.

```kemgu
işlev main() -> tam32 {
    değişken x = metin_birlestir("k", "emgu");
    değişken y = metin_birlestir("k", "emgu");
    değişken r = &x;
    eğer x == y { yazdir_tam(1); } değilse { yazdir_tam(0); }
    eğer (*r) == y { yazdir_tam(1); } değilse { yazdir_tam(0); }
    ver 0;
}
```

Beklenen satırlar `1` ve `1`. ARM64'te hem -O0 hem -O2 ile gelen
`1` ve `0`, çıkış 0. Kaynağı `build/mini163.kem` olarak kaydettikten sonra
depo kökünden şu komutlarla tekrarlanabilir.

```bash
(
  set -e
  ulimit -v 2097152
  timeout 10 build/kemgu --check build/mini163.kem
  timeout 10 build/kemgu --llvm build/mini163.kem >build/mini163.ll
  for kip in -O0 -O2; do
    timeout 10 clang "$kip" build/mini163.ll build/kdl_runtime.o -pthread -lm -o build/mini163
    timeout 10 build/mini163
  done
)
```

| Yer | İşlem | Beklenen çift | Gelen çift | Kipler |
|---|---|---|---|---|
| `&metin`, `&değişken metin`, `&&metin` açıldıktan sonra | `==` | 1 1 | 0 1 | -O0 ve -O2 |
| Aynı üç yer | `!=` | 0 0 | 1 0 | -O0 ve -O2 |

Üç yer ve iki işlem toplam altı birleşim, on iki kip kaydı. İlk sütun
sınanan yerin, ikinci sütun yerel ikizin sonucudur. İkizlerin tamamı
doğru. Ek ayırıcı deneyde `y == (*r)` ve `(*r) == (*s)` de yanlış
verdi (`s = &y`). Aynı metin nesnesiyle `(*r) == x` doğru verdi.
Bu gruplama gözlenen davranışa dayanıyor. Derleyici kaynağı incelenmedi.
