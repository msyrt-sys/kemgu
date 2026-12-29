# Generic işlevler ve özellikler

<!-- kos cikis=0 -->
```kemgu
işlev ikinci<T>(a: T, b: T) -> T { ver b; }
işlev main() -> tam32 {
    yazdir_tam(ikinci(2, 7));
    yazdir_metin(ikinci("ilk", "son"));
    ver 0;
}
```
```cikti
7
son
```

Her çağrıda `T` yeniden belirlenir. Tek bir çağrıdaki iki argüman ise
aynı tipe uymalıdır. `tam32` ve `dtam32` aynı genişliktedir ama işaretleri
farklıdır. Bir yapı için alanların aynı olması da tek başına tip eşitliği sağlamaz.

Eşitlik ve aritmetik işlemleri çağrıda somut tiple denetlenir.
Örneğin `x + x` için `tam32` uygun bir tiptir. Sınırı olmayan `T`
üzerinde ise `x.n = 3` veya `x.n + 1` yazamazsın. Alanı kullanmak
için yapının tipini belirt.
Yöntem çağırmak içinse `T` üzerinde uygun özellik sınırını bildir. `a == b` yazan
gövde sayı, metin ve yük taşımayan çeşitle çağrılır. Yapıda, yüklü çeşitte
ve dizide `==` olmadığı için aşağıdaki çağrı reddedilir. Yapının alanlarını
kendin karşılaştır, yüklü çeşidi `eşleş` ile ayır.

<!-- ret T053 -->
```kemgu
yapı Bilet { no: tam32; }
işlev ayni<T>(a: T, b: T) -> mantıksal { ver a == b; }
işlev main() -> tam32 {
    değişken b = Bilet { no: 4 };
    eğer ayni(b.no, 4) { yazdir_tam(b.no); }
    eğer ayni(b, b) { ver 1; }
    ver 0;
}
```

## Yöntem isteyen bir işlev

<!-- kos cikis=0 -->
```kemgu
özellik Fiyatli { işlev tutar(kendin) -> tam32; }
yapı Bilet { lira: tam32; }
uygula Fiyatli için Bilet {
    işlev tutar(kendin) -> tam32 { ver kendin.lira; }
}
işlev cift<T: Fiyatli>(urun: T) -> tam32 { ver 2 * urun.tutar(); }
işlev main() -> tam32 {
    yazdir_tam(cift(Bilet { lira: 18 }));
    ver 0;
}
```
```cikti
36
```

`kendin` çağrının alıcısıdır. `T: Fiyatli` sınırı derleyiciye hangi yöntemi
kullanabileceğini söyler. Bir yapıdaki sınır da kayıt ister.
Aşağıda `Kart` için `uygula Kayitli için Kart {}` eksik.

<!-- ret T030 -->
```kemgu
özellik Kayitli {}
yapı Kart { no: tam32; }
yapı Zarf<T: Kayitli> { veri: T; }
işlev oku(z: Zarf<Kart>) {}
işlev main() -> tam32 { ver 0; }
```

## Genel yapının değerini kurmak

Tipi belirtirken `Kutu<T>` yazarsın. Bir değer kurarken yapı adının
ardından doğrudan süslü ayraç gelir. `Kutu<T> { içerik: x }` yazarsan
ayrıştırıcı açılı ayraçları karşılaştırma olarak okumaya çalışır.
Aşağıdaki örnekte `T` hem işlevin dönüş tipinde hem de alanın tipinde var.

<!-- kos cikis=0 -->
```kemgu
yapı Kutu<T> { içerik: T; }
işlev sar<T>(x: T) -> Kutu<T> {
    ver Kutu { içerik: x };
}
işlev main() -> tam32 {
    değişken n: tam64 = 9000000000;
    değişken a = sar(n);
    değişken b = sar("çay");
    yazdir_tam64(a.içerik);
    yazdir_metin(b.içerik);
    ver 0;
}
```
```cikti
9000000000
çay
```

