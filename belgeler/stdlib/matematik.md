# Stdlib — Temel Matematik (`matematik.kem`)

İmzalar modül kaynağından gelir. Kısa örnekleri modül içinde bir işlevin
gövdesine yazabilirsin. Her kod bloğunu ayrı dene.

Bu modül, KEMGU standart kütüphanesinin temel matematik işlevlerini sağlar:
mutlak değer, en küçük/en büyük, kare/küp, sınırlama, işaret, kuvvet, kök,
modulo, asallık, fibonacci, faktöriyel, parite testleri, OBEB/EKOK (tekil ve
dizi), modüler üs, kombinatorik (kombinasyon/permütasyon) ve sayı palindromu.

Modül saf KEMGU'dur. Yalnız denetli aritmetik için `stdlib::temel::denetli`yi
içe alır. İşlevlerin çoğu generic'tir (`<T>`) ve
derleme sırasında her sayısal tip için ayrı instantiation üretilir. Tasarım
kuralı: her işlev tek sorumluluk, açık adlandırma, yan-etki yok.

## Taşma davranışı

- **Taşma:** Dönüş tipine sığmayan sonuç sarmaz, program
  `PANIK: sonuc donus tipine sigmiyor (<işlev>)` ile durur (D-1115). `kare`,
  `kup` ve `iki_kat` ayrıktır: `*` işlecinin kısa adıdırlar, vektörde ve
  `sabitsüre`de de çalışırlar ve işleç gibi sararlar. Taşma denetimi değere
  göre dallandığı için `kuvvet` ve `mutlak` `sabitsüre` değer kabul etmez (CT003).

---

## mutlak

```imza
genel işlev mutlak<T>(x: T) -> T
```

Ne yapar: `x`'in mutlak değerini döndürür. Negatifse `0 - x`, değilse `x`.

Örnek:

```kemgu-govde
değişken d: tam32 = mutlak(-7);   // d = 7
```

Kenar durum: `x == 0` için `0` döner. `0` ve pozitif değerler olduğu gibi
döndürülür.

---

## en_kucuk

```imza
genel işlev en_kucuk<T>(a: T, b: T) -> T
```

Ne yapar: `a` ve `b`'den küçük olanı döndürür.

Örnek:

```kemgu-govde
değişken m: tam32 = en_kucuk(3, 8);   // m = 3
```

Kenar durum: `a == b` olduğunda `b` döner (eşitlikte ikinci argüman).

---

## en_buyuk

```imza
genel işlev en_buyuk<T>(a: T, b: T) -> T
```

Ne yapar: `a` ve `b`'den büyük olanı döndürür.

Örnek:

```kemgu-govde
değişken m: tam32 = en_buyuk(3, 8);   // m = 8
```

Kenar durum: `a == b` olduğunda `b` döner (eşitlikte ikinci argüman).

---

## kare

```imza
genel işlev kare<T>(x: T) -> T
```

Ne yapar: `x * x` değerini döndürür. Generic; her sayısal tip için çalışır.

Örnek:

```kemgu-govde
değişken k: tam32 = kare(5);   // k = 25
```

Kenar durum: Sığmayan sonuç `*` işlecindeki gibi sarar.

---

## kup

```imza
genel işlev kup<T>(x: T) -> T
```

Ne yapar: `x * x * x` değerini döndürür.

Örnek:

```kemgu-govde
değişken k: tam32 = kup(3);   // k = 27
```

Kenar durum: Sığmayan sonuç `*` işlecindeki gibi sarar.

---

## sinirla

```imza
genel işlev sinirla<T>(x: T, alt: T, ust: T) -> T
```

Ne yapar: `x`'i `[alt, ust]` aralığına çeker (clamp). `x < alt` ise `alt`,
`x > ust` ise `ust`, aksi halde `x`.

Örnek:

```kemgu-govde
değişken s: tam32 = sinirla(12, 0, 10);   // s = 10
değişken t: tam32 = sinirla(-3, 0, 10);   // t = 0
```

