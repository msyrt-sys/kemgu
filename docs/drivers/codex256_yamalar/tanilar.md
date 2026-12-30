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

## Ek turlarda sınanan biçimler

- C256-001 için `işlev f() -> sonuç<tam32,metin> { ver değer(1); }` başarı kurucusunu gerektiriyor. `işlev f() -> seçimlik<tam32> { ver hata(1); }` için yokluk anlatılacaksa hiç öneriliyor. Yükü hatalı doğru kurucuya bu öneri çıkmıyor.
- C256-002 için aynı K üzerinde `k.b();` ve `eşleş k { K { b } => {} }` de K.b adını veriyor. Yöntem ve desenin ayrı bildirim yerlerine aynı alan yardımcısı eklendi.
- C256-004 için `else { değişken x = 1; }` ve `else { iken yanlış {} }` ilk konumda P130 veriyor. Her ikisinde de yalnız hatalı dal geçiliyor. Gerçek bir yapı değeri olan `else { x: 1 };` kabul ediliyor.

## Açık önerilerin ayrı kopyadaki sonucu

C256-005 için yükleyicide art arda duran iki T040 kaydından yalnız ikincisini kaldırdım. Farklı modüller için `kullan bulunmayan;` ve sonraki satırda `kullan ikinci_yok;` iki ayrı konumda toplam dört satırdan ikiye indi. Aynı adı iki kez yazınca yükleyici yalnız ilk konuma ulaşıyor. Bu ayrı durum için yükleme önbelleğini de incelemek gerekiyor.

C256-006 için G415 yamasını aynı geçici kopyada sınadım. Küçük tanık, 415 anahtarındaki şu üç bildirimi içeriyor.

```text
yapı Y { b: tam32; }
// Önceki işleve ait doğrusal parametre yalnız o işlevde tüketilir.
işlev ye<T>(b: tekkez<T>) -> T { ver kullan(b); }
genel sabit F: işlev() -> tam64 = || {
    eşleş (Y { b: 42 }) { Y { b } => { ver b olarak tam64; } }
};
```

Taban E003 verdi. Yamalı kopyada 415'in ana işlevi 42 döndürdü, gerçek doğrusal değer dönüşümü içeren RED 415 yine E003 aldı. Bu deney iki kapının beklentisini ve doğrusal kapsam kuralını değiştirme izni sağlamıyor. İki öneri de teslim edilen derleyicinin dışında kaldı.

## C256-007 · İlk gün ve deyim önerilerinin kapsamı

Görev commit'indeki derleyici, İlkGün159 betiği, kaynak tablosu ve Python bağımlılıklarını geçici dizinde sınadım. `python3 -B tests/ilkgun159/dene.py` komutuna taban ikilisinin yolunu verince üç sınanmayan öneri bildirildi. İlk gün örneklerinin 53 önerisi 52 ayrı metne karşılık geliyor. Dalga 235'in eklediği üç metnin tanığı başka bir kapıda bulunuyor.

- `işlev f(){ değişken x = ; }` için eksik değer.
- `işlev f(){ eğer doğru {}; }` için fazla noktalı virgül.
- `işlev f(){ eğer doğru {} else if yanlış {} }` için iki sözcüklü koşul.

Yamada üç belirtim doğrudan deyim bağlamından üretiliyor. [İlk gün](../../../tests/ilkgun159/dene.py) sözlüğündeki tüm iletiler eski koşulla, [deyim iletileri](../../../tests/kusur235/kapi.py) üç gerçek tanığın tam metniyle denetleniyor. Eksik ve fazladan metin ikisi de hata. Geçici derleyicide üç ileti bozulunca yeni kapsam karşılaştırması da reddetti. İleti metinleri ve kodları değişmedi.

## C256-008 · Bağımlılık listesinin eski özeti

En küçük yeniden üretim komutu `build/codegen --bagimliliklar test/moduller/d3_asli_surucu_api.kem`. Eski ve yeni derleyici aynı 16 modülü veriyor. Önceki altın tablo 15 modülün özetini içeriyor. f9872d63d ile fat32_yaz, fat_grup_bos için fat32_ara modülünü de alıyor.

Geçici dizinde 7e1557527 sürümünden giriş ve modülleri alıp eski özetin doğruluğunu sınadım. Yalnız fat32_yaz kaynağını görev tabanından aldığımda yeni çıktı birebir oluştu. Dolayısıyla öneri, altın tabloyu aracıyla yenilemek. Sürücüde veya bağımlılık çözümünde değişiklik gerekmiyor.

## C256-009 · Yardım satırının yeri

İlk adayda `yapı K { a: tam32; } işlev f(k: K) { k.b; }` örneğinde yardım satırı hata ile konum arasına giriyordu. Köprüdeki [Tanı123](../../../tools/derleme/tani123.py) bu yüzden t4_d1258_ref_bad örneğinde ilk konumu okuyamadı. Düzeltmede başlık ve yardım ayrı taşınıyor. Terminalde konum başlığın hemen altında, yardım işaretçiden sonra. Dil sunucusunda ikisi tek ileti alanında birleşiyor.

Köprünün 591 dosyalık incelemesinde ilk tanı eşleşti. Geçici ikilide yardım satırını tekrar konumun üstüne alınca T009, T020 ve L002 açma tanıkları kırmızı, yardımsız imha tanığı yeşil. Gerçek dil sunucusuna gönderilen 11 ret ve onarım çiftinde değişiklik öncesi ve sonrası yayınlar aynı.
