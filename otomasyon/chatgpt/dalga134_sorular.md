# Dalga 134 girdisi: bağımsız okurun soruları

Ölçüm paket 114 derleyicisiyle, ASan altında yapıldı. Her programı yeniden koştur.

## S1 vektor_sakla ilk argümanı

```kemgu
işlev main() -> tam32 {
değişken d: Dizi<tam32> = [1, 2, 3, 4];
değişken v: vektör<tam32, 4> = vektor_doldur(9);
vektor_sakla(d, 0, v);
yazdir_tam(d[0]);
 ver 0;
}
```
Ölçülen: 9

## S2 işaretli en küçük / -1

```kemgu
işlev main() -> tam32 {
değişken a: tam8 = -128;
değişken b: tam8 = -1;
yazdir_tam((a / b) olarak tam32);
 ver 0;
}
```
Ölçülen: -128

## S2b işaretli en küçük % -1

```kemgu
işlev main() -> tam32 {
değişken a: tam32 = -2147483648;
değişken b: tam32 = -1;
yazdir_tam(a % b);
yazdir_tam(a / b);
 ver 0;
}
```
Ölçülen: 0, -2147483648

## S3 değerlendirme sırası (işleç, argüman, dizi)

```kemgu
küresel değişken s: tam32 = 0;
işlev f(x: tam32) -> tam32 { güvensiz { s = s * 10 + x; ver s; } }
işlev g(a: tam32, b: tam32) -> tam32 { ver a - b; }
işlev main() -> tam32 {
değişken r = f(1) + f(2);
yazdir_tam(r);
yazdir_tam(g(f(3), f(4)));
değişken d: Dizi<tam32> = [f(5), f(6)];
yazdir_tam(d[0]); yazdir_tam(d[1]);
 ver 0;
}
```
Ölçülen: 13, -1111, 12345, 123456

## S4 kapanış yakalama: kopya mı

```kemgu
işlev main() -> tam32 {
değişken x = 1;
değişken f = |a: tam32| a + x;
x = 10;
yazdir_tam(f(0));
 ver 0;
}
```
Ölçülen: 1

## S5 yapı atama ve argüman kopyası

```kemgu
yapı K { n: tam32; }
işlev d(k: K) { k.n = 7; }
işlev main() -> tam32 {
değişken a = K { n: 1 };
değişken b = a;
b.n = 2;
yazdir_tam(a.n);
d(a); yazdir_tam(a.n);
 ver 0;
}
```
Ölçülen: 1, 1

## S6 literalin Dizi<T> parametresine geçişi

```kemgu
işlev ilk(d: Dizi<tam32>) -> tam32 { ver d[0]; }
işlev main() -> tam32 {
yazdir_tam(ilk([7, 2]));
 ver 0;
}
```
Ölçülen: 7

## S8 metin ==

```kemgu
işlev main() -> tam32 {
değişken a = metin_birlestir("ab", "c");
eğer a == "abc" { yazdir_tam(1); } değilse { yazdir_tam(0); }
 ver 0;
}
```
Ölçülen: 1

## S9 için döngüsünde büyüyen dizi

```kemgu
işlev main() -> tam32 {
değişken d: Dizi<tam32> = [1];
değişken say = 0;
için x: d { say = say + 1; eğer say < 3 { dizi_ekle(d, 2); } }
yazdir_tam(say);
 ver 0;
}
```
Ölçülen: 1

## S10 kesirli sıfıra bölme ve %

```kemgu
işlev main() -> tam32 {
değişken x = 0.0 / 0.0;
eğer x != x { yazdir_tam(1); }
değişken y = 7.5 % 2.0;
eğer y == 1.5 { yazdir_tam(2); }
 ver 0;
}
```
Ölçülen: 1, 2

## S11 bellek_serbest güvensiz mi

```kemgu
işlev main() -> tam32 {
bellek_serbest("a");
 ver 0;
}
```
Ölçülen: G001

## S12 eksik ver

```kemgu
işlev f(b: mantıksal) -> tam32 { eğer b { ver 1; } }
işlev main() -> tam32 {
yazdir_tam(f(yanlış));
 ver 0;
}
```
Ölçülen: T047

## S13 bağlamsız -2147483648 (derleyicide onarılıyor, YAZMA)

```kemgu
işlev main() -> tam32 {
değişken x = -2147483648;
yazdir_tam(x);
 ver 0;
}
```
Ölçülen: T001