Kenar durum: Aralık içindeki değerler (sınırlar dahil) olduğu gibi döner.
`alt > ust` gibi geçersiz aralıklar kontrol edilmez — bu durumda `x < alt`
kontrolü önce çalışır.

---

## isaret

```imza
genel işlev isaret<T>(x: T) -> tam32
```

Ne yapar: `x`'in işaretini döndürür: negatif için `-1`, sıfır için `0`,
pozitif için `+1`. Daima `tam32` döndürür.

Örnek:

```kemgu-govde
değişken i: tam32 = isaret(-42);   // i = -1
değişken j: tam32 = isaret(0);     // j = 0
```

Kenar durum: `x == 0` için `0` döner.

---

## kuvvet

```imza
genel işlev kuvvet<T>(x: T, n: tam32) -> T
```

Ne yapar: `x` tabanını `n` defa kendisiyle çarparak `x^n`'i hesaplar (iteratif).

Örnek:

```kemgu-govde
değişken p: tam32 = kuvvet(2, 10);   // p = 1024
```

Kenar durum: `n == 0` için `1` döner. Eksi üs `PANIK: eksi us (kuvvet)`,
`T`'ye sığmayan sonuç panik verir. Kesirli `T`'de taşma sonsuzdur, panik değildir.

---

## kok_tam

```imza
genel işlev kok_tam(n: tam32) -> tam32
```

Ne yapar: `n`'in tamsayı karekökünü (taban) Newton-Raphson yöntemiyle hesaplar.

Örnek:

```kemgu-govde
değişken r: tam32 = kok_tam(17);   // r = 4
```

Kenar durum: `n < 2` için `n` olduğu gibi döner (yani `0 -> 0`, `1 -> 1`).
Yorumda belirtilen "n < 0 için 0 döner" niyetine karşılık, koddaki guard
`n < 2 { ver n; }` olduğundan negatif `n` argümanı doğrudan iterasyona girmez
ve `n` döner. Negatif girdi tanımlı kullanım dışıdır.

---

## mod

```imza
genel işlev mod<T>(a: T, b: T) -> T
```

Ne yapar: `a % b` (modulo/kalan) değerini döndürür. Generic; tüm sayısal tipler.

Örnek:

```kemgu-govde
değişken r: tam32 = mod(17, 5);   // r = 2
```

Kenar durum: `b == 0` için bölme/modulo sıfır davranışı kontrol edilmez —
çağıranın `b != 0` sağlaması gerekir.

---

## asal_mi

```imza
genel işlev asal_mi(n: tam32) -> mantıksal
```

Ne yapar: `n`'in asal olup olmadığını deneme bölmesiyle (trial division)
belirler. Çift sayıları eler, sonra `3`'ten başlayarak `i * i <= n` olana kadar
tek bölenleri dener.

Örnek:

```kemgu-govde
değişken b: mantıksal = asal_mi(13);   // b = doğru
```

Kenar durum: `n < 2` için `yanlış`; `n == 2` için `doğru`; çift `n` (>2) için
`yanlış`.

---

## fibonacci

```imza
genel işlev fibonacci(n: tam32) -> tam32
```

Ne yapar: 0-tabanlı Fibonacci dizisinin `n`. terimini hesaplar
(`fib(0)=0`, `fib(1)=1`, `fib(2)=1`, ...). İteratif.

Örnek:

```kemgu-govde
değişken f: tam32 = fibonacci(10);   // f = 55
```

Kenar durum: `n < 2` için `n` döner. 46. terim `tam32`'ye sığan son terimdir;
`n > 46` panik verir.

---

## faktoriyel

```imza
genel işlev faktoriyel(n: tam32) -> tam32
```

Ne yapar: `n!` (faktöriyel) değerini iteratif olarak hesaplar.

Örnek:

```kemgu-govde
değişken f: tam32 = faktoriyel(5);   // f = 120
```

Kenar durum: `n < 1` için `1` döner (yani `n == 0` ve negatif `n` için `1`).
`12!` `tam32`'ye sığan son değerdir; `n > 12` panik verir.

---

## cift_mi

