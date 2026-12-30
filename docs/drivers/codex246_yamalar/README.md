# C246-001 · Sözlük karşılaştırmasında saat çözünürlüğü

[Son ölçümde](../codex246_lig.tsv) 32 KiB girdide C, taban ve yeni için 88, 80, 88 ns çıktı. Sözlük işlevi iki sürümde bire bir aynı. Lig215 girdisinde ilk bayt farklı olduğundan karşılaştırma hemen bitiyor. Saatin çevrelediği çağrı sayısı 65536 / 32768 = 2. Gözlenen 16 ns’lik saat adımı çağrı başına 8 ns fark üretebiliyor.

## En küçük kontrol

Depo kökünde aşağıdaki deneyi çalıştırın. Zamanlanan karşılaştırma, girdi, C karşılığı ve sonuç denetimi değişmiyor.

```sh
/home/msyrt/sinirli.sh taskset -c 18 python3 -B - <<'PY'
import sys, tempfile
from pathlib import Path
sys.path.insert(0, "tests/kit237")
import kiyas237 as k
k.lig.sinirla()
k.lig.TABAN = "4c318fac4"
k.TOPLU += "\n    tur=8192;\n"
with tempfile.TemporaryDirectory(dir="build") as d:
    k.iki_sira(Path(d), "^metin[.]sozluk$", 25)
PY
```

32 KiB için çağrı başına 1,62 / 2,41 / 2,46 ns ölçtüm. Tabanla son arasındaki yaklaşık %2 fark kazanç eşiğinin altında. Bu ayrı kontrol ana tablonun sayımına girmedi.

## Yama önerisi

Ölçüm sürücüsünde durumu değiştirmeyen, çıktı ayırmayan, erken dönebilen karşılaştırmalarda zaman aralığını önce boş saat ölçümünün adımıyla karşılaştır. Çok kısa aralıkta üç kolun da çağrı sayısını birlikte ikiye katla. Sayıyı sonuçla kaydet. Yerinde değişiklik yapan veya çıktı ayıran işlerde bu yöntemi doğrudan kullanma. Farklı uzunluklarda ortak önek ve ilk bayt ayrılığı ayrı ölçülsün. Bu bulgu ölçüm aracına ait. Derleyici ve Lig215 kaynağı değişmedi.
