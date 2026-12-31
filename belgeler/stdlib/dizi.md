# stdlib::dizi — `Dizi<T>` Yardımcıları

İmzalar modül kaynağından gelir. Kısa örnekleri modül içinde bir işlevin
gövdesine yazabilirsin. Her kod bloğunu ayrı dene.

[`stdlib/dizi.kem`](../../stdlib/dizi.kem) dizinin tamamını sorgulayan ve dönüştüren
işlevleri içerir. `harita_yerinde_tam` girdiyi değiştirir. Yeni bir dizi
istiyorsan `harita` kullan. Karşılaştırma gerektiren işlevlerde
[öğe tipinin desteklediği işleçlere](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-013) bak.

---

## Sorgular (tam generic)

### uzunluk

```imza
genel işlev uzunluk<T>(xs: Dizi<T>) -> tam32
```

Ne yapar: Dizideki eleman sayısını döner (`dizi_boyut` ile).

Örnek:
```kemgu-govde
değişken n: tam32 = uzunluk([10, 20, 30]);  // n = 3
```

Kenar durum: Boş dizi için `0` döner.

### bos_mu

```imza
genel işlev bos_mu<T>(xs: Dizi<T>) -> mantıksal
```

Ne yapar: Dizinin boş olup olmadığını (`uzunluk == 0`) döner.

Örnek:
```kemgu-govde
değişken bos: Dizi<tam32> = [];
bos_mu(bos);  // doğru
```

Kenar durum: Boş dizi için `doğru`, en az bir elemanlı dizi için `yanlış`.

### dolu_mu

```imza
genel işlev dolu_mu<T>(xs: Dizi<T>) -> mantıksal
```

Ne yapar: Dizide en az bir eleman bulunup bulunmadığını (`uzunluk > 0`) döner.

Örnek:
```kemgu-govde
dolu_mu([1]);  // doğru
```

Kenar durum: Boş dizi için `yanlış`.

---

## Erişim (tam generic)

### ilk

```imza
genel işlev ilk<T>(xs: Dizi<T>) -> seçimlik<T>
```

Ne yapar: İlk elemanı `değer(...)` olarak döner.

Örnek:
```kemgu-govde
ilk([5, 6, 7]);  // değer(5)
```

Kenar durum: Dizi boşsa `hiç` döner.

### son

```imza
genel işlev son<T>(xs: Dizi<T>) -> seçimlik<T>
```

Ne yapar: Son elemanı (`xs[n - 1]`) `değer(...)` olarak döner.

Örnek:
```kemgu-govde
son([5, 6, 7]);  // değer(7)
```

Kenar durum: Dizi boşsa (`n == 0`) `hiç` döner.

### al

```imza
genel işlev al<T>(xs: Dizi<T>, i: tam32) -> seçimlik<T>
```

Ne yapar: `i` indeksindeki elemanı güvenli biçimde `değer(...)` olarak döner.

Örnek:
```kemgu-govde
al([5, 6, 7], 1);  // değer(6)
```

Kenar durum: `i < 0` ise `hiç`; `i >= uzunluk` ise `hiç`. Sınır dışı erişimde panik/UB yerine güvenli `hiç` döner.

---

## Arama (T tipi `==` destekli olmalı)

### icerir

```imza
genel işlev icerir<T>(xs: Dizi<T>, hedef: T) -> mantıksal
```

Ne yapar: Diziye eşit (`==`) bir eleman olup olmadığını döner.

Örnek:
```kemgu-govde
icerir([1, 2, 3], 2);  // doğru
```

Kenar durum: Boş dizi veya eşleşme yoksa `yanlış`.

### bul

```imza
genel işlev bul<T>(xs: Dizi<T>, hedef: T) -> seçimlik<T>
```

Ne yapar: `hedef`'e eşit ilk elemanı `değer(...)` olarak döner.

Örnek:
```kemgu-govde
bul([4, 8, 8], 8);  // değer(8) (ilk eşleşme)
```

Kenar durum: Eşleşme yoksa `hiç`.

### indeks_bul

```imza
genel işlev indeks_bul<T>(xs: Dizi<T>, hedef: T) -> seçimlik<tam32>
```

Ne yapar: `hedef`'e eşit ilk elemanın indeksini `değer(...)` olarak döner.

Örnek:
```kemgu-govde
indeks_bul([4, 8, 8], 8);  // değer(1)
```

Kenar durum: Eşleşme yoksa `hiç`.

---

## Yerinde mutasyon (in-place, generic)

### ters_cevir