## S13b tam8 -(-128)

```kemgu
işlev main() -> tam32 {
değişken y: tam8 = -128;
yazdir_tam((-y) olarak tam32);
 ver 0;
}
```
Ölçülen: -128

## S14 dosya_gecersiz kapatma

```kemgu
işlev main() -> tam32 {
değişken d = dosya_gecersiz();
dosya_kapat(d);
yazdir_tam(1);
 ver 0;
}
```
Ölçülen: 1

## S15 Dizi parametresine dizi_ekle

```kemgu
işlev ekle(d: Dizi<tam32>) { dizi_ekle(d, 9); }
işlev main() -> tam32 {
değişken d: Dizi<tam32> = [1];
ekle(d);
yazdir_tam(dizi_boyut(d));
 ver 0;
}
```
Ölçülen: 2

## S16 kullanılmayan sabit 1/0

```kemgu
sabit X: tam32 = 1 / 0;
işlev main() -> tam32 {
yazdir_tam(1);
 ver 0;
}
```
Ölçülen: 1

## S16b okunan sabit 1/0

```kemgu
sabit X: tam32 = 1 / 0;
işlev main() -> tam32 {
yazdir_tam(X);
 ver 0;
}
```
Ölçülen: PANIK sıfıra bölme (134)

## S16c sabit diziye ekleme

```kemgu
sabit D: Dizi<tam32> = [1, 2];
işlev main() -> tam32 {
dizi_ekle(D, 3);
yazdir_tam(dizi_boyut(D));
 ver 0;
}
```
Ölçülen: T022

## S17 dtam64 → tam8

```kemgu
işlev main() -> tam32 {
değişken x: dtam64 = 1;
değişken y = x olarak tam8;
yazdir_tam(y olarak tam32);
 ver 0;
}
```
Ölçülen: E004

## S17b tam64 → dtam16

```kemgu
işlev main() -> tam32 {
değişken x: tam64 = 1;
değişken y = x olarak dtam16;
yazdir_tam(y olarak tam32);
 ver 0;
}
```
Ölçülen: E004

## S18 metinde gömülü NUL

```kemgu
işlev main() -> tam32 {
değişken b: Dizi<tam8> = [65, 0, 66];
değişken s = metin_baytlardan(b, 0, 3);
yazdir_tam(metin_uzunluk(s));
 ver 0;
}
```
Ölçülen: 1

## S19 eğer ifadesi

```kemgu
işlev main() -> tam32 {
değişken x = eğer doğru { 1 } değilse { 2 };
yazdir_tam(x);
 ver 0;
}
```
Ölçülen: P010

## S20 (-1) olarak karakter

```kemgu
işlev main() -> tam32 {
değişken k: karakter = (-1) olarak karakter;
yazdir_tam(k olarak tam32);
 ver 0;
}
```
Ölçülen: -1

## S21 vektor_topla sarma

```kemgu
işlev main() -> tam32 {
değişken a: vektör<tam8, 4> = vektor_doldur(100 olarak tam8);
yazdir_tam(vektor_topla(a) olarak tam32);
 ver 0;
}
```
Ölçülen: -112

## S21b vektör +

```kemgu
işlev main() -> tam32 {
değişken a: vektör<tam32, 4> = vektor_doldur(3);
değişken b = a + a;
yazdir_tam(vektor_topla(b));
 ver 0;
}
```
Ölçülen: 24

## S22 &Dizi üzerinde r[i] okuma

```kemgu
işlev oku(r: &Dizi<tam32>) -> tam32 { ver r[0]; }
işlev main() -> tam32 {
değişken d: Dizi<tam32> = [4];
yazdir_tam(oku(&d));
 ver 0;
}
```
Ölçülen: 4

## S22b &değişken Dizi üzerinde r[i] yazma

```kemgu
işlev yaz(r: &değişken Dizi<tam32>) { r[0] = 5; }
işlev main() -> tam32 {
değişken d: Dizi<tam32> = [4];
yaz(&değişken d);
yazdir_tam(d[0]);
 ver 0;
}
```
Ölçülen: 5

## S23 kullan m::* ile yerel ad çakışması

```kemgu
// m.kem
genel işlev f() -> tam32 { ver 1; }
```
```kemgu
// ana.kem
kullan m::*;
işlev f() -> tam32 { ver 2; }
işlev main() -> tam32 {
yazdir_tam(f());
 ver 0;
}
```
Ölçülen: T024

## S24 karşılıklı kullan