```imza
genel işlev cift_mi<T>(n: T) -> mantıksal
```

Ne yapar: `n % 2 == 0` olup olmadığını döndürür (çift sayı testi).

Örnek:

```kemgu-govde
değişken b: mantıksal = cift_mi(4);   // b = doğru
```

Kenar durum: `0` çift kabul edilir (`doğru`). Negatif çift sayılarda davranış
modulo'nun işaret semantiğine bağlıdır.

---

## tek_mi

```imza
genel işlev tek_mi<T>(n: T) -> mantıksal
```

Ne yapar: `n % 2 != 0` olup olmadığını döndürür (tek sayı testi).

Örnek:

```kemgu-govde
değişken b: mantıksal = tek_mi(7);   // b = doğru
```

Kenar durum: `0` tek değildir (`yanlış`). Negatif tek sayılarda davranış
modulo'nun işaret semantiğine bağlıdır.

---

## negatif_mi

```imza
genel işlev negatif_mi<T>(x: T) -> mantıksal
```

Ne yapar: `x < 0` olup olmadığını döndürür.

Örnek:

```kemgu-govde
değişken b: mantıksal = negatif_mi(-1);   // b = doğru
```

Kenar durum: `x == 0` için `yanlış`.

---

## pozitif_mi

```imza
genel işlev pozitif_mi<T>(x: T) -> mantıksal
```

Ne yapar: `x > 0` olup olmadığını döndürür (sıfır dahil **değil**).

Örnek:

```kemgu-govde
değişken b: mantıksal = pozitif_mi(5);   // b = doğru
```

Kenar durum: `x == 0` için `yanlış` (sıfır pozitif sayılmaz).

---

## sifir_mi

```imza
genel işlev sifir_mi<T>(x: T) -> mantıksal
```

Ne yapar: `x == 0` olup olmadığını döndürür.

Örnek:

```kemgu-govde
değişken b: mantıksal = sifir_mi(0);   // b = doğru
```

Kenar durum: Yalnızca tam sıfır için `doğru`.

---

## iki_kat

```imza
genel işlev iki_kat<T>(x: T) -> T
```

Ne yapar: `x * 2` (ikiyle çarpım) değerini döndürür.

Örnek:

```kemgu-govde
değişken d: tam32 = iki_kat(21);   // d = 42
```

Kenar durum: Sığmayan sonuç `*` işlecindeki gibi sarar.

---

## yarisi

```imza
genel işlev yarisi<T>(x: T) -> T
```

Ne yapar: `x / 2` (ikiye bölüm) değerini döndürür.

Örnek:

```kemgu-govde
değişken y: tam32 = yarisi(10);   // y = 5
```

Kenar durum: Tamsayı tiplerinde tam sayı bölmesi yapılır (`yarisi(7) -> 3`,
kalan atılır).

---

## ikili_obeb

```imza
genel işlev ikili_obeb(a: tam32, b: tam32) -> tam32
```

Ne yapar: İki tamsayının en büyük ortak bölenini (OBEB/GCD) Öklid algoritmasıyla
hesaplar.

Örnek:

```kemgu-govde
değişken g: tam32 = ikili_obeb(48, 36);   // g = 12
```

Kenar durum: `ikili_obeb(0, x) = x` (yorumda belirtilen invaryant). Negatif
girdiler için işaret davranışı tanımlı kullanım dışıdır — `obeb_dizi`/`ekok_dizi`
çağrılarında girdiler önce `mutlak` ile normalleştirilir.

---

## ikili_ekok

```imza
genel işlev ikili_ekok(a: tam32, b: tam32) -> tam32
```

Ne yapar: İki tamsayının en küçük ortak katını (EKOK/LCM) hesaplar. Taşmayı
önlemek için önce böler: `(a / OBEB(a, b)) * b`.

Örnek:

```kemgu-govde
değişken l: tam32 = ikili_ekok(4, 6);   // l = 12
```

Kenar durum: `a == 0` veya `b == 0` ise `0` döner. `tam32`'ye sığmayan sonuç
panik verir.

---

