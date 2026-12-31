# Stdlib — `sayisal` (Sayısal Yardımcılar)

İmzalar modül kaynağından gelir. Kısa örnekleri modül içinde bir işlevin
gövdesine yazabilirsin. Her kod bloğunu ayrı dene.

[Sayısal yardımcıların](../../stdlib/temel/sayisal.kem) dört genel işlevi
aşağıda örneklenmiştir. Dizilerle çalışan istatistik işlevlerinin imzaları
[sözleşme tablosunda](README.md) yer alır.

- Dönüş tipine sığmayan sonuç sarmaz, program
  `PANIK: sonuc donus tipine sigmiyor (<işlev>)` ile durur (D-1115).
- `obe`/`ekok` Öklid algoritması `%` operatörü gerektirdiğinden pratikte
  tamsayı tipleriyle anlamlıdır.

---

## İşlevler

### ortalama

```imza
genel işlev ortalama<T>(a: T, b: T) -> T
```

**Ne yapar:** İki sayının ortalamasını hesaplar. Toplam taşarsa önce sayıları ikiye böler.

**Örnek:**
```kemgu-govde
ortalama(10, 20);   // -> 15
```

**Kenar durum:** Toplam tipin sınırını aşsa da sonuç doğrudur. Tamsayıda
bölme sıfıra doğru kırpar (`ortalama(10, 21)` -> `15`, `ortalama(3, -4)` -> `0`).

---

### us

```imza
genel işlev us<T>(x: T, n: tam32) -> T
```

**Ne yapar:** `x` değerinin `n`'inci kuvvetini (`x^n`) ardışık çarpma ile
hesaplar. `sonuc` başlangıçta `x`'tir ve döngü `i = 1`'den `n`'e kadar `x` ile
çarpar.

**Örnek:**
```kemgu-govde
us(2, 3);   // -> 8   (2 * 2 * 2)
us(5, 1);   // -> 5
```

**Kenar durum:**
- `n == 0` için `1` döner.
- Eksi üs `PANIK: eksi us (us)`, `T`'ye sığmayan sonuç panik verir.

---

### obe

```imza
genel işlev obe<T>(a: T, b: T) -> T
```

**Ne yapar:** İki tamsayının en büyük ortak bölenini (OBE / GCD) Öklid
algoritması ile hesaplar. `y != 0` olduğu sürece `x % y` ile kalan alınarak
ilerlenir; döngü bittiğinde `x` döner.

**Örnek:**
```kemgu-govde
obe(48, 36);   // -> 12
obe(17, 5);    // -> 1   (aralarında asal)
```

**Kenar durum:**
- `b == 0` ise döngü hiç çalışmaz ve `a` (yani `x`) döner — `obe(a, 0) == a`.
- `a == 0` ve `b != 0` ise ilk iterasyonda `x` ve `y` yer değiştirir, sonuçta
  `b` döner.
- `%` operatörü gerektirdiğinden tamsayı tipleriyle kullanılması beklenir.

---

### ekok

```imza
genel işlev ekok<T>(a: T, b: T) -> T
```

**Ne yapar:** İki tamsayının en küçük ortak katını (EKOK / LCM)
`(a / obe(a, b)) * b` formülüyle hesaplar. İçeride `obe` işlevini çağırır.

**Örnek:**
```kemgu-govde
ekok(4, 6);    // -> 12
ekok(21, 6);   // -> 42
```

**Kenar durum:**
- `a == 0` ve `b == 0` ise `obe(0, 0)` `0` döner ve `a / 0` **sıfıra
  bölme** üretir — bu girdiden kaçınılmalıdır.
- `T`'ye sığmayan sonuç panik verir.
