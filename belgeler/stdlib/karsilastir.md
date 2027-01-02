# Stdlib — `karsilastir`

İmzalar modül kaynağından gelir. Kısa örnekleri modül içinde bir işlevin
gövdesine yazabilirsin. Her kod bloğunu ayrı dene.

[Karşılaştırma modülü](../../stdlib/temel/karsilastir.kem) eşitliği ve
sıralamayı ayrı işlemlerle sınar. `dizi_uzunluk` modülün iç yardımcısıdır.
Dışarıdan kullanacağın işlevleri [sözleşme tablosunda](README.md) bulabilirsin.
Sayısal karşılaştırmalarda NaN ile sıralama sonucu sıfır olabilir.
Eşitlik için `esit_mi` kullan.

---

## `esit_mi`

```imza
genel işlev esit_mi<T>(a: T, b: T) -> mantıksal
```

**Ne yapar:** İki değerin eşit olup olmadığını döndürür (`==` operatörünün generic sarmalayıcısı).

**Örnek:**

```kemgu-govde
esit_mi(3, 3);   // doğru
esit_mi(3, 4);   // yanlış
```

**Kenar durum:** Davranış tamamen `==` operatörüne bağlıdır. `metin` için `==` (metin_esit) desteklenir, dolayısıyla `esit_mi` metin ile kullanılabilir.

---

## `farkli_mi`

```imza
genel işlev farkli_mi<T>(a: T, b: T) -> mantıksal
```

**Ne yapar:** İki değerin farklı olup olmadığını döndürür (`!=` operatörünün generic sarmalayıcısı).

**Örnek:**

```kemgu-govde
farkli_mi(3, 4);   // doğru
farkli_mi(3, 3);   // yanlış
```

**Kenar durum:** Davranış `!=` operatörüne bağlıdır; `esit_mi`'nin tersidir.

---

## `karsilastir`

```imza
genel işlev karsilastir<T>(a: T, b: T) -> tam32
```

**Ne yapar:** Üç değerli karşılaştırma yapar — `a < b` ise `-1`, `a == b` ise `0`, `a > b` ise `+1` döndürür.

**Örnek:**

```kemgu-govde
karsilastir(2, 5);   // -1
karsilastir(5, 5);   //  0
karsilastir(7, 5);   // +1
```