Tip bildiriminden hemen sonra atama yaparken `>` ile `=` arasına
boşluk koy. Bitişik `>=` tek bir karşılaştırma işlecidir.
[Halka örneğinde](../../test/ornekler/gunluk122/kap/model.kem) aynı
yöntemle sayılar ve metinler için ayrı kaplar kuruluyor.

## Özellik sınırını nerede ara?

Sınır, tipin kullanıldığı her yerde geçerlidir. Çoğu sayı örneğinde
yalnız 64 bitlik işaretli tip kayıtlı. Boş dizi boyunu soran örnekte
ise 32 bitlik tip kayıtlı.
Kendi programında seçtiğin tipin kaydını denetle.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T030 | `d: Dizi<tam32>` | Boş dizinin öğe tipi dönüş bağlamından geliyor. Bu tip de sınırı sağlamalı. | [`d: Dizi<tam64>`](../../tests/kural169/ornek/donus.kem) |
| T014 | `kur()` | Yalnız dizinin boyu sorulunca öğe tipi çıkarılamaz. Kurucuya sınırı sağlayan tipi ver. | [`kur::<tam32>()`](../../tests/kural169/ornek/belirle.kem) |
| T030 | `Dış<U>` | İç alan sınırlıysa dış yapının parametresi bu koşulu taşımalı. | [`Dış<U: P>`](../../tests/kural169/ornek/bildirim.kem) |
| T030 | `T: Üst<tam32>` | Özelliğe verilen tip de o özelliğin koşulunu sağlamalı. | [`T: Üst<tam64>`](../../tests/kural169/ornek/ust.kem) |
| T030 | `n: tam32` | Kurucuya giren sayının tipi alanı belirliyor. Özelliğe kayıtlı tipi kullan. | [`n: tam64`](../../tests/kural169/ornek/kurulum.kem) |
| T030 | `yap(&s)` | Özellik alıcıyı değiştiriyor. Salt okunur başvuru bu yetkiyi vermez. | [`yap(&değişken s)`](../../tests/kural169/ornek/yazan.kem) |

### Yöntemin imzası

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T020 | `-> Dizi<metin>` | Genel dizi her zaman metin taşımaz. Alıcıyı döndürürken öğe tipini koru. | [`-> Dizi<T>`](../../tests/kural169/ornek/hedef.kem) |
| T007 | `kendin.yok()` | Varsayılan gövde yalnız özelliğin sunduğu yöntemlere güvenebilir. | [`kendin.oku()`](../../tests/kural169/ornek/varsayilan.kem) |
| T049 | `x: tam32` | Uygulamada seçilen tip argümanı parametreye de uygulanır. İmzayı buna göre yaz. | [`x: tam64`](../../tests/kural169/ornek/imza.kem) |
| T049 | `seç<U: P>` | Uygulama çağırandan özellikte bulunmayan ek bir sınır isteyemez. | [`seç<U>`](../../tests/kural169/ornek/ek.kem) |
| T024 | `işlev al(&kendin) -> tam32 { ver 2; }` | İki varsayılan yöntem aynı adı getiriyor. İkincisini ayır. | [`işlev ek(&kendin) -> tam32 { ver 2; }`](../../tests/kural169/ornek/adas.kem) |
| T002 | `işlev oku(kendin)` | Serbest işlevin alıcısı yoktur. Olağan parametreye ad ve tip ver. | [`işlev oku(n: tam32)`](../../tests/kural169/ornek/alici.kem) |