```imza
genel işlev ters_cevir<T>(xs: Dizi<T>) -> Dizi<T>
```

Ne yapar: Diziyi yerinde (in-place) ters çevirir ve aynı diziyi döner (zincirleme kullanım için). İki uçtan ortaya doğru takas yapar.

Örnek:
```kemgu-govde
ters_cevir([1, 2, 3]);  // [3, 2, 1]
```

Kenar durum: `uzunluk < 2` ise (boş veya tek elemanlı) dizi değiştirilmeden olduğu gibi döner.

### sirala

```imza
genel işlev sirala<T>(xs: Dizi<T>) -> Dizi<T>
```

Ne yapar: Diziyi yerinde artan sırada sıralar (`hizli_sirala` ile) ve aynı diziyi döner. T tipi `<`/`>` destekli olmalıdır.

Örnek:
```kemgu-govde
sirala([3, 1, 2]);  // [1, 2, 3]
```

Kenar durum: `uzunluk < 2` ise dizi olduğu gibi döner. [Kararlı sıralamanın kaynağı](../../stdlib/sirali.kem) süre ve bellek kullanımını açıklar.

---

## Fold / Reduce (concrete tam32)

### indirgeme_tam

```imza
genel işlev indirgeme_tam(xs: Dizi<tam32>, baslangic: tam32, op: işlev(tam32, tam32) -> tam32) -> tam32
```

Ne yapar: Sol-fold uygular. `baslangic` değerinden başlayıp her elemana `op(birikim, eleman)` uygular.

Örnek:
```kemgu-govde
indirgeme_tam([1, 2, 3], 0, |a: tam32, b: tam32| a + b);  // ((0+1)+2)+3 = 6
```

Kenar durum: Boş dizide `baslangic` doğrudan döner.

### toplam_tam

```imza
genel işlev toplam_tam(xs: Dizi<tam32>) -> tam32
```

Ne yapar: `Dizi<tam32>` elemanlarının toplamını döner.

Örnek:
```kemgu-govde
toplam_tam([10, 20, 12]);  // 42
```

Kenar durum: Boş dizide `0` döner. `tam32`'ye sığmayan toplam panik verir.

### carpim_tam

```imza
genel işlev carpim_tam(xs: Dizi<tam32>) -> tam32
```

Ne yapar: `Dizi<tam32>` elemanlarının çarpımını döner.

Örnek:
```kemgu-govde
carpim_tam([2, 3, 7]);  // 42
```

Kenar durum: Boş dizide `1` döner (çarpımın birim elemanı). `tam32`'ye sığmayan
çarpım panik verir.

### min_tam

```imza
genel işlev min_tam(xs: Dizi<tam32>) -> seçimlik<tam32>
```

Ne yapar: En küçük elemanı `değer(...)` olarak döner.

Örnek:
```kemgu-govde
min_tam([3, 1, 2]);  // değer(1)
```

Kenar durum: Dizi boşsa `hiç` döner.

### maks_tam

```imza
genel işlev maks_tam(xs: Dizi<tam32>) -> seçimlik<tam32>
```

Ne yapar: En büyük elemanı `değer(...)` olarak döner.

Örnek:
```kemgu-govde
maks_tam([3, 1, 2]);  // değer(3)
```

Kenar durum: Dizi boşsa `hiç` döner.

---

## Predicate tabanlı (concrete tam32)

### say_tam

```imza
genel işlev say_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> tam32
```

Ne yapar: Predicate'i (`pred`) karşılayan eleman sayısını döner.

Örnek:
```kemgu-govde
say_tam([1, 2, 3, 4], |x: tam32| x > 2);  // 2
```

Kenar durum: Boş dizide `0` döner.

### tum_mu_tam

```imza
genel işlev tum_mu_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> mantıksal
```

Ne yapar: Bütün elemanların predicate'i karşılayıp karşılamadığını döner.

Örnek:
```kemgu-govde
tum_mu_tam([2, 4, 6], |x: tam32| x > 0);  // doğru
```

Kenar durum: Boş dizide `doğru` döner (vacuous truth). Predicate'i karşılamayan ilk elemanda kısa devre yaparak `yanlış` döner.

### bir_mu_tam

```imza
genel işlev bir_mu_tam(xs: Dizi<tam32>, pred: işlev(tam32) -> mantıksal) -> mantıksal
```

Ne yapar: En az bir elemanın predicate'i karşılayıp karşılamadığını döner.

Örnek:
```kemgu-govde
bir_mu_tam([1, 2, 3], |x: tam32| x == 2);  // doğru
```

