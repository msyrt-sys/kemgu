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
4096 öğelik canlı eşlik ve 19 bozma bu hatadan önce geçiyor.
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

## C225-003 · Altın metin tablosu tabanın gerisinde

Dalga başındaki ikiliyle aşağıdaki denetim, bu dalganın örneği
eklendikten sonra 42 fark gösterdi. Yeni örneğin token ve AST satırları
çıkarılınca 40 fark kalıyor. Dokuz kitaplık dosyasında dörder kaynak
değişikliği ve Dalga 214'ün iki programında ikişer yeni kayıt var.
En küçük örnek `stdlib/dizi.kem` kaynağının eski özetidir.

```sh
/home/msyrt/sinirli.sh python3 -B tools/altin/cikti.py --derleyici build/d225/taban --isci 2
```

Yenilemeden önceki tabloyla tekrarlanır. İki ikiliyle aracın ayrı
geçici tablolara ürettiği 4601 satır birebir eşleşti. Öneri kaynak
değiştiren dalgaların altın tablo farkını bütünleştirme öncesinde
incelemek. Bu dalganın kapanış yenilemesi yalnız aracın ürettiği
tabloyu kapsıyor. Kitaplık ve önceki dalgaların kaynakları değişmedi.

## C225-004 · Sol ve sağ tuşları için eski kaynak kalıbı

```sh
python3 -B -X utf8 tests/drivers/kilavuz137/belge.py
```

Hata `ValueError: İşleyici eksik Sol/Sağ`. Denetleyici 76. satırda
`kod!=331 ve kod!=333 { ver; }` ifadesini arıyor. Tabandaki
[resim_tus](../../../test/kullanici/masaustu.kem#L6294) içinde koşul
327, 335, 329 ve 337 ile devam ediyor. Bu nedenle tam metin eşleşmiyor.
İki kaynak da tabanla aynı. Bu bulgu tuşların çalışmadığını göstermez.

En küçük örnekte `kod!=331 ve kod!=333 ve kod!=327 { ver; }`
ek bir tuşu kabul eder ve aynı denetimi düşürür. Öneri, resim_tus
gövdesinde kabul edilen kodları ayrıştırıp 331 ve 333'ü ayrı ayrı
sınamak. Her birinin kaldırıldığı birer olumsuz örnek eklenebilir.
Denetleyici ve masaüstü kodu bu dalgada değişmedi.
