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