Kenar durum: Boş dizide `yanlış` döner. İlk eşleşmede kısa devre yaparak `doğru` döner.

---

## Yerinde harita (concrete tam32)

### harita_yerinde_tam

```imza
genel işlev harita_yerinde_tam(xs: Dizi<tam32>, f: işlev(tam32) -> tam32) -> Dizi<tam32>
```

Ne yapar: Her elemanı `f(eleman)` ile yerinde değiştirir ve aynı diziyi döner.

Örnek:
```kemgu-govde
harita_yerinde_tam([1, 2, 3], |x: tam32| x * 2);  // [2, 4, 6]
```

Kenar durum: Boş dizide hiçbir değişiklik olmadan dizi döner. Yeni dizi için `harita` kullanın.

---

## Eşitlik

### esit_mi

```imza
genel işlev esit_mi<T>(a: Dizi<T>, b: Dizi<T>) -> mantıksal
```

Ne yapar: İki diziyi eleman-eleman karşılaştırır; tüm konumlar eşitse `doğru` döner. T tipi `==`/`!=` destekli olmalıdır.

Örnek:
```kemgu-govde
esit_mi([1, 2, 3], [1, 2, 3]);  // doğru
```

Kenar durum: Uzunluklar farklıysa (`na != nb`) erken `yanlış` döner. İki boş dizi `doğru`. İlk eşitsiz konumda kısa devre yaparak `yanlış` döner.

---

## Generic functional API (Adım 7: heap dizi literal + generic callback)

> Bu katman, heap dizi literali (Madde B v2) ve generic callback tip çıkarsama (Madde D v2) ile birleştirilerek gerçekten generic hale getirildi. `dizi_olustur`/`dizi_ekle` primitifleri üzerine kuruludur.

### harita

```imza
genel işlev harita<T, U>(xs: Dizi<T>, f: işlev(T) -> U) -> Dizi<U>
```

Ne yapar: Her elemana `f` uygular ve yeni bir `Dizi<U>` döner. `T` ve `U`, `f`'in imzasından çıkarsanır. Sonuç dizisi `uzunluk(xs)` kapasiteyle oluşturulur.

Örnek:
```kemgu-govde
harita([1, 2, 3], |x: tam32| x * 10);  // yeni Dizi<tam32>: [10, 20, 30]
```

Kenar durum: Boş dizide boş `Dizi<U>` döner.

### filtre

```imza
genel işlev filtre<T>(xs: Dizi<T>, pred: işlev(T) -> mantıksal) -> Dizi<T>
```

Ne yapar: Predicate'i karşılayan elemanları yeni bir `Dizi<T>`'de toplar.

Örnek:
```kemgu-govde
filtre([1, 2, 3, 4], |x: tam32| x > 2);  // yeni Dizi<tam32>: [3, 4]
```

Kenar durum: Hiçbir eleman karşılamazsa veya girdi boşsa boş `Dizi<T>` döner.

### indirgeme

```imza
genel işlev indirgeme<T, U>(xs: Dizi<T>, baslangic: U, op: işlev(U, T) -> U) -> U
```

Ne yapar: Sol-fold (birikim). `baslangic`'tan başlayıp her elemana `op(birikim, eleman)` uygular. `T` ve `U` çıkarsanır.

Örnek:
```kemgu-govde
indirgeme([1, 2, 3], 0, |a: tam32, b: tam32| a + b);  // toplam
```

Kenar durum: Boş dizide `baslangic` doğrudan döner.

---

## Skaler küme işlemleri + konum/sayım sorguları

> Tümü `==` destekli T tipler için generic. Küme işlemleri sonuç dizisini **tekrarsız** (set semantiği) üretir: aynı değer en fazla bir kez. Yeni `Dizi` döndürenler mevcut allocator (`dizi_olustur`/`dizi_ekle`) üzerine kuruludur.

### kesisim

```imza
genel işlev kesisim<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>
```

Ne yapar: Hem `a`'da hem `b`'de bulunan elemanları tekrarsız olarak yeni bir `Dizi<T>`'de döner (`a`'nın sırasıyla).

Örnek:
```kemgu-govde
kesisim([1, 2, 2, 3], [2, 3, 4]);  // [2, 3] (tekrarsız)
```

Kenar durum: Ortak eleman yoksa veya bir girdi boşsa boş dizi. `a`'daki tekrarlar sonuçta yalnızca bir kez yer alır (set semantiği).

### birlesim

```imza
genel işlev birlesim<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>
```

