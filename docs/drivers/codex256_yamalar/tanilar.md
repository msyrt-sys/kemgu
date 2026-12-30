# Küçük tanıklar ve yama kararları

Her satırı ayrı olarak derleyicinin standart girdisine verin. Denetim için `--check -`, döküm için `--checkdump -`, üretim için `--llvm -` kullanın. [Kapı](../../../tests/kusur256/kapi.py) konumları belirteç önündeki UTF-8 baytlarından hesaplıyor.

| Bulgu | En küçük tanık | Yama |
|---|---|---|
| C256-001 | `işlev f() -> seçimlik<tam32> { ver tamam(2); }` | T020 oluştuğunda dönüş düğümünü ve çağrıyı eşleştir. Kurucu olarak değer öner. |
| C256-002 | `yapı K { a: tam32; } işlev f(k: K) { k.b; }` | T009 için bilinen yapı ve yazılmış üye adını birlikte taşı. Gizli alanları listeleme. |
| C256-003 | `işlev f(){ değişken n = tekkez_olustur(2); imha(n); imha(n); }` | İkinci imhayı kaldırmayı öner. İki kullan çağrısında ilk sonucu saklamayı öner. Önceki taşımanın türünü tahmin etme. |
| C256-004 | `işlev f(){ eğer doğru {} else { x = 3; } }` | P131 konumunu koru. Kurtarmayı açık ayracın derinliğinden başlat. Sonraki bağımsız ver için gerçek P001 kalsın. |
| C256-005 | `kullan bulunmayan;` | LLVM aynı T040 konumunu iki kez yazıyor. [220 koşulu](../../../tests/belge220/tani.py) iki satırı zorunlu tutuyor. İki yükleyici kaydını bire indirme, sözlük açıklaması ve iki ayrı konumu koruyan test aynı değişiklikte yapılmalı. Kapsam dışı testi bozmamak için açık. |
| C256-006 | [415 ve 415v](../../../tests/yama221/ornekler.py) | Önceki işlevdeki b yüzünden ilgisiz sabit kapanışı E003 alıyor. [G415](../codex221_yamalar/G415.patch) doğrusal kapsam başlangıcını değiştiriyor. [221 kapısı](../../../tests/yama221/kapi.py) önce E003 arıyor, sonra yamayı kendisi uyguluyor. Sahiplik incelemesi ve bu testin birlikte güncellenmesi gerekiyor. |
