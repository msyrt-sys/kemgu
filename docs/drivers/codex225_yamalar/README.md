# Dalga 225 · Yeniden üretim ve öneriler

## C225-001 · Aynı modül ve şablonu lig198 envanterinde çakışıyor

Tabanda ve bu dalda [envanter](../../../tests/lig198/tablo.py) her iki
uzantıyı da tarıyor. İki dosya bayt bayt aynı. İlk ortak genel işlev
13. satırda. En küçük yeniden üretim depo kökünde çalışır.

```sh
cmp stdlib/gruplu.kem stdlib/gruplu.kem.in
PYTHONPATH=tests/lig198 python3 -B -c 'import tablo; tablo.envanter()'
```

Beklenen tek kurulu kayıt. Gözlenen hata `ValueError: gruplu.grup_olustur`.
4096 öğelik canlı eşlik ve 20 bozma bu hatadan önce geçiyor.
Öneri aynı modülün aynı içerikli şablonunu kurulu dosyaya bağlamak,
içerik farkında iki yolu da göstererek durmak. Yalnız şablonu bulunan
modüller ayrı kalmalı. Bu dalda kitaplık ve lig198 değişmedi.

## C225-002 · Dört kat serpme ve küçük satırlar

Taban derleyicisinin en iç döngüye bıraktığı dört kat serpme ipucu,
LLVM'nin kısa satırdaki seçimini etkiliyor. Dalga 217 ile aynı küçük
girdide bulanıklaştırma 9580 → 16898 ve Sobel 9271 → 16058 ARM64
komutuna çıktı. İpucunun tek başına etkisini görmek için, yeni kural
içermeyen taban IR'ında aşağıdaki deney yeterli.

```python
import re
from lig import hazirla, kem, oku, yaz
from olc import tablo
from pathlib import Path
import tempfile

with tempfile.TemporaryDirectory(dir='build') as td:
    d = Path(td)
    adlar = ['lz4', 'bulanik', 'sobel']
    hazirla(d, isler=adlar)
    ll = kem(d)
    ir = oku(ll)
    yaz(d/'E.ll', re.sub(r', !llvm.loop ![0-9]+', '', ir))
    yaz(d/'I.ll', ir.replace('interleave.count", i32 4', 'interleave.count", i32 2'))
    tablo(d, {'K': ll, 'E': d/'E.ll', 'I': d/'I.ll'}, adlar, tur=61)
```

Kökten `PYTHONPATH=tests/lig217 /home/msyrt/sinirli.sh python3 -B`
ile çalışır. [Ölçümde](../codex225_serpme.tsv) ipucu kalkınca küçük
bulanıklaştırma 640 → 272 ns, Sobel 608 → 320 ns oldu. Büyükte fark
%3'ten az. LZ4'te 11689 → 6273 komuta rağmen küçükte süre 640 → 800 ns,
büyükte 39552 → 46657 ns oldu. Öneri kısa, çok komşulu satırları
ayrı sınayıp serpme kararını satır uzunluğu ve yük sayısıyla vermek.
Üreticideki serpme kararı değiştirilmedi. Tavan tablosunda dalganın
başlangıç sayıları kullanıldı.
