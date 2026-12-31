# C230-001 · ARM64 konuk derleyicisinin IR girdili ELF'i havuza taşıyor

`calistir_kem_os_arm_ag` içinde belirteç, masaüstü, kabuk ve ağ denemeleri
geçti. Dalga 53'ün dosya okuyan derleyicisi de geçti. Ardından Dalga 56 için
salt okunur kaynak bağlanınca [ELF denetimi](../../../tests/qemu/dalga53_arm_llvm.py)
`AssertionError: ('0x54121000', 96)` verdi. ARM64 Linux, clang ve lld 18.1.3.

## Tekrar

Depo kökünde `build/codegen` ile yalnız konuk aracını derlemek yeterli.
Ağ sürücüsü, QEMU ve disk imajı gerekmez.

```sh
PYTHONPATH=tests/qemu:tools /home/msyrt/sinirli.sh python3 -B - <<'PYTHON'
from pathlib import Path
from tempfile import TemporaryDirectory
from dalga53_arm_llvm import GIRIS, elf_derle
from dalga56_arm import girdi_nesnesi
with TemporaryDirectory(dir="build") as d:
    w = Path(d)
    girdi = girdi_nesnesi(w, "kaynak", 2599)
    elf_derle(w, "build/codegen", GIRIS, girdi=girdi)
PYTHON
```

İki birleştirilmiş KEMGU kaynağını `699d706f7` girdilerinden yeniden kurup
bayt bayt karşılaştırdım. İkisi de aynı. Önbelleksiz ayrı derlemenin ELF'i
kapıda kalan ELF ile birebir aynı. SHA-256 değeri
`9c3b12b3c4e069f22d3c4d4b084fa934a88bf0428f1051e04b11ceb5a4fc3d09`.

| Kaynak kapasitesi | Salt okunur bölüm sonu | .bss başlangıcı | .bss sonu |
|---:|---|---|---|
| 2599 | 0x54120a6e | 0x54121000 | 0x54121060 |
| 1 | 0x54120048 | 0x54121000 | 0x54121060 |

İkinci satırda aynı nesneleri yalnız girdi nesnesini küçülterek yeniden
bağladım. Her iki durumda da sayfa hizalı yazılabilir bölümün 96 baytı
havuz içinde. [C227-001](../codex227_yamalar/README.md) sonrasında
başlangıç bir sayfa ilerletilmişti. Bu tabanda dosyalı sürüm sığıyor,
IR girdili sürüm sığmıyor.

## Yama önerisi

`runtime/mimari/arm64/kullanici/kem_llvm.kem` içindeki `KAT_LLVM_HEAP`
değerini 0x54122000 yapıp `KAT_LLVM_SON` değerini koruyun. Havuz 4096 bayt
küçüleceğinden en büyük örneklerle kapasiteyi ve her iki ELF yerleşimini
yeniden denetleyin. Bölüm izinleri ve çakışma denetimi korunmalı.
Bu kaynak Dalga 230 kapsamı dışında. Yama uygulanmadı.