## obeb_dizi

```imza
genel işlev obeb_dizi(xs: Dizi<tam32>) -> tam32
```

Ne yapar: Bir dizideki tüm sayıların OBEB'ini hesaplar. Akümülatör `0`'dan
başlar (`ikili_obeb(0, x) = x` invaryantı sayesinde doğru başlangıç) ve her
eleman `mutlak` ile normalleştirilir.

Örnek:

```kemgu-govde
değişken g: tam32 = obeb_dizi([12, 18, 24]);   // g = 6
```

Kenar durum: **Boş dizi -> `0`**. Tek eleman -> o elemanın mutlak değeri.
Negatifler mutlak değere indirgenir.

---

## ekok_dizi

```imza
genel işlev ekok_dizi(xs: Dizi<tam32>) -> tam32
```

Ne yapar: Bir dizideki tüm sayıların EKOK'unu hesaplar. Akümülatör `1`'den
(çarpımsal birim) başlar ve her eleman `mutlak` ile normalleştirilir.

Örnek:

```kemgu-govde
değişken l: tam32 = ekok_dizi([4, 6, 8]);   // l = 24
```

Kenar durum: **Boş dizi -> `1`** (çarpımsal birim). Herhangi bir eleman `0` ise
sonuç `0`. Negatifler mutlak değere indirgenir. Sığmayan sonuç panik verir.

---

## us_mod

```imza
genel işlev us_mod(taban: tam32, us: tam32, m: tam32) -> tam32
```

Ne yapar: `(taban^us) mod m` değerini hızlı üs (kareleme/square-and-multiply)
yöntemiyle hesaplar. Ara çarpımlar `tam64`'te tutularak `tam32` taşması önlenir.
Negatif taban modüle göre normalleştirilir.

Örnek:

```kemgu-govde
değişken r: tam32 = us_mod(2, 10, 1000);   // r = 24  (1024 mod 1000)
```

Kenar durum: `m == 1` için `0`. Eksi üs `PANIK: eksi us (us_mod)` verir. `m >= 1`
varsayılır. Negatif `taban`, `t < 0` ise `t + m` ile pozitife çekilir.

---

## kombinasyon

```imza
genel işlev kombinasyon(n: tam32, k: tam32) -> tam64
```

Ne yapar: Binom katsayısı `C(n, k)`'yı çarpımsal formülle hesaplar. Her adımda
tam bölünme garantilidir; ara değerler `tam64`'te tutulur. Simetri kullanılarak
`k = min(k, n - k)` alınır ve iterasyon sayısı azaltılır.

Örnek:

```kemgu-govde
değişken c: tam64 = kombinasyon(5, 2);   // c = 10
```

Kenar durum: `k < 0` veya `k > n` için `0`. `k == 0` -> `1`. `tam64`'e sığmayan
sonuç panik verir.

---

## permutasyon

```imza
genel işlev permutasyon(n: tam32, k: tam32) -> tam64
```

Ne yapar: `P(n, k) = n! / (n - k)! = n · (n-1) ··· (n-k+1)` permütasyon sayısını
hesaplar. Ara değerler `tam64`'te tutulur.

Örnek:

```kemgu-govde
değişken p: tam64 = permutasyon(5, 2);   // p = 20
```

Kenar durum: `k < 0` veya `k > n` için `0`. `k == 0` -> `1`. `tam64`'e sığmayan
sonuç panik verir.

---

## palindrom_mu

```imza
genel işlev palindrom_mu(n: tam32) -> mantıksal
```

Ne yapar: Bir sayının ondalık basamaklarının simetrik (palindrom) olup
olmadığını döndürür. Sayıyı `tam64`'te ters çevirir (`tam32` ters çevirmenin
taşmasını önlemek için) ve orijinaliyle karşılaştırır.

Örnek:

```kemgu-govde
değişken b: mantıksal = palindrom_mu(12321);   // b = doğru
değişken c: mantıksal = palindrom_mu(123);     // c = yanlış
```

Kenar durum: Negatif `n` -> `yanlış`. `0` -> `doğru`.