Ne yapar: `a` veya `b`'de bulunan tüm elemanları tekrarsız olarak döner (`a` önce, ardından `b`'nin yeni elemanları).

Örnek:
```kemgu-govde
birlesim([1, 2], [2, 3]);  // [1, 2, 3]
```

Kenar durum: Her iki girdi boşsa boş dizi. Tekrar eden değerler (girdi içi veya girdiler arası) sonuçta tek kez yer alır.

### fark

```imza
genel işlev fark<T>(a: Dizi<T>, b: Dizi<T>) -> Dizi<T>
```

Ne yapar: `a`'da olup `b`'de olmayan elemanları tekrarsız olarak döner.

Örnek:
```kemgu-govde
fark([1, 2, 3], [2]);  // [1, 3]
```

Kenar durum: `a`'nın tüm elemanları `b`'de varsa veya `a` boşsa boş dizi. `a`'daki tekrarlar sonuçta tek kez yer alır.

### pozisyonlar

```imza
genel işlev pozisyonlar<T>(xs: Dizi<T>, hedef: T) -> Dizi<tam32>
```

Ne yapar: `hedef`'e eşit elemanların TÜM indekslerini yeni bir `Dizi<tam32>`'de döner.

Örnek:
```kemgu-govde
pozisyonlar([5, 8, 5, 8], 8);  // [1, 3]
```

Kenar durum: Eşleşme yoksa boş dizi döner (`indeks_bul`'un aksine yalnız ilkini değil tümünü döner).

### son_n

```imza
genel işlev son_n<T>(xs: Dizi<T>, n: tam32) -> Dizi<T>
```

Ne yapar: Son `n` elemanı yeni bir `Dizi<T>`'de döner.

Örnek:
```kemgu-govde
son_n([1, 2, 3, 4], 2);  // [3, 4]
```

Kenar durum: `n <= 0` ise boş dizi. `n >= uzunluk` ise tüm elemanların kopyası (başlangıç indeksi 0'a sınırlanır).

### say_esit

```imza
genel işlev say_esit<T>(xs: Dizi<T>, hedef: T) -> tam32
```

Ne yapar: `hedef` değere eşit eleman sayısını döner.

Örnek:
```kemgu-govde
say_esit([5, 8, 5, 8], 8);  // 2
```

Kenar durum: Eşleşme yoksa veya dizi boşsa `0`.

### tekrar_eden_mi

```imza
genel işlev tekrar_eden_mi<T>(xs: Dizi<T>) -> mantıksal
```

Ne yapar: Herhangi bir elemanın birden fazla kez geçip geçmediğini döner (O(n²) çift karşılaştırma).

Örnek:
```kemgu-govde
tekrar_eden_mi([1, 2, 2]);  // doğru
 tekrar_eden_mi([1, 2, 3]); // yanlış
```

Kenar durum: Boş veya tek elemanlı dizide `yanlış`. İlk tekrar bulunduğunda kısa devre yaparak `doğru` döner.

## Tam sayı dizileri için isteğe bağlı deneyler

[Kitaplık dizininde](../../stdlib/) `paralel.kem.in` ve `gruplu.kem.in`
adlarıyla iki ayrı KEMGU kaynağı bulunur.
Deney programının yanına bu iki dosyayı kopyala. Dosya adlarının sonundaki
`.in` uzantısını kaldır ve depo kökünden derle.
[Deney dizinindeki](../../tests/hiz185/) `ithal.kem.in` örneği bu yöntemle sınanır.

- `sirala_tam` tam32 dizisini yerinde sıralar. `suz_buyuk` verilen eşiğin
  üzerindeki öğeleri ilk sıralarıyla yeni bir diziye alır.
- `grup_benzersiz` her tam32 değerin ilk geçtiği konumu esas alır.
  `grup_olustur` ile kurulan eşlemin sığası sabittir.
- `paralel_bol` belirtilen aralığın bağımsız kopyasını verir.
  `paralel_esle(a, c, tur)` her x değerine tur kez x²+c uygular.
  `paralel_indirge(a, c, tur)` bu sonuçları tam64 içinde toplar.
  Sıfır turda öğeler değişmez. İşçiler yalnızca yeterince büyük işlerde açılır.

Dizi döndüren bir görevin bellek bölgesi birleşmeden sonra korunur.
Uzun ömürlü süreçlerde tek çekirdekli yolları tercih et.
[Ölçümler ve sınırlamalar](../../docs/drivers/codex185_bulgular.md)
hangi boylarda görev başlatıldığını ve örnek süreleri gösterir.