### Adres hangi çağrıdan sonra yaşayacak?

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| G006 | `ver kendin[0].kur(n);` | Alıcının öğesi üzerinden kurulan değerin ömrü belirsiz. Çağıranın hazırladığı aynı değeri geçir. | [`ver y;`](../../tests/kural169/ornek/kurucu.kem) |
| G006 | `koy(kısa, adresler)` | Kapanışın aldığı adres dış dizide kalabilir. Vericiyi ve diziyi sayı taşıyacak biçimde seç. | [`koy(sayı, sayılar)`](../../tests/kural169/ornek/parametre.kem) |
| G006 | `yerel(&depo)` | Yerel adres yöntemden sonra depoda kalabilir. Bu hesap için sayıyı okuyup sonuç döndüren alıcı kullan. | [`yerel(&ölçü)`](../../tests/kural169/ornek/sinir.kem) |
| G006 | `d: Dizi<&tam32>` | Alıcının alanı adres tutabiliyorsa yöntem saklamasa bile çağrı reddedilebilir. Adres gerekmiyorsa sayıyı sakla. | [`d: Dizi<tam32>`](../../tests/kural169/ornek/temkin.kem) |

Bir özelliğin yöntemine yerel bir sayının adresini veriyorsun. Aşağıda
yöntem yalnız sayıyı okuyor. Yine de alıcının dizisi başvuru saklayabildiği
için **çağrı** G006 alıyor. Derleyici burada alıcının tipine bakıyor.
Dizinin yalnız sayıları tutması yeterliyse ikinci biçimi kullan.

<!-- örnek G006 -->
<!-- ret G006 -->
```kemgu
özellik Al { işlev al(&kendin, x: &tam32) -> tam32; }
yapı S { d: Dizi<&tam32>; }
uygula Al için S { işlev al(&kendin, x: &tam32) -> tam32 { ver *x; } }
işlev yerel<Q: Al>(q: &Q) -> tam32 { değişken n = 42; ver q.al(&n); }
işlev main() -> tam32 {
    değişken s = S { d: [] };
    yazdir_tam(yerel(&s));
    ver 0;
}
```

<!-- örnek alıcı -->
<!-- kos cikis=0 -->
```kemgu
özellik Al { işlev al(&kendin, x: &tam32) -> tam32; }
yapı S { d: Dizi<tam32>; }
uygula Al için S { işlev al(&kendin, x: &tam32) -> tam32 { ver *x; } }
işlev yerel<Q: Al>(q: &Q) -> tam32 { değişken n = 42; ver q.al(&n); }
işlev main() -> tam32 {
    değişken s = S { d: [] };
    yazdir_tam(yerel(&s));
    ver 0;
}
```
```cikti
42
```

Benzer bir ret, dizi veya seçimlik içinden alınan bir değerin
sınırlı yöntemini çağırıp sonucunu döndürürken de görülebilir.
Sonuç bir başvuru taşıyorsa onu çağıranın hazırlaması ömrü açık eder.

### Yöntemin tipini seç

`kendin` yöntemin ilk parametresidir. Yöntemin kendi tip argümanını
çağrıda verebilirsin. Fazla tip argümanı T044 verir. İçe aktarılan
bir işlevde de beklenen dönüş tipi, tip argümanını belirleyebilir.

<!-- örnek yöntem -->
<!-- kos cikis=0 -->
```kemgu
yapı Seçici { sıra: tam32; }
uygula Seçici { işlev seç<T>(&kendin, x: T) -> T { ver x; } }
işlev main() -> tam32 {
    değişken s = Seçici { sıra: 1 };
    değişken n: tam64 = s.seç::<tam64>(42);
    yazdir_tam(n olarak tam32);
    ver 0;
}
```
```cikti
42
```