```kemgu
// a.kem
kullan b;
genel işlev f(n: tam32) -> tam32 { eğer n == 0 { ver 0; } ver b::g(n - 1); }
```
```kemgu
// b.kem
kullan a;
genel işlev g(n: tam32) -> tam32 { eğer n == 0 { ver 1; } ver a::f(n - 1); }
```
```kemgu
// ana.kem
kullan a;
işlev main() -> tam32 {
yazdir_tam(a::f(2));
 ver 0;
}
```
Ölçülen: 0

## S26 iki özellikte aynı adlı yöntem

```kemgu
// ana.kem
özellik A { işlev f(&kendin) -> tam32; }
özellik B { işlev f(&kendin) -> tam32; }
yapı S { x: tam32; }
uygula A için S { işlev f(&kendin) -> tam32 { ver 1; } }
uygula B için S { işlev f(&kendin) -> tam32 { ver 2; } }
işlev main() -> tam32 {
değişken s = S { x: 0 }; yazdir_tam(s.f());
 ver 0;
}
```
Ölçülen: T024

## S27 varsayılan gövdeden başka yöntem

```kemgu
// ana.kem
özellik P {
 işlev bir(&kendin) -> tam32;
 işlev iki(&kendin) -> tam32 { ver kendin.bir() * 2; }
}
yapı S { n: tam32; }
uygula P için S { işlev bir(&kendin) -> tam32 { ver kendin.n; } }
işlev main() -> tam32 {
değişken s = S { n: 4 }; yazdir_tam(s.iki());
 ver 0;
}
```
Ölçülen: 8

## S28 &K üzerinde kendin (değer) yöntemi

```kemgu
// ana.kem
yapı K { n: tam32; }
uygula K { işlev oku(kendin) -> tam32 { ver kendin.n; } }
işlev f(r: &K) -> tam32 { ver r.oku(); }
işlev main() -> tam32 {
değişken k = K { n: 7 }; yazdir_tam(f(&k));
 ver 0;
}
```
Ölçülen: 7

## S29 T yalnız dönüş tipinden

```kemgu
// ana.kem
işlev bos<T>() -> Dizi<T> { ver []; }
işlev main() -> tam32 {
değişken d: Dizi<tam32> = bos();
yazdir_tam(dizi_boyut(d));
 ver 0;
}
```
Ölçülen: 0

## S30 boş dizi alanına bağlam

```kemgu
// ana.kem
yapı Q<T> { d: Dizi<T>; }
işlev main() -> tam32 {
değişken k: Q<tam32> = Q { d: [] };
yazdir_tam(dizi_boyut(k.d));
 ver 0;
}
```
Ölçülen: 0

## S31 sınırsız T üzerinde yöntem çağrısı (== serbest, yöntem T007)

```kemgu
// ana.kem
yapı K { n: tam32; }
uygula K { işlev boy(&kendin) -> tam32 { ver kendin.n; } }
işlev oku<T>(x: T) -> tam32 { ver x.boy(); }
işlev main() -> tam32 {
yazdir_tam(oku(K { n: 5 }));
 ver 0;
}
```
Ölçülen: T007

## S32 kısa devrenin sağında tüketim

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken b: tekkez<tam32> = tekkez_olustur(5);
eğer yanlış ve (kullan(b) == 5) { yazdir_tam(1); }
 ver 0;
}
```
Ölçülen: L005

## S33 seçimlik içinde tekkez

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken s: seçimlik<tekkez<tam32>> = değer(tekkez_olustur(3));
eşleş s { değer(b) => { yazdir_tam(kullan(b)); } hiç => {} }
 ver 0;
}
```
Ölçülen: 3

## S33b tüketilmeyen seçimlik<tekkez>

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken s: seçimlik<tekkez<tam32>> = değer(tekkez_olustur(3));
yazdir_tam(1);
 ver 0;
}
```
Ölçülen: L001

## S33c tüketilmeyen çeşit yükü

```kemgu
// ana.kem
çeşit C { A(tekkez<tam32>), B }
işlev main() -> tam32 {
değişken s = C::A(tekkez_olustur(3));
yazdir_tam(1);
 ver 0;
}
```
Ölçülen: L001

## S34 birleştirilmeyen görev

```kemgu
// ana.kem
işlev is() -> tam32 { ver 1; }
işlev main() -> tam32 {
eşleş görev_başlat(|| is()) { tamam(g) => { yazdir_tam(0); } hata(e) => {} }
 ver 0;
}
```
Ölçülen: L001

## S35 görevde panik

```kemgu
// ana.kem
işlev patla() -> tam32 { değişken z = 0; ver 1 / z; }
işlev main() -> tam32 {
eşleş görev_başlat(|| patla()) { tamam(g) => { yazdir_tam(görev_birleştir(g)); } hata(e) => {} }
 ver 0;
}
```
Ölçülen: PANIK, 134

## S36 karşı ucu olmayan kanal

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken k: kanal<tam32> = kanal_oluştur(1);
yazdir_tam(kanal_al(k));
 ver 0;
}
```
Ölçülen: süresiz bekler