**Kenar durum:** `<` / `>` gerektirir; yalnız sayısal `T` içindir (`metin` ile kullanılmamalı). Negatif sonuç `0 - 1` ile üretilir (codegen'de tam32 literal `-1` yerine).

---

## `en_kucuk_uc`

```imza
genel işlev en_kucuk_uc<T>(a: T, b: T, c: T) -> T
```

**Ne yapar:** Üç değerden en küçüğünü döndürür.

**Örnek:**

```kemgu-govde
en_kucuk_uc(8, 3, 5);   // 3
```

**Kenar durum:** `<` gerektirir; sayısal `T` içindir. Eşitlik durumunda ilk karşılaşılan (sırayla `a`, ardından `b`) değer korunur — `b < m` / `c < m` katı küçüktür kontrolü kullanır.

---

## `en_buyuk_uc`

```imza
genel işlev en_buyuk_uc<T>(a: T, b: T, c: T) -> T
```

**Ne yapar:** Üç değerden en büyüğünü döndürür.

**Örnek:**

```kemgu-govde
en_buyuk_uc(8, 3, 5);   // 8
```

**Kenar durum:** `>` gerektirir; sayısal `T` içindir. Eşitlik durumunda ilk karşılaşılan değer korunur (katı büyüktür kontrolü).

---

## `karsilastir_ters`

```imza
genel işlev karsilastir_ters<T>(a: T, b: T) -> tam32
```

**Ne yapar:** `karsilastir`'ın işaretini çevirir (azalan sıralama için ters karşılaştırıcı). `a < b` için `+1`, `a > b` için `-1` döndürür; `(b, a)` ile çağırmaya eşdeğerdir.

**Örnek:**

```kemgu-govde
karsilastir_ters(2, 5);   // +1
karsilastir_ters(7, 5);   // -1
karsilastir_ters(5, 5);   //  0
```

**Kenar durum:** `karsilastir`'a delege ettiği için aynı kısıtları taşır — sayısal `T` içindir (`metin` ile kullanılmamalı).

---

## `dizi_uzunluk` (yardımcı)

```imza
işlev dizi_uzunluk<T>(xs: Dizi<T>) -> tam32
```

Bu işlev modüle özeldir. Kendi programından çağırırsan T041 alırsın. Bunun yerine `dizi_boyut` kullan.

**Ne yapar:** Bir dizinin eleman sayısını `için` döngüsüyle sayarak döndürür. Modül import kullanmadığı için yerel bir helper olarak tanımlanmıştır.

**Örnek:**

```kemgu-govde
dizi_uzunluk([10, 20, 30]);   // 3
```

**Kenar durum:** Boş dizi için `0` döner. `T` üzerinde herhangi bir operatör gerektirmez (yalnız iterasyon yapar).

---

## `sirali_mi`

```imza
genel işlev sirali_mi<T>(xs: Dizi<T>) -> mantıksal
```

**Ne yapar:** Dizinin azalmayan (non-decreasing) sırada olup olmadığını döndürür.

**Örnek:**

```kemgu-govde
sirali_mi([1, 2, 2, 5]);   // doğru
sirali_mi([1, 3, 2]);      // yanlış
```

**Kenar durum:** Boş dizi veya tek elemanlı dizi (`n < 2`) için `doğru` döner. Eşit ardışık elemanlara izin verir (yalnız katı azalış `>` ile yanlış sayılır). `>` gerektirir; sayısal `T` içindir.

---

## `ters_sirali_mi`

```imza
genel işlev ters_sirali_mi<T>(xs: Dizi<T>) -> mantıksal
```

**Ne yapar:** Dizinin artmayan (non-increasing) sırada olup olmadığını döndürür.

**Örnek:**

```kemgu-govde
ters_sirali_mi([5, 2, 2, 1]);   // doğru
ters_sirali_mi([5, 1, 2]);      // yanlış
```

**Kenar durum:** Boş dizi veya tek elemanlı dizi (`n < 2`) için `doğru` döner. Eşit ardışık elemanlara izin verir (yalnız katı artış `<` ile yanlış sayılır). `<` gerektirir; sayısal `T` içindir.

---

## `dizi_karsilastir`

```imza
genel işlev dizi_karsilastir<T>(a: Dizi<T>, b: Dizi<T>) -> tam32
```

**Ne yapar:** İki diziyi sözlük (lexicographic) sırasına göre karşılaştırır — `a < b` ise `-1`, eşit ise `0`, `a > b` ise `+1` döndürür. Eleman eleman `karsilastir<T>` kullanır; ortak önek (prefix) eşitse daha kısa olan dizi küçük sayılır.

**Örnek:**

```kemgu-govde
dizi_karsilastir([1, 2], [1, 3]);      // -1 (2 < 3)
dizi_karsilastir([1, 2, 3], [1, 2]);   // +1 (a daha uzun, prefix eşit)
dizi_karsilastir([1, 2], [1, 2]);      //  0 (eşit)
```

**Kenar durum:**
- `a` tükenir ama `b` daha uzunsa (`nb > na`) `-1` döner (a küçük).
- `b` önce tükenirse (`i >= nb`) `+1` döner (a büyük).
- Her iki dizi boşsa döngü hiç çalışmaz ve `0` döner.
- `karsilastir`'a delege ettiği için `<` / `>` gerektirir; sayısal `T` içindir (`Dizi<metin>` ile çağrılmamalı).

---

## `dizi_esit_mi`

```imza
genel işlev dizi_esit_mi<T>(a: Dizi<T>, b: Dizi<T>) -> mantıksal
```

**Ne yapar:** Uzunluklar ve karşılıklı öğeler eşitse doğru döner.

**Örnek:**

```kemgu-govde
dizi_esit_mi([1, 2, 3], [1, 2, 3]);   // doğru
dizi_esit_mi([1, 2], [1, 2, 3]);      // yanlış
```

NaN kendi kendisine eşit olmadığı için bu testi geçmez.

---

## `en_kucuk_dizi`

```imza
genel işlev en_kucuk_dizi<T>(xs: Dizi<T>) -> seçimlik<T>
```

**Ne yapar:** Dizideki en küçük elemanı `seçimlik<T>` olarak döndürür. `sayisal` modülündeki `tam32` tabanlı `dizi_min`'in generic karşılığıdır.

**Örnek:**

```kemgu-govde
en_kucuk_dizi([8, 3, 5]);   // değer(3)
değişken bos: Dizi<tam32> = [];
en_kucuk_dizi(bos);          // hiç
```

**Kenar durum:** Boş dizi (`n == 0`) için `hiç` döner; aksi halde `değer(m)` döner. `<` gerektirir; sayısal `T` içindir.

---

## `en_buyuk_dizi`

```imza
genel işlev en_buyuk_dizi<T>(xs: Dizi<T>) -> seçimlik<T>
```

**Ne yapar:** Dizideki en büyük elemanı `seçimlik<T>` olarak döndürür.

**Örnek:**

```kemgu-govde
en_buyuk_dizi([8, 3, 5]);   // değer(8)
değişken bos: Dizi<tam32> = [];
en_buyuk_dizi(bos);          // hiç
```

**Kenar durum:** Boş dizi (`n == 0`) için `hiç` döner; aksi halde `değer(m)` döner. `>` gerektirir; sayısal `T` içindir.
