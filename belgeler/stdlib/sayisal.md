# Stdlib — `sayisal` (Sayısal Yardımcılar)

`stdlib/temel/sayisal.kem` modülü, tamsayı ve kesirli tipler için "hesap
makinesi seviyesinde" temel sayısal algoritmalar sağlar. Tüm işlevler
**generic** (`<T>`) tanımlıdır ve derleme zamanında her somut tip için ayrı
özelleşmiş kod üretilir (monomorphization). Modül saf KEMGU'dur; runtime veya
FFI bağımlılığı yoktur ve aritmetik operatörler (`+`, `-`, `*`, `/`, `%`),
karşılaştırma ile `iken` döngüsü gibi dil primitifleri üzerine kuruludur.

**Genel v1 sınırlamaları:**
- Dönüş tipine sığmayan sonuç sarmaz, program
  `PANIK: sonuc donus tipine sigmiyor (<işlev>)` ile durur (D-1115).
- `obe`/`ekok` Öklid algoritması `%` operatörü gerektirdiğinden pratikte
  tamsayı tipleriyle anlamlıdır.

---

## İşlevler

### ortalama

```kem
işlev ortalama<T>(a: T, b: T) -> T {
    ...
}
```

**Ne yapar:** İki sayının aritmetik ortalamasını `(a + b) / 2` ile hesaplar.

**Örnek:**
```kem
ortalama(10, 20)   // -> 15
```

**Kenar durum:** Toplam tipin sınırını aşsa da sonuç doğrudur. Tamsayıda
bölme sıfıra doğru kırpar (`ortalama(10, 21)` -> `15`, `ortalama(3, -4)` -> `0`).

---

### us

```kem
işlev us<T>(x: T, n: tam32) -> T {
    ...
}
```

**Ne yapar:** `x` değerinin `n`'inci kuvvetini (`x^n`) ardışık çarpma ile
hesaplar. `sonuc` başlangıçta `x`'tir ve döngü `i = 1`'den `n`'e kadar `x` ile
çarpar.

**Örnek:**
```kem
us(2, 3)   // -> 8   (2 * 2 * 2)
us(5, 1)   // -> 5
```

**Kenar durum:**
- `n == 0` için `1` döner.
- Eksi üs `PANIK: eksi us (us)`, `T`'ye sığmayan sonuç panik verir.

---

### obe

```kem
işlev obe<T>(a: T, b: T) -> T {
    ...
}
```

**Ne yapar:** İki tamsayının en büyük ortak bölenini (OBE / GCD) Öklid
algoritması ile hesaplar. `y != 0` olduğu sürece `x % y` ile kalan alınarak
ilerlenir; döngü bittiğinde `x` döner.

**Örnek:**
```kem
obe(48, 36)   // -> 12
obe(17, 5)    // -> 1   (aralarında asal)
```

**Kenar durum:**
- `b == 0` ise döngü hiç çalışmaz ve `a` (yani `x`) döner — `obe(a, 0) == a`.
- `a == 0` ve `b != 0` ise ilk iterasyonda `x` ve `y` yer değiştirir, sonuçta
  `b` döner.
- `%` operatörü gerektirdiğinden tamsayı tipleriyle kullanılması beklenir.

---

### ekok

```kem
işlev ekok<T>(a: T, b: T) -> T {
    ...
}
```

**Ne yapar:** İki tamsayının en küçük ortak katını (EKOK / LCM)
`(a / obe(a, b)) * b` formülüyle hesaplar. İçeride `obe` işlevini çağırır.

**Örnek:**
```kem
ekok(4, 6)    // -> 12
ekok(21, 6)   // -> 42
```

**Kenar durum:**
- `a == 0` ve `b == 0` ise `obe(0, 0)` `0` döner ve `a / 0` **sıfıra
  bölme** üretir — bu girdiden kaçınılmalıdır.
- `T`'ye sığmayan sonuç panik verir.

---

## Notlar

Modüldeki dört işlevin tamamı üst düzey public'tir. `obe`, `ekok` tarafından
dahili olarak da kullanılır; ayrı bir gizli (private) yardımcı işlev
bulunmamaktadır.