## S37 tamsayıda kapsayıcı olmayan eşleş

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken x: tam32 = 2;
eşleş x { 1 => { yazdir_tam(1); } }
yazdir_tam(9);
 ver 0;
}
```
Ölçülen: 9

## S37b mantıksal eşleş

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken x = doğru;
eşleş x { doğru => { yazdir_tam(1); } yanlış => { yazdir_tam(0); } }
 ver 0;
}
```
Ölçülen: 1

## S38 desende sabit adı

```kemgu
// ana.kem
sabit A: tam32 = 1;
işlev main() -> tam32 {
değişken x = 2;
eşleş x { A => { yazdir_tam(10); } _ => { yazdir_tam(20); } }
 ver 0;
}
```
Ölçülen: 10

## S39 erişilemeyen kol

```kemgu
// ana.kem
çeşit D { A, B }
işlev main() -> tam32 {
eşleş D::B { _ => { yazdir_tam(1); } D::B => { yazdir_tam(2); } }
 ver 0;
}
```
Ölçülen: 1

## S40 & ile &değişken aynı değişkene

```kemgu
// ana.kem
işlev f(a: &tam32, b: &değişken tam32) -> tam32 { güvensiz { *b = 5; } ver *a; }
işlev main() -> tam32 {
değişken x = 1;
yazdir_tam(f(&x, &değişken x));
 ver 0;
}
```
Ölçülen: 5

## S41 döngü tahliyesinde ham işaretçi

```kemgu
// ana.kem
işlev main() -> tam32 {
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    değişken p: *tam32 = bölge_al(y, 1);
    güvensiz { p[0] = 7; }
    değişken i = 0;
    iken doğru {
        değişken d: Dizi<tam32> = [1, 2, 3, 4];
        i = i + 1;
        eğer i == 3000000 { güvensiz { yazdir_tam(p[0]); } geri_al(y); ver 0; }
    }
}
```
Ölçülen: 7

## S42 iki başvurudan birini döndürme

```kemgu
// ana.kem
işlev sec(a: &tam32, b: &tam32, ilk: mantıksal) -> &tam32 { eğer ilk { ver a; } ver b; }
işlev main() -> tam32 {
değişken x = 1;
değişken r = &x;
{ değişken y = 2; r = sec(&x, &y, yanlış); }
yazdir_tam(*r);
 ver 0;
}
```
Ölçülen: G006

## S43 panikten önceki yaz_tam (çalışma zamanı onarılıyor: çıktı görünecek)

```kemgu
// ana.kem
işlev main() -> tam32 {
yaz_tam(42);
değişken s = 0;
değişken x = 1 / s;
yazdir_tam(x);
 ver 0;
}
```
Ölçülen: 42, PANIK, 134

## S44 tekkez yapıda alan tüketimi

```kemgu
// ana.kem
yapı tekkez K { r: tekkez<tam32>; }
işlev main() -> tam32 {
değişken k = K { r: tekkez_olustur(5) };
yazdir_tam(kullan(k.r));
 ver 0;
}
```
Ölçülen: L001

## S45 bağlamsız vektor_doldur

```kemgu
// ana.kem
işlev main() -> tam32 {
değişken v = vektor_doldur(3);
yazdir_tam(vektor_topla(v));
 ver 0;
}
```
Ölçülen: 12

## Yalnız metin soruları

- `geri_al(y)` sonrası `bölge_al(y, …)` ile alınmış adres geçerli mi (kitap 04 kullanıyor)?
- `yerlesik.md` `metin_uzunluk` için "Son NUL" diyor; gömülü NUL ilkinde keser.
- `karakter`in genişliği ve işareti yazılı değil.
- `dosya_kapat`: A bölümü ile yerleşik tablosu çelişiyor.