Sınırlı tipin kendisi başvuruysa yöntem çağrısı gerçek alıcıya ulaşır.
Kapanış içinden çağırdığın yöntem de çevreleyen yöntemin alıcısını
kullanır. Doğrudan çift başvuruda ise önce bir kat açman gerekir.
`rr: &&S` için `(*rr).oku()` yaz. Açık tip verirken de aynı adımı
uygula. Örneğin yöntemin bir tip parametresi varsa
`(*rr).oku::<tam32>(1)` yazabilirsin. Bir kat açmadan çağırırsan
[yalın çağrıda T007, açık tipli örnekte T044](../dil/KEMGU_Dil_Tanimi_1.0.md#cift-alici)
alırsın. Bu örnekte tip argümanı sayısını değiştirmen gerekmez.

### Tanıyı kendin gör

<details>
<summary>T014 tanısını dene</summary>

<!-- örnek T014 -->
<!-- ret T014 -->
```kemgu
özellik P {}
uygula P için tam32 {}
işlev kur<T: P>() -> Dizi<T> { ver []; }
işlev main() -> tam32 {
    yazdir_tam(dizi_boyut(kur()));
    ver 0;
}
```

</details>

<details>
<summary>T020 tanısını dene</summary>

<!-- örnek T020 -->
<!-- ret T020 -->
```kemgu
uygula<T> Dizi<T> { işlev al(kendin) -> Dizi<metin> { ver kendin; } }
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [42];
    yazdir_tam(dizi_boyut(d.al()));
    ver 0;
}
```

</details>

<details>
<summary>T007 tanısını dene</summary>

<!-- örnek T007 -->
<!-- ret T007 -->
```kemgu
özellik Oku {
    işlev oku(&kendin) -> tam32;
    işlev al(&kendin) -> tam32 { ver kendin.yok(); }
}
yapı S { n: tam32; }
uygula Oku için S { işlev oku(&kendin) -> tam32 { ver kendin.n; } }
işlev main() -> tam32 {
    değişken s = S { n: 42 };
    yazdir_tam(s.al());
    ver 0;
}
```

</details>

<details>
<summary>T049 tanısını dene</summary>

<!-- örnek T049 -->
<!-- ret T049 -->
```kemgu
özellik P {}
uygula P için tam32 {}
özellik Seç { işlev seç<T>(&kendin, x: T) -> T; }
yapı S { n: tam32; }
uygula Seç için S { işlev seç<U: P>(&kendin, x: U) -> U { ver x; } }
işlev main() -> tam32 {
    değişken s = S { n: 42 };
    yazdir_tam(s.seç(s.n));
    ver 0;
}
```

</details>

<details>
<summary>T024 tanısını dene</summary>

<!-- örnek T024 -->
<!-- ret T024 -->
```kemgu
özellik A { işlev al(&kendin) -> tam32 { ver 42; } }
özellik B { işlev al(&kendin) -> tam32 { ver 2; } }
yapı S { n: tam32; }
uygula A için S {}
uygula B için S {}
işlev main() -> tam32 {
    değişken s = S { n: 1 };
    yazdir_tam(s.al());
    ver 0;
}
```

</details>

<details>
<summary>T002 tanısını dene</summary>

<!-- örnek T002 -->
<!-- ret T002 -->
```kemgu
işlev oku(kendin) -> tam32 { ver 42; }
işlev main() -> tam32 {
    yazdir_tam(oku(42));
    ver 0;
}
```

</details>

<details>
<summary>T044 tanısını dene</summary>

<!-- örnek T044 -->
<!-- ret T044 -->
```kemgu
yapı Seçici { sıra: tam32; }
uygula Seçici { işlev seç<T>(&kendin, x: T) -> T { ver x; } }
işlev al(s: Seçici) -> tam32 { ver s.seç::<tam32, tam8>(3); }
```

</details>

## Alıştırma 1

Genel bir işlevle iki sayıdan ve iki metinden ilkini seç.

[Çözümü aç](cozumler.md#ders-11-1)

## Alıştırma 2

Bir yapıyı boş bir özelliğe kaydet. Sınırlı işlevle taşı ve numarasını yaz.

[Çözümü aç](cozumler.md#ders-11-2)

## Alıştırma 3

`Boy` özelliğini uygulayan bir şeride uzunluğunu sor.

[Çözümü aç](cozumler.md#ders-11-3)

[Sonraki bölüm · Kütüphane turu](12-stdlib.md)
