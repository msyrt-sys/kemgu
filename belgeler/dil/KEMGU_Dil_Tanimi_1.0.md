# KEMGU Dil Tanımı 1.0

Bu taslak, KEMGU ile yazılmış derleyicinin davranışını
tanımlar. Kuralların kimlikleri baskılar arasında değişmez. Bir kural
kalkarsa numarası yeniden kullanılmaz. SOZ sözcük yapısını, SOZDIZIM
dilbilgisini, TIP türleri, MOD adları ve modülleri, BEL belleği,
ES eşzamanlılık ve zaman kısıtlarını, CAL çalışma zamanını, YER
yerleşikleri gösterir.

Her DT kuralının altında önce çalışan program ve çıktısı, sonra reddedilen
program bulunur. Tanı satırı örneğin ilk satırından başlayarak sayılır.
Boş çıktı bloğu sessiz sonlanma demektir.

[Sözcükler](#dt-soz-001) · [Sözdizimi](#dt-sozdizim-001) ·
[Tipler](#dt-tip-001) · [Modüller](#dt-mod-001) · [Bellek](#dt-bel-001) ·
[Eşzamanlılık](#dt-es-001) · [Çalışma zamanı](#dt-cal-001) ·
[Yerleşikler](#dt-yer-001) · [Açık kararlar](#kararlar)

[Terimler, kural dizini ve kitap bağlantıları](dizin.md) · [Uyumluluk taslağı](#uyumluluk)

## Önceki belgelerin durumu

| Belge | 1.0 için işlevi |
|---|---|
| [Lexer](../KEMGU_Lexer_Spesifikasyonu.md), [EBNF](../KEMGU_Grammar_EBNF.md) | Dil yüzeyinde bu tanım geçer. Eski metinler tarihçedir. |
| [Lineer tipler](../KEMGU_Linear_Types_Spec_V1.md), [yetki](../KEMGU_Capability_Spec_V1.md), [SIMD](../KEMGU_SIMD_Spec_V1.md) | Kullanım kurallarını bu tanım devralır. Tasarım gerekçeleri korunur. |
| [Sabit süre](../KEMGU_Sabitsure_Spec_V1.md), [gerçek zaman](../KEMGU_Realtime_Spec_V1.md) | Kaynak kabulünde bu tanım geçer. Analiz gerekçeleri eski belgelerde kalır. |
| [Bellek modeli](../KEMGU_Bellek_Modeli.md), [işlemsel anlam](../KEMGU_Operasyonel_Semantik.md), [DRF](../KEMGU_DRF_Teoremi.md) | Biçimsel modeller ve varsayımlar için başvuru kaynağıdır. |
| [Kitap](../kitap/01-baslangic.md) | Öğretici örnekler sunar. |

## Sözcük yapısı

<a id="dt-soz-001"></a>

### DT-SOZ-001 Adlar ve yorumlar

Kaynak UTF-8 olarak okunur; dosya başındaki BOM atılır. Adlar ASCII harf, `_` veya çÇğĞıİöÖşŞüÜ ile
başlar. Devamında ASCII rakam da olabilir. Büyük ve küçük harf ayrıdır.
Boşluk, sekme ve satır sonu sözcükleri ayırır. `//` satırın kalanını
örter. `/* … */` yorumları iç içe geçebilir. Kapanmayan
yorum L012 ile reddedilir. Hiçbir sözcüğe giremeyen karakter ve dosyanın herhangi bir
yerindeki NUL baytı L013 ile reddedilir. [Anahtar sözcükler](anahtar.md)
sıradan ad yerinde kullanılamaz. `opak` yapı adının önünde, `Dizi`
tip uygulamasında, `mimari`, `şablon`, `çevrim`, `girdi`, `çıktı` ve
`bozulan` ise assembly bloğunda özel anlam kazanır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken ölçü_2 = 7; /* dış /* iç */ son */
    yazdir_tam(ölçü_2); // son değer
    ver 0;
}
```
```cikti
7
```

<!-- ret P046 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken için = 7;
    ver 0;
}
```

<!-- ret L012 satir=2 -->
```kemgu
işlev main() -> tam32 { ver 0; }
/* açık /* iç */
```

<!-- ret L013 satir=2 -->
```kemgu
işlev main() -> tam32 {
    ver 1 @ 2;
}
```

<a id="ayrilmis-adlar"></a>

#### Ayrılmış adlar

[46 anahtar sözcük](anahtar.md) vardır. Örneğin `genel` bir bildirimde
görünürlüğü belirtir. Değişken adı olarak `genel` reddedilir (P046),
`geneli` kabul edilir.

<a id="dt-soz-002"></a>

### DT-SOZ-002 Sayı yazımı

Ondalık sayıda alt çizgi grupları ayırabilir. `0x`, `0o` ve `0b`
sırasıyla on altı, sekiz ve iki tabanını seçer. Önek harfi büyük de
olabilir. Ondalık kesir nokta veya `e` / `E` ve isteğe bağlı işaretli
üs içerir. `..` kesir noktası olarak okunmaz. Eksi ayrı işleçtir.
Tabanın dışındaki rakam aynı sayıya katılamaz. Önekten ya da `e`den sonra
en az bir rakam gelir (L013).

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(0xA + 0o10 + 0B11 + 1_000);
    yazdir_tam(2.5e+1 olarak tam32);
    ver 0;
}
```
```cikti
1021
25
```

<!-- ret P082 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 0b102;
    ver 0;
}
```

<!-- ret L013 satir=2 -->
```kemgu
işlev main() -> tam32 {
    ver 0x;
}
```

<a id="dt-soz-003"></a>

### DT-SOZ-003 Metin ve karakter

Çift tırnak içindeki metinde kaçış dönüşümü yoktur. Ters bölü
tarama sırasında sonraki baytı atlatır ama değerde kalır: `"\"` kapanmaz.
Satır sonunu atlatmaz. Ham metin
`r"..."` veya `r#"..."#` biçimindedir. Satır sonu içerebilir. Açılıştaki
kadar `#` kapanış tırnağını izler. Satır sonundan önce kapanmayan metin
L014, dosya sonuna kadar kapanmayan ham metin L015 ile reddedilir.
Tek tırnak tek karakteri sınırlar; burada da kaçış yoktur. `'\'` ters bölüdür,
`'\n'` iki karakterdir (L010). Satır sonu `10 olarak karakter` diye yazılır.
Taşınabilir karakter örneğinde tek bayt kullanılır. Çok baytlı literal ilk UTF-8 baytını verir. Bu durum
[açık kararlarda](#kararlar) ele alınır.
`yaz_karakter` ve `yazdir_karakter` değeri UTF-8 olarak yazar; kod noktası
olmayan değer (eksi, U+10FFFF üstü, vekil aralığı) yerine U+FFFD yazılır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("a\nb");
    yazdir_metin(r#"a"b"#);
    yazdir_karakter('K');
    ver 0;
}
```
```cikti
a\nb
a"b
K
```

<!-- ret T001 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken k: karakter = "K";
    ver 0;
}
```

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam('\' olarak tam32);
    yazdir_tam(metin_uzunluk("a\"b"));
    ver 0;
}
```
```cikti
92
4
```

<!-- ret L010 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken k = '\n';
    ver 0;
}
```

<!-- ret L014 satir=2 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("a);
    ver 0;
}
```

<!-- ret L014 satir=2 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("a\
b");
    ver 0;
}
```

<!-- ret L015 satir=2 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin(r#"a");
    ver 0;
}
```

## Sözdizimi

<a id="dt-sozdizim-001"></a>

### DT-SOZDIZIM-001 İşleçler ve atama

[EBNF ve öncelik tablosu](gramer.md) programın biçimini verir.
Sonekler öneklerden, önekler ikili işleçlerden önce bağlanır.
Aynı basamaktaki ikili işleçler soldan gruplanır. `ve` ile `veya` sonucu sol
yanı belirliyorsa sağ yanı hesaplamaz. Atama bir deyimdir.
`+=` bir atama biçimi olarak kabul edilmez.
Hedef yazılabilir bir yer olmalıdır. Sonuç yerine yeni değer yazılır.
İkili işlecin işlenenleri, çağrı argümanları ve dizi öğeleri soldan sağa hesaplanır.
Yapı alanlarının değerleri yazıldıkları sırada hesaplanır.
Yöntemin alıcısı argümanlardan, diziye atamada indis sağ taraftan önce hesaplanır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken x = 10 - 3 - 2;
    x = x + 2 * 3;
    yazdir_tam(x);
    ver 0;
}
```
```cikti
11
```

<!-- ret T022 satir=2 -->
```kemgu
işlev main() -> tam32 {
    3 = 4;
    ver 0;
}
```

<a id="atama-etkisi"></a>

#### Atama hangi değeri değiştirir?

Sayı parametresine atama çağırandaki sayıyı değiştirmez. `eşleş`
kolunda sayısal yüke, `için` döngüsünde sayısal öğeye bir ad verilebilir.
Bu ada atama yalnız yerel kopyayı değiştirir.
`d[i].n = 8` yazılabilir dizideki öğenin alanını değiştirir.
Aynı dinamik diziyi paylaşan adlar yeni değeri görür.
Salt okunur başvuruyla bu alana yazılamaz (T022).
`&d[i].n` ise o anda alınmış kopyayı gösterir.

`Dizi<tam32>` parametresinde `d[0] = 2` çağıranın da gördüğü öğeye yazar.
Ardından `d = [3]` yazılırsa yalnız işlevdeki ad yeni diziye bağlanır.
Çağıran ilk dizide 2 okur.

[Çalışan örnek](../kitap/02-akis.md) bu dört atamadan sonra kaynağı yeniden okur.

<a id="dt-sozdizim-002"></a>

### DT-SOZDIZIM-002 Akış ve dönüş

Blok sırasıyla çalışır. `eğer` bir dal seçer. `iken` her turdan
önce koşulu sınar. İki koşul da mantıksal olmalıdır. `için x: d` dizi
öğelerini sırayla bağlar. `ver` işlevden döner. Dönüş tipi yazılmayan
işlevin tipi `boş` olur. Değer döndüren işlevde `ver` çıktısı dönüş
tipiyle uyumlu olmalıdır.
Değer döndüren işlevin sonuna `ver` olmadan ulaşılabiliyorsa T047 verilir.
`için` dizi ifadesini bir kez hesaplar ve başlangıçtaki öğe sayısı kadar ilerler.
Her tur kendi öğesini o anda okur.

Bloklar, tipler, desenler ve modüller iç içe en çok 128 kat,
ifadeler ve `değilse eğer` zinciri en çok 1000 kat olabilir. Fazlası
derlenmez.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken s = 0;
    değişken d: Dizi<tam32> = [1, 2];
    için x: d { s = s + x; }
    iken s < 5 { s = s + 1; }
    eğer s == 5 { yazdir_tam(s); } değilse { ver 1; }
    ver 0;
}
```
```cikti
5
```

<!-- ret T021 satir=2 -->
```kemgu
işlev main() -> tam32 {
    eğer 1 { ver 1; }
    ver 0;
}
```

<a id="dt-sozdizim-003"></a>

### DT-SOZDIZIM-003 Bildirim ve sabit

Üst düzey `sabit` bildiriminde hem tip hem değer zorunludur.
Sabit bir ifadede adıyla okunur. Sabite, elemanına ya da alanına atama
ve sabite `&değişken` alma T022 ile reddedilir; `&değişken kendin`
metodu da çağrılamaz. Değer her okumada aynı olmalıdır: işlev çağrısı
içeremez ve kendisine dayanamaz; başka sabitler, modül yolu ya da başka
dosya üzerinden dönse de (E012). Varyant kurma, dizi, yapı ve
kapanış serbesttir.
Sabitin değeri okunduğunda hesaplanır, okunmayan sabitte sıfıra bölme panik yaratmaz.
Sabit diziye `dizi_ekle` ile öğe eklenemez (T022).
Sabit diziden alınan kopyayı değiştirmek sonraki okumayı etkilemez.

<!-- kos cikis=0 -->
```kemgu
sabit BOY: tam32 = 4;
işlev main() -> tam32 { yazdir_tam(BOY); ver 0; }
```
```cikti
4
```

<!-- ret P031 satir=1 -->
```kemgu
sabit BOY = 4;
işlev main() -> tam32 { ver BOY; }
```

<!-- ret E012 satir=1 -->
```kemgu
modül m { genel sabit A: tam32 = n::B; }
modül n { genel sabit B: tam32 = m::A; }
```

<!-- ret T022 satir=2 -->
```kemgu
sabit BOY: tam32 = 4;
işlev main() -> tam32 { BOY = 3; ver BOY; }
```

## Tipler

<a id="dt-tip-001"></a>

### DT-TIP-001 Başlangıç değeri

`değişken ad: T = ifade;` yerel bir ad bağlar. Başlangıç değeri
bildirilen tiple uyumlu olmalıdır. Rakam içeren bir metin tamsayıya
kendiliğinden dönüşmez.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = 3;
    yazdir_tam(n);
    ver 0;
}
```
```cikti
3
```

<!-- ret T001 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = "3";
    ver 0;
}
```

<a id="dt-tip-002"></a>

### DT-TIP-002 Skaler tipler ve çıkarım

İşaretli `tam8`, `tam16`, `tam32`, `tam64` ile işaretsiz
`dtam8`, `dtam16`, `dtam32`, `dtam64` sonlarındaki bit sayısını taşır.
`kesirli32` ve `kesirli64` kayan noktalıdır. `mantıksal` değerleri
`doğru` ve `yanlış`tır. `metin`, `karakter` ve `boş` ayrı tiplerdir.

Açıklamasız bağlama sağ tarafın tipini alır. Bağlamsız tamsayı ilk
sığdığı `tam32`, `tam64`, `dtam64` tipini, kesir `kesirli64` tipini alır;
eksi işaretiyle literal tek değerdir (`-2147483648` `tam32`, `2147483648`
`tam64`). Beklenen sayısal tip, aynı aileden yalın literale ve salt
literal aritmetiğine bağlam sağlar. Tamsayı literali hedefe sığmalıdır; işaretsiz tipe eksi literal de
sığmaz (T043). Sarma istenirse `0 - 1` yazılır. Kesirli literal en yakın
değere yuvarlanır; sonsuza taşarsa T043’tür (`kesirli32` için `1e39`),
sıfıra yuvarlanan çok küçük değer geçerlidir.
`karakter` 32 bitlik işaretli bir değer taşır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 2147483648;
    değişken küçük: tam8 = -128;
    yazdir_tam64(n + 1);
    yazdir_tam(küçük olarak tam32);
    ver 0;
}
```
```cikti
2147483649
-128
```

<!-- ret T043 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam8 = 128;
    ver 0;
}
```

<a id="dt-tip-003"></a>

### DT-TIP-003 Dönüşümler

Tipi belli iki farklı genişlik kendiliğinden eşitlenmez.
`olarak` sayısal veya karakter değerini açıkça dönüştürür. Tamsayı
daraltması üst bitleri atar. İşaretli genişletme işareti korur.
64 bitlik tamsayıdan doğrudan 8 veya 16 bite ve `kesirli64`ten
`kesirli32`ye kayıplı dönüşüm E004 verir. `metin` için ayrıştırma gerekir.
Kesirli sayı tamsayıya dönüşürken kesir bölümü atılır. Sonuç hedefe
sığmıyorsa hedefin en yakın sınırıdır; sayı olmayan değer (NaN) 0 verir.
Özdeş vektör tipine dönüşüm etkisizdir, eşit sayıda sayısal şeritte
her şerit skaler kurallara (E004 dahil) göre dönüşür, diğer vektör
dönüşümleri E002 verir.
`*T olarak metin` yalnız `güvensiz` içinde yazılır (E002):
metin, sonlandırıcı sıfır baytına kadar okunur.
Kesirli sayılarda tekli `-` işareti çevirir; `-0.0` eksi sıfırdır.
NaN hiçbir sayıya, kendine de eşit değildir: `!=` doğru, öteki
karşılaştırmalar yanlış verir.
`olarak sabitsüre<T>` da kaynağın ve `T`nin iç tipleri arasında bu
kurallara uyar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(300.7 olarak dtam8 olarak tam32);
    yazdir_tam((-5.5) olarak dtam32 olarak tam32);
    yazdir_tam(1.0e30 olarak tam32);
    yazdir_tam((-5.5) olarak tam32);
    ver 0;
}
```
```cikti
255
0
2147483647
-5
```

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = 257;
    yazdir_tam((n olarak tam8) olarak tam32);
    ver 0;
}
```
```cikti
1
```

<!-- ret E002 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken x = "1" olarak tam32;
    ver 0;
}
```

<!-- ret E002 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 4> = vektor_doldur(3);
    ver v olarak tam32;
}
```

<!-- ret E004 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken x: tam64 = 300;
    değişken s = x olarak sabitsüre<tam8>;
    ver 0;
}
```

<a id="dt-tip-004"></a>

### DT-TIP-004 Yapılar ve diziler

Yapı adı tipi belirler. Alan seçimi noktayla yapılır. Yapı
deseninde tüm alanlar sayılır. Dizi tek öğe tipi taşır. Boş dizide bu
tip bağlamdan gelmelidir. Uzunluğu bilinen açıklamasız yığın dizisi
ile `Dizi<T>` başlığı farklıdır. Yığın dizisi doğrudan dinamik parametreye
geçirilemez. `Dizi<T>` açıklaması dinamik gösterimi seçer.

<!-- kos cikis=0 -->
```kemgu
yapı Nokta { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken a = Nokta { x: 2, y: 5 };
    değişken d: Dizi<tam32> = [a.x, a.y];
    yazdir_tam(dizi_al(d, 1));
    ver 0;
}
```
```cikti
5
```

<!-- ret T014 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken d = [];
    ver 0;
}
```

<a id="dt-tip-005"></a>

### DT-TIP-005 İşlevler ve kapanışlar

İşlev tipi parametreleri ve sonucu taşır. Lambda parametrelerinin
tipi yazılır. Lambda bir ifade veya blok döndürür. Çevreden değer
yakalayabilir. İşlev ya da lambda bağlaması yeniden atanamaz.
Metin, dizi ya da yapı yakalayan lambda işlevden döndürülemez (G005) ve
çerçeveden uzun yaşayan bir yere konamaz (G006); çağrıya argüman
olarak verilebilir. Normal yerleşiğin adı da değerdir; tek bir işlev
tipi olmayan ya da `güvensiz` isteyen yerleşik değer olamaz (T002).
Kapanış oluşturulurken yakalanan sayının değeri kopyalanır.
Yapı da böyle kopyalanır, dinamik dizide aynı diziye erişim saklanır.
Yalnız sayı yakalayan kapanış işlevden döndürülebilir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken ek = 4;
    değişken artır = |x: tam32| x + ek;
    yazdir_tam(artır(3));
    ver 0;
}
```
```cikti
7
```

<!-- ret G004 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken f = |x: tam32| x;
    f = |x: tam32| x + 1;
    ver 0;
}
```

<a id="kapanis-atama"></a>

#### Kapanışın kopyası ve paylaşılan öğe

Kapanışın dışarıdan yakaladığı bağa atama T022 verir. Kural bütün
değer tiplerini kapsar. Örneğin metni, çeşidi, `seçimlik` veya `sonuç`
değerini, diziyi ya da başvuruyu yeniden bağlayamazsınız. Kopyalanan
yapının alanına `k.a = 5` yazmak da aynı hatayı verir. Yeni değeri
döndürün veya kapanış içinde ayrı bir yerel değişken kullanın.

`d = [5]` bağı değiştirir. Buna karşılık `d[0] = 5` paylaşılan öğeye
yazar. Dışarıda da 5 okunur. Yakalanan değiştirilebilir başvuru
üzerinden hedefe yazılabilir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1];
    değişken yaz = || { d[0] = 5; };
    yaz();
    yazdir_tam(d[0]);
    ver 0;
}
```
```cikti
5
```

<!-- ret T022 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1];
    değişken yaz = || { d = [5]; };
    yaz();
    ver 0;
}
```

**Kopyaya dolaylı yazma (G550).** Kapanış içinde kopyanın
`&değişken` başvurusunu almak ve `&değişken kendin` yöntemi
çağırmak geçer. İki işlem de aşağıda yalnız kopyayı değiştirir.
Son satırda dışarıdaki alan hâlâ 1'dir.

<!-- kos cikis=0 -->
```kemgu
yapı K { a: tam32; }
işlev yaz(r: &değişken K) { r.a = 3; }
uygula K { işlev yaz(&değişken kendin) { kendin.a = 5; } }
işlev main() -> tam32 {
    değişken k = K { a: 1 };
    değişken f = || {
        yaz(&değişken k);
        yazdir_tam(k.a);
        k.yaz();
        yazdir_tam(k.a);
    };
    f();
    yazdir_tam(k.a);
    ver 0;
}
```
```cikti
3
5
1
```

<a id="dt-tip-006"></a>

### DT-TIP-006 Tip parametreleri ve özellikler

İşlev ve yapı tip parametreleri alabilir. İşlev çağrısında tip
argümanı çıkarılır veya `::<T>` ile verilir. Açık sayı bildirimle
eşleşmelidir. Yöntem çağrısı da tip argümanı alır: `s.seç::<T>(x)`.
Sayı orada da yöntemin kendi tip parametreleriyle eşleşir (T044).
`T: A + B` her iki özelliği ister. `uygula` özellik
ile alıcıyı bağlar. `kendin` alıcıdır: `kendin` değeri, `&kendin` ve
`&değişken kendin` alıcının başvurusunu alır. Başvuru biçiminde
`kendin`in tipi `&S`’dir; kopyası `*kendin` ile alınır. `kendin` yalnız
özellik ve `uygula` yönteminin ilk parametresidir (T002). Sınırdaki
yöntem çağrısı somut tipe göre çözülür.
Çağrının beklenen dönüş tipi tek başına tip argümanını belirleyebilir.
Sınırı olmayan `T` ve çift başvuru üzerinde yöntem çağrısı T007 verir.

<!-- kos cikis=0 -->
```kemgu
özellik Boy { işlev ölç(kendin) -> tam32; }
yapı K { n: tam32; }
uygula Boy için K { işlev ölç(kendin) -> tam32 { ver kendin.n; } }
işlev oku<T: Boy>(x: T) -> tam32 { ver x.ölç(); }
işlev main() -> tam32 {
    değişken k = K { n: 8 };
    yazdir_tam(oku(k));
    ver 0;
}
```
```cikti
8
```

<!-- ret T044 satir=2 -->
```kemgu
işlev al<T>(x: T) -> T { ver x; }
işlev main() -> tam32 { ver al::<tam32, tam8>(3); }
```

<!-- kos cikis=0 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev seç<T>(&kendin, x: T) -> T { ver x; } }
işlev main() -> tam32 {
    değişken s = S { n: 8 };
    yazdir_tam(s.seç::<tam32>(s.n));
    ver 0;
}
```
```cikti
8
```

<!-- ret T044 satir=3 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev seç<T>(&kendin, x: T) -> T { ver x; } }
işlev al(s: S) -> tam32 { ver s.seç::<tam32, tam8>(3); }
```

<!-- ret T002 satir=2 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev topla(x: tam32, kendin) -> tam32 { ver x; } }
```

<a id="cift-alici"></a>

#### Çift başvuruda tanı

Yöntem çağrısı yalnız bir kat başvuruyu kendiliğinden açar.
`rr: &&S` için `rr.oku(1)` ve `rr.oku::<tam32>(1)` T007 verir. Ham
işaretçiye başvuruda (`&*S`) da aynı tanı gelir. Önce `*` ile bir kat
açın.

<!-- kos cikis=0 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev oku<T>(&kendin, x: T) -> tam32 { ver kendin.n; } }
işlev main() -> tam32 {
    değişken s = S { n: 7 };
    değişken r = &s;
    değişken rr = &r;
    yazdir_tam((*rr).oku::<tam32>(1));
    ver 0;
}
```
```cikti
7
```

<!-- ret T007 satir=3 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev oku<T>(&kendin, x: T) -> tam32 { ver kendin.n; } }
işlev al(rr: &&S) -> tam32 { ver rr.oku(1); }
```

<!-- ret T007 satir=3 -->
```kemgu
yapı S { n: tam32; }
uygula S { işlev oku<T>(&kendin, x: T) -> tam32 { ver kendin.n; } }
işlev al(rr: &&S) -> tam32 { ver rr.oku::<tam32>(1); }
```

<a id="tip-parametre-listesi"></a>

#### Tip parametreleri

Boş tip parametresi listesi `<>` P024 verir. Bu kural işlev, yapı,
çeşit, özellik, `uygula` ve yöntem bildirimlerinde geçerlidir.
Parametre yoksa ayraçları kaldırın. Dolu listenin sonunda virgül olabilir.

<!-- kos cikis=0 -->
```kemgu
işlev al<T,>(x: T) -> T { ver x; }
işlev main() -> tam32 { yazdir_tam(al(5)); ver 0; }
```
```cikti
5
```

<!-- ret P024 satir=1 -->
```kemgu
işlev al<>() {}
```

<a id="dt-tip-007"></a>

### DT-TIP-007 Kapalı tipler ve eşleşme

Bir `çeşit` değeri bir varyantı ve varsa yükünü taşır. Bir çeşit en çok
256 varyant bildirir; fazlası T052 ile reddedilir.
`seçimlik<T>` için `değer(x)` veya `hiç`, `sonuç<T,H>` için `tamam(x)`
veya `hata(e)` kullanılır. `eşleş` kolları sırayla dener. Bir ad yükü
bağlar. `_` kalanları kabul eder. Desenler iç içe yazılabilir ve
içteki ad da bağlanır. Bu üç ailede hiçbir kola uymayan bir değer
varsa M001 verilir. Denetim iç desenleri de sayar: `değer(5)` yalnız
5'i karşılar, kalanlar için `değer(n)` ya da `_` gerekir.
`eşleş` sınadığı ifadeyi bir kez hesaplar ve ilk uyan kolu çalıştırır.
Desenin bağladığı ad yalnız o kolda dış adı gölgeler.
Desendeki literal tek başına yazılır; ardından işlem gelemez (P220).
`hiç`, `boş` ve literal deseni sınanan değerin tipine uymalıdır (T001).
Başvuru sınanırsa gösterdiği değer eşleşir, tek başına yazılan ad ise
başvurunun kendisini bağlar. Öteki tiplerde hiçbir kol
tutmayabilir; bu yol da lineerlik ve yarış denetimine katılır.
Desen başvurunun tek katını açar: çift başvuruda ad ve `_` dışındaki
desen T001 alır; `*` ile bir kat açılıp sınanır.

<!-- kos cikis=0 -->
```kemgu
çeşit Durum { Açık(tam32), Kapalı }
işlev bul(d: Durum) -> seçimlik<tam32> {
    eşleş d { Durum::Açık(n) => { ver değer(n); } _ => { ver hiç; } }
}
işlev main() -> tam32 {
    eşleş bul(Durum::Açık(6)) { değer(n) => { yazdir_tam(n); } hiç => { ver 1; } }
    ver 0;
}
```
```cikti
6
```

<!-- ret M001 satir=2 -->
```kemgu
işlev al(x: sonuç<tam32, metin>) -> tam32 {
    eşleş x { tamam(n) => { ver n; } }
}
```

<a id="tamsayi-kolu"></a>

#### Tamsayıda kapsayıcı kol

Tamsayıda `_` veya bir ad kolu zorunludur (M001). Bu kural
işaretli ve işaretsiz tamsayılara, başvuruyla sınanan tamsayıya ve
yük içindeki sayıya da uygulanır. `_` kalan değeri atar, ad onu bağlar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    eşleş 2 { 1 => {} n => { yazdir_tam(n); } }
    ver 0;
}
```
```cikti
2
```

<!-- ret M001 satir=2 -->
```kemgu
işlev main() -> tam32 {
    eşleş 2 { 1 => {} }
    ver 0;
}
```

**Hiçbir kol tutmazsa (G551).** Karakter, metin, kesirli ve mantıksal
değerler için kapsayıcı kol gerekmez. Dört eşleşmede de program
sonraki deyime geçer.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    eşleş 'b' { 'a' => { ver 1; } }
    eşleş "b" { "a" => { ver 2; } }
    eşleş 2.5 { 1.5 => { ver 3; } }
    eşleş yanlış { doğru => { ver 4; } }
    yazdir_tam(5);
    ver 0;
}
```
```cikti
5
```

<a id="desen-sabiti"></a>

#### Desende ad ve değer

Görünür bir sabitin yalın adı desende T024 verir. Bu kural içe
aktarılan sabitler ve `değer(A)` gibi yük desenleri için de geçerlidir.
Bir sayıyı sınamak için değerini yazın. Yerel bir bağın örttüğü ad
ve yapı deseninde alan adı kullanılabilir.

<!-- kos cikis=0 -->
```kemgu
sabit A: tam32 = 1;
işlev main() -> tam32 {
    eşleş 2 { 1 => {} n => { yazdir_tam(n); } }
    ver 0;
}
```
```cikti
2
```

<!-- ret T024 satir=3 -->
```kemgu
sabit A: tam32 = 1;
işlev main() -> tam32 {
    eşleş 2 { A => {} _ => {} }
    ver 0;
}
```

**Küresel değişken ve işlev (G552).** Bu adlar desende yeni bir bağ
kurar. Aşağıdaki kollar her sayıyı kabul eder. `G` küresel değeri
okumaz, `al` işlevi çağırmaz.

<!-- kos cikis=0 -->
```kemgu
küresel değişken G: tam32 = 1;
işlev al() -> tam32 { ver 1; }
işlev main() -> tam32 {
    eşleş 2 { G => { yazdir_tam(G); } }
    eşleş 3 { al => { yazdir_tam(al); } }
    ver 0;
}
```
```cikti
2
3
```

<a id="kurucu-yolu"></a>

#### Yerleşik kurucular

Desende `hiç`, `değer`, `tamam` veya `hata` ardından `::` gelemez (P212).
Bir varyantı seçmek için çeşit adını kullanın.

<!-- kos cikis=0 -->
```kemgu
çeşit C { V }
işlev main() -> tam32 {
    eşleş C::V { C::V => { yazdir_tam(1); } }
    ver 0;
}
```
```cikti
1
```

<!-- ret P212 satir=3 -->
```kemgu
çeşit C { V }
işlev main() -> tam32 {
    eşleş C::V { hiç::V => {} _ => {} }
    ver 0;
}
```

<a id="yuk-tipi"></a>

#### Yükün tipi bilinmiyorsa

`tamam(42)` başarı tipini verir. Hata kolunda `e + 1` hesaplanacaksa
hata tipi de bilinmelidir. Bağlam bunu vermiyorsa T014 gelir.
`eşleş` öncesinde `değişken r: sonuç<tam32, tam32> = tamam(42);` yazın.
`hata(_)` ile kullanılmadan bırakılan yük için bu bilgi gerekmez.
`&hiç` için de başvurunun tipini belirtin. Örneğin
`değişken p: &seçimlik<tam32> = &hiç;` yeterlidir.

<a id="dt-tip-008"></a>

### DT-TIP-008 Vektörler

Bir `vektör<T,N>` eş tipte N şerit taşır. T tamsayı, kayan
nokta ya da mantıksal olabilir. N yalnız 2, 4, 8, 16, 32 veya 64 olur.
Doldurma aynı değeri tüm şeritlere yayar. Şeritler sıfırdan sayılır.
Başka bir T, `sabitsüre<tam32>` de içinde olmak üzere, V001 alır. Bir tip
parametresini şerit tipi yapan generic işlev, yapı ya da çeşit için de kural
aynıdır: T'yi böyle bir tiple bağlayan çağrı ya da tip V001'dir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 4> = vektor_doldur(3);
    yazdir_tam(vektor_eleman(v, 1));
    ver 0;
}
```
```cikti
3
```

<!-- ret V002 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 3> = vektor_doldur(3);
    ver 0;
}
```

<!-- ret V001 satir=4 -->
```kemgu
işlev yay<T>(x: T) -> vektör<T, 4> { ver vektor_doldur(x); }
işlev main() -> tam32 {
    değişken a = yay(3);
    değişken b = yay("a");
    ver 0;
}
```

Vektör dizi değildir. `v[i]` okumak, yazmak ya da adresini almak T008,
`v.alan` T007, `için x: v` T027 alır. Şerit `vektor_eleman(v, i)` ile okunur,
`vektor_eleman_yerlestir(v, i, x)` ile değiştirilmiş kopya elde edilir.

<!-- ret T008 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 4> = vektor_doldur(3);
    ver v[0];
}
```

`vektor_yukle(d, i)`, `Dizi<T>` türünden `d`nin `i`den başlayan ardışık N
elemanını bir vektöre okur. `vektor_sakla(d, i, v)` aynı yere yazar; dizi
yazılabilir olmalıdır ve boyu değişmez. Dizi elemanı ile şerit tipi aynıdır,
dönüşüm yapılmaz. `i` bir tam32'dir. `i` negatifse ya da `i + N` dizi boyunu
aşarsa program panikler; kısmi okuma ve yazma yoktur.
`vektor_eleman_yerlestir(v, i, s)`, `v`nin `i`. şeridi `s` olan kopyasını
verir; `v` değişmez. Şeridin dışında indis paniktir.

`vektor_yukle` N'yi bağlamdan alır: hedefin tipi `vektör<T, N>` olarak bilinen
bildirim, atama, argüman, alan, dizi elemanı, yapıcı yükü ya da `ver`. Bağlam
yoksa V011 verilir. İndis `sabitsüre<T>` olamaz (CT002).
Tamsayı vektörlerinde `+` karşılıklı şeritleri toplar.
`vektor_topla` sonucu şeridin genişliğinde sarar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3, 4, 5, 6];
    değişken v: vektör<tam32, 4> = vektor_yukle(d, 2);
    v = vektor_eleman_yerlestir(v, 0, 10);
    vektor_sakla(d, 0, v);
    yazdir_tam(vektor_topla(v));
    yazdir_tam(d[0]);
    ver 0;
}
```
```cikti
25
10
```

<!-- ret V011 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3, 4];
    değişken v = vektor_yukle(d, 0);
    ver 0;
}
```

<!-- ret T001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3, 4];
    değişken v: vektör<tam64, 4> = vektor_yukle(d, 0);
    ver 0;
}
```

Şerit seçimi, tablo ve maske işlemleri için aşağıdaki yedi ad, aynı
kapsamda bir kullanıcı tanımı yoksa yerleşik çağrı olarak çözülür.
Gizli bir argüman bu işlemlere doğrudan verilemez (CT003).

- `vektor_alt(v)` ilk N/2 şeridi, `vektor_ust(v)` son N/2 şeridi verir.
  N en az 4 olmalıdır. `vektor_birlestir(a, b)` aynı tipteki iki
  vektörün şeritlerini önce a, sonra b sırasıyla bir araya getirir.
  Sonucun şerit sayısı en çok 64 olabilir.
- `vektor_karistir(v, i0, …)` için N tamsayı literali gerekir. Her biri
  0 ile N−1 arasındadır ve tekrarlanabilir. Dizin değişkense, eksikse
  veya aralık dışındaysa çağrı reddedilir (V020).
- `vektor_tablo(t, d)` iki `vektör<dtam8, 16>` alır. Her çıktı şeridi,
  d'nin o şeridindeki dizinle t'den seçilir. 16…255 arası dizinlerde
  sonuç sıfırdır. x86_64 üzerinde bu işlem SSSE3 gerektirir.
- `vektor_maske(m)` mantıksal vektörü `dtam64` olarak döndürür.
  Şerit i doğruysa i numaralı bit 1 olur. Kalan bitler sıfırdır.
  `vektor_bit_say(m)` doğru şerit sayısını `tam32` olarak verir.
  Mevcut `vektor_veya_azalt(m)` en az bir doğru şerit olup olmadığını,
  `vektor_ve_azalt(m)` bütün şeritlerin doğru olup olmadığını bildirir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken v: vektör<tam32, 4> = vektor_doldur(1);
    değişken a = vektor_eleman_yerlestir(v, 2, 7);
    değişken y = vektor_birlestir(vektor_ust(a), vektor_alt(a));
    değişken k = y olarak vektör<dtam8, 4>;
    yazdir_tam(vektor_eleman(k, 0) olarak tam32);
    değişken b = vektor_karistir(a, 2, 0, 2, 1);
    değişken m = vektor_esit(v, b);
    yazdir_tam(vektor_maske(m) olarak tam32);
    yazdir_tam(vektor_bit_say(m));
    eğer vektor_ve_azalt(m) veya (vektor_veya_azalt(m) == yanlış) { ver 1; }
    ver 0;
}
```
```cikti
7
10
2
```

<!-- ret V020 satir=2 -->
```kemgu
işlev sec(a: vektör<tam32, 2>, i: tam32) -> vektör<tam32, 2> {
    ver vektor_karistir(a, i, 0);
}
```

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken t: vektör<dtam8, 16> = vektor_doldur(9);
    değişken d: vektör<dtam8, 16> = vektor_doldur(16);
    d = vektor_eleman_yerlestir(d, 1, 15);
    değişken v = vektor_tablo(t, d);
    yazdir_tam(vektor_eleman(v, 0) olarak tam32);
    yazdir_tam(vektor_eleman(v, 1) olarak tam32);
    ver 0;
}
```
```cikti
0
9
```

<!-- ret CT003 satir=2 -->
```kemgu
işlev dene(a: sabitsüre<vektör<mantıksal, 4>>) -> dtam64 {
    ver vektor_maske(a);
}
```

<!-- kos cikis=0 -->
```kemgu
işlev vektor_alt(x: tam32) -> tam32 { ver x + 1; }
işlev main() -> tam32 {
    yazdir_tam(vektor_alt(41));
    ver 0;
}
```
```cikti
42
```

<!-- ret V002 satir=2 -->
```kemgu
işlev dene(a: vektör<tam32, 2>) {
    değişken v = vektor_alt(a);
}
```

<!-- ret V002 satir=2 -->
```kemgu
işlev dene(a: vektör<tam32, 64>) {
    değişken v = vektor_birlestir(a, a);
}
```

<a id="dt-tip-009"></a>

### DT-TIP-009 Tip eşitliği

Aynı genişlikteki işaretli ve işaretsiz tipler farklıdır. İki somut yapı tipinde
ad ve tip argümanları karşılaştırılır. Dizide öğe, başvuruda hedef ve
değişebilirlik, işlevde parametre sırası ve dönüş tipi eşleşir. Sarıcı
tipler iç tiplerine, vektör ayrıca şerit sayısına bakar. Tip parametresi
somutlaşana kadar bazı karşılaştırmalar ertelenir.

<!-- kos cikis=0 -->
```kemgu
işlev arti(n: tam32) -> tam32 { ver n + 1; }
işlev main() -> tam32 {
    değişken f: işlev(tam32) -> tam32 = arti;
    yazdir_tam(f(3));
    ver 0;
}
```
```cikti
4
```

<!-- ret T001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken x: tam32 = 2;
    değişken y: dtam32 = x;
    ver 0;
}
```

<a id="dt-tip-010"></a>

### DT-TIP-010 Özellik sınırı

Bir özellik sınırı, yalnız aynı adlı bir yöntem bulunmasıyla
sağlanmaz. Somut tip için ilgili `uygula` kaydı gerekir. Eksik kayıt
T030, bilinmeyen özellik T031 verir. Sınır her kullanımda sorulur: işlev
ve metot çağrısı, yapı tipi, yapı literali ve generic gövde içindeki çağrı.

`uygula P için S`, `P`nin her yöntemini aynı alıcı, parametre ve dönüş
tipiyle tanımlar; eksik, fazla ya da farklı yöntem T049’dur (özellikte
olmayan yöntem `uygula S` içinde tanımlanır). Yöntem, özelliğin
istemediği bir tip sınırı ekleyemez (T049); istenen sınırı
yazmayabilir. Özellikte gövdesi
yazılmış yöntem varsayılandır, `uygula` içinde yazılmayınca o koşar. Bir
tipte aynı adlı iki yöntem T024’tür. `K<tam64>` ile `K<metin>` ayrı
tiplerdir: ikisinin `uygula` bloğu aynı adlı yöntem tanımlayabilir, çağrı
alıcının tipine göre seçilir. `K<tam64>` için tanımlanan yöntem başka
`K<..>` değerinde çağrılamaz (T009). `uygula<T> K<T>` bütün `K<..>`
tiplerini kapsar; ondaki bir adı `uygula K<tam64>` yeniden tanımlayamaz (T024).
Varsayılan gövde aynı özelliğin diğer yöntemlerini `kendin` üzerinden çağırabilir.
`&S` üzerinden değer alan bir `kendin` yöntemi çağrılırsa alıcı kopyalanır.
`kendin` değerini tüketmeyen varsayılan gövdeyi lineer yapı devralamaz (L001).

<!-- kos cikis=0 -->
```kemgu
yapı K<T> { v: T; }
uygula K<tam64> { işlev boy(&kendin) -> tam32 { ver 8; } }
uygula K<metin> { işlev boy(&kendin) -> tam32 { ver metin_uzunluk(kendin.v); } }
işlev main() -> tam32 {
    değişken a: K<tam64> = K { v: 10 };
    değişken b = K { v: "xy" };
    yazdir_tam(a.boy());
    yazdir_tam(b.boy());
    ver 0;
}
```
```cikti
8
2
```

<!-- ret T024 satir=3 -->
```kemgu
yapı K<T> { v: T; }
uygula<T> K<T> { işlev boy(&kendin) -> tam32 { ver 1; } }
uygula K<tam64> { işlev boy(&kendin) -> tam32 { ver 8; } }
```

<!-- kos cikis=0 -->
```kemgu
özellik Boy {}
yapı K { n: tam32; }
uygula Boy için K {}
işlev aynı<T: Boy>(a: T) -> T { ver a; }
işlev main() -> tam32 {
    değişken k: K = K { n: 8 };
    yazdir_tam(aynı(k).n);
    ver 0;
}
```
```cikti
8
```

<!-- ret T030 satir=4 -->
```kemgu
özellik Boy {}
yapı K { n: tam32; }
yapı Kap<T: Boy> { iç: T; }
işlev oku(k: Kap<K>) {}
```

<!-- ret T049 satir=4 -->
```kemgu
özellik Q { işlev q(&kendin) -> tam32; }
özellik P { işlev al<U>(&kendin, x: U) -> tam32; }
yapı S { n: tam32; }
uygula P için S { işlev al<U: Q>(&kendin, x: U) -> tam32 { ver x.q(); } }
```

<!-- kos cikis=0 -->
```kemgu
özellik Q { işlev q(&kendin) -> tam32; }
özellik P { işlev al<U: Q>(&kendin, x: U) -> tam32; }
yapı S { n: tam32; }
uygula Q için S { işlev q(&kendin) -> tam32 { ver kendin.n; } }
uygula P için S { işlev al<U>(&kendin, x: U) -> tam32 { ver 4; } }
işlev main() -> tam32 {
    değişken s = S { n: 1 };
    yazdir_tam(s.al(S { n: 2 }));
    ver 0;
}
```
```cikti
4
```

<a id="dt-tip-011"></a>

### DT-TIP-011 Varyant yükü

Varyant adından sonra yükler bildirim sırasıyla gelir.
Çağrıdaki öğe sayısı ve tipleri bildirimi karşılar. Yük taşımayan
varyant tek başına kullanılabilir.

<!-- kos cikis=0 -->
```kemgu
çeşit Yön { Dur, Git(tam32) }
işlev main() -> tam32 {
    değişken y: Yön = Yön::Git(4);
    eşleş y { Yön::Git(n) => { yazdir_tam(n); } Yön::Dur => { ver 1; } }
    ver 0;
}
```
```cikti
4
```

<!-- ret M004 satir=3 -->
```kemgu
çeşit Yön { Dur, Git(tam32) }
işlev main() -> tam32 {
    değişken y: Yön = Yön::Git("dört");
    ver 0;
}
```

<!-- ret M003 satir=3 -->
```kemgu
çeşit Yön { Dur, Git(tam32) }
işlev main() -> tam32 {
    değişken y: Yön = Yön::Git;
    ver 0;
}
```

Desen de yük sayısına uyar: `değer`, `tamam` ve `hata` parantez içinde
tek ad alır (M003). Bir çeşitte aynı varyant, bir yapıda ya da yapı
literalinde aynı alan, bir desende aynı ad iki kez yazılamaz (T024).
Lineer yük taşıyan varyant deseni yükünü bir ada bağlar (L001).

<!-- ret M003 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken s: seçimlik<tam32> = değer(1);
    eşleş s { değer(a, b) => { ver a; } hiç => { ver 0; } }
}
```

<!-- ret T024 satir=3 -->
```kemgu
yapı Nokta { x: tam32; }
işlev main() -> tam32 {
    değişken n = Nokta { x: 1, x: 2 };
    ver n.x;
}
```

<a id="varyant-virgulu"></a>

#### Varyantları ayırma

İki varyant arasında virgül zorunludur (P353). Satır sonu virgülün
yerini tutmaz. Son varyantın ardından virgül konabilir.

<!-- kos cikis=0 -->
```kemgu
çeşit C { A, B(tam32), }
işlev main() -> tam32 {
    eşleş C::B(7) { C::A => {} C::B(n) => { yazdir_tam(n); } }
    ver 0;
}
```
```cikti
7
```

<!-- ret P353 satir=1 -->
```kemgu
çeşit C { A B }
```

<a id="dt-tip-012"></a>

### DT-TIP-012 Özyineli tipler

Yapı ya da çeşit kendini `Dizi<T>`, `&T`, `*T`, işlev tipi ya da kanal
üzerinden içerebilir; değerin boyu sonludur. Kendini doğrudan, başka bir
yapının alanında, varyant yükünde, `seçimlik` ya da `sonuç` içinde
taşıyan tipin boyu sonsuzdur ve reddedilir (T050). Generic tipte
argüman ancak alanlarda değer olarak geçiyorsa taşınmış sayılır.

<!-- kos cikis=0 -->
```kemgu
çeşit Ifade { Sayi(tam32), Topla(Dizi<Ifade>) }
işlev hesapla(e: Ifade) -> tam32 {
    eşleş e {
        Ifade::Sayi(n) => { ver n; }
        Ifade::Topla(d) => {
            değişken t = 0;
            için x: d { t = t + hesapla(x); }
            ver t;
        }
    }
}
işlev main() -> tam32 {
    yazdir_tam(hesapla(Ifade::Topla([Ifade::Sayi(2), Ifade::Topla([Ifade::Sayi(3)])])));
    ver 0;
}
```
```cikti
5
```

<!-- ret T050 satir=1 -->
```kemgu
yapı Dugum { n: tam32; sonraki: seçimlik<Dugum>; }
işlev main() -> tam32 { ver 0; }
```

<a id="buyuyen-tip"></a>

#### Her adımda büyüyen tip

Boyun sonlu olması tek başına yetmez. `K<T>` yalnız `Dizi<T>` taşısın.
`A<T>` içinde `K<A<T>>` alanı aynı tipe geri döner.
`K<A<seçimlik<T>>>` alanı ise her adımda bir `seçimlik` daha ekler.
Sonsuz sayıda farklı tip gerektiren bu tanım T050 ile reddedilir.

<a id="dt-tip-013"></a>

### DT-TIP-013 Eşitlik ve generic işlem

`==` ve `!=` sayı, `karakter`, `mantıksal` ve hiçbir varyantı yük
taşımayan çeşit değerini, `metin`in ise içeriğini karşılaştırır. `&T` ve
`*T` adres karşılaştırır. Yapı, yüklü çeşit, `seçimlik`, `sonuç`,
`Dizi`, vektör, işlev, görev, kanal, `yetki` ve `tekkez` değerinde
eşitlik yoktur (T053): alanlar tek tek, öğeler döngüde karşılaştırılır,
varyant `eşleş` ile ayrılır, vektörde `vektor_esit` kullanılır, `tekkez`
değer önce `kullan` ile açılır.

Generic gövdedeki işlem, tip parametresinin bağlandığı tiple çağrı
yerinde sorulur. Gövde `T` değerlerini `==` ile karşılaştırıyorsa `T`
eşitliği olan bir tip (T053), sayı işleminde kullanıyorsa sayı olur
(T003). İleti işlevi ve tipi anar. Gövdedeki tamsayı literali `T`nin
tipini alır; kesirli literal `T`nin kesirli olmasını ister (T001).

<!-- kos cikis=0 -->
```kemgu
işlev icerir<T>(d: Dizi<T>, x: T) -> mantıksal {
    için e: d { eğer e == x { ver doğru; } }
    ver yanlış;
}
işlev yarisi<T>(x: T) -> T { ver x / 2; }
çeşit Renk { Kirmizi, Mavi }
işlev main() -> tam32 {
    eğer icerir(["bir", "iki"], "iki") { yazdir_tam(1); }
    eğer icerir([Renk::Mavi], Renk::Mavi) { yazdir_tam(2); }
    yazdir_tam(yarisi(5));
    yazdir_tam((yarisi(5.0) * 10.0) olarak tam32);
    ver 0;
}
```
```cikti
1
2
2
25
```

<!-- ret T053 satir=4 -->
```kemgu
yapı K { n: tam32; }
işlev main() -> tam32 {
    değişken k = K { n: 8 };
    eğer k == k { ver 1; }
    ver 0;
}
```

<!-- ret T053 satir=5 -->
```kemgu
çeşit Olay { Dur, Git(tam32) }
işlev ilk_mi<T>(d: Dizi<T>, x: T) -> mantıksal { ver d[0] == x; }
işlev main() -> tam32 {
    değişken d: Dizi<Olay> = [Olay::Dur];
    eğer ilk_mi(d, Olay::Dur) { ver 1; }
    ver 0;
}
```

<!-- ret T003 satir=2 -->
```kemgu
işlev yarisi<T>(x: T) -> T { ver x / 2; }
işlev main() -> tam32 { yazdir_metin(yarisi("a")); ver 0; }
```

<a id="alan-ve-islem"></a>

#### Alan erişimi ve sayı işlemi

Sınırı olmayan `T` için `x.n = 3` ve `x.n + 1` geçersizdir (T007).
Çağrıda verilen yapının `n` alanı olması bunu değiştirmez.
Alan için somut yapı tipini yazın. Doğrudan `x + x` işleminin
geçerliliği ise çağrıda belirlenir. `tam32` kabul edilir,
yapı tipi T003 alır.

`karakter` değerlerinde `==` ve `!=` kullanılabilir.
`'a' < 'b'` bir sayı karşılaştırması istediğinden T003 alır.

## Adlar ve modüller

<a id="dt-mod-001"></a>

### DT-MOD-001 Ad çözümü ve gölgeleme

Önce en iç kapsam aranır. Aynı blokta iki yerel bildirim
çakışır. İç blok dış adı gölgeleyebilir; işlev gövdesi parametrelere göre
iç bloktur (`değişken x = x + 1;`). İşlev çağrısı daha sonra
tanımlanan işlevi de bulur. Bir dosya modülü, çağıranın özel adlarını
miras almaz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 1;
    { değişken n = 4; göster(n); }
    göster(n);
    ver 0;
}
işlev göster(n: tam32) { yazdir_tam(n); }
```
```cikti
4
1
```

<!-- ret T024 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken x = 1;
    değişken x = 2;
    ver 0;
}
```

<a id="dt-mod-002"></a>

### DT-MOD-002 Modül yolları ve görünürlük

Yol parçalarını `::` ayırır. `kullan` dosya modülünü yükler.
`olarak` takma ad verir. `::{a,b}` seçili adları, `::*` açık üyeleri
getirir. Belirsiz adı modül yoluyla belirtmek gerekir. Dosya üyeleri
varsayılan olarak özeldir. `genel` üyeyi açar. `özellik` her zaman
açıktır. `genel kullan` yeniden yayımlar; `::*` bunları da getirir.
`genel` yazılmayan yapı alanı modülünün dışında okunamaz, yazılamaz,
yapı literalinde verilemez (T045); yapının `opak` olması gerekmez.
`dışa` üst öğe sarmalayıcısıdır.

Yol önce içe aktaran dosyanın dizininde, sonra çalışma dizininde, en son
`kütüphane/` altında aranır. Modülün kimliği dosyasıdır: aynı dosyaya
hangi yolla gidilirse gidilsin tek modül yüklenir; işlevleri, küresel
değişkenleri ve tipleri tektir. Aynı yazılı yol programın iki yerinde
içeriği farklı iki dosyaya çözülürse ya da iki dosya aynı modül adına
varırsa T046 verilir. `main` tanımlayan giriş dosyasını kendi modülü içe
aktaramaz (T051): dosya hem program hem modül olarak iki kez yüklenirdi.

Gizlilik sınırı dosyadır. Bir dosyanın iç modülündeki `genel` olmayan
üye aynı dosyada açık, başka dosyada kapalıdır (T041). Özel tipin adı
da dışarıda yazılamaz: ne `m::K`, ne `K`, ne `m::K { .. }`. Açık bir
işlevin döndürdüğü özel tipli değer adı yazılmadan tutulabilir, açık
işlevlere verilebilir, `genel` alanları okunabilir.

Desende varyant `Çeşit::Varyant` ya da `modül::Çeşit::Varyant` diye
anılır; modül yerine takma ad ve iç modül yolu da yazılabilir. Yolun
modülü yoksa T016, üyesi yoksa T002, çeşidi özelse T041 verilir. Yol
sınanan değerin çeşidini göstermelidir (T001). Yapı deseni de yolla
yazılır: `modül::Yapı { alan }`.

Ayrı modüllerdeki aynı adlı yapı, çeşit ve özellikler ayrı tiplerdir.
`kullan` adı yazıldığı dosya ya da modül gövdesinde geçerlidir; aynı
yerde bir adı iki ayrı modüle bağlamak T024’tür. İç modülde yazılan
`kullan` da dosyayı yükler; getirdiği ad o modülün gövdesinde ve onun iç
modüllerinde görünür, dışarıda görünmez (T002, T016). Düz `kullan` iç
modüle üye katmaz: `ic::ad` yolunu yalnız `genel kullan` açar.
`kullan m::*` ile gelen işlev aynı adlı yerel işlevle çakışır (T024).
Giriş dosyası dışındaki iki modül birbirini içe aktarabilir.
İç modül, başka modüllerin yüklediği aynı adlı dosya modülünden
ayrıdır: `m::ad` iç modülün üyesidir.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir olarak sıra;
işlev main() -> tam32 {
    yazdir_tam(sıra::en_kucuk_uc(8, 3, 7));
    ver 0;
}
```
```cikti
3
```

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::json olarak j;
işlev main() -> tam32 {
    eşleş j::JsonDeger::Sayi(12) {
        j::JsonDeger::Sayi(n) => { yazdir_tam(n olarak tam32); }
        _ => { ver 1; }
    }
    ver 0;
}
```
```cikti
12
```

<!-- ret T040 satir=1 -->
```kemgu
kullan tanimsiz_dil_modulu;
işlev main() -> tam32 { ver 0; }
```

<!-- kos cikis=0 -->
```kemgu
modül ölçü {
    kullan stdlib::temel::karsilastir::{en_buyuk_uc};
    genel işlev tepe() -> tam32 { ver en_buyuk_uc(4, 9, 6); }
}
işlev main() -> tam32 { yazdir_tam(ölçü::tepe()); ver 0; }
```
```cikti
9
```

<!-- ret T002 satir=2 -->
```kemgu
modül ölçü { kullan stdlib::temel::karsilastir::{en_buyuk_uc}; }
işlev main() -> tam32 { ver en_buyuk_uc(4, 9, 6); }
```

<a id="dt-mod-003"></a>

### DT-MOD-003 Dosya sınırında erişim

Seçili alımda ad doğrudan çağrılabilir. Modülün kendi içinde
kullanılan özel işlev, nitelikli çağrıda da dışarıya kapalıdır.
`genel kullan` için seçili liste veya yıldız gerekir.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::{en_buyuk_uc};
işlev main() -> tam32 { yazdir_tam(en_buyuk_uc(1, 9, 3)); ver 0; }
```
```cikti
9
```

<!-- ret T041 satir=4 -->
```kemgu
kullan stdlib::temel::karsilastir olarak s;
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1];
    ver s::dizi_uzunluk(d);
}
```

## Bellek ve değerler

<a id="dt-bel-001"></a>

### DT-BEL-001 Değer, başvuru ve bölge

Skaler argüman değeri kopyalar. `&T` okuma, `&değişken T`
değiştirme için aynı yere başvurur. `&Dizi<T>` ve `&d` üzerinden
`dizi_ekle`, `dizi_yaz` ve `dizi_kapasite_ayarla` da yazmadır (T022). `*` başvuruyu açar.
`&değişken T` ile yapının alanına `r.alan = v`, diziye `dizi_yaz` ve
`dizi_ekle` ile yazılır. Gösterilen yerin tamamını değiştiren `*r = v`
`güvensiz` blok ister (T022). Dinamik dizi
başlığını geçirmek elemanların derin kopyasını oluşturmaz. Bölge,
birlikte bırakılan tahsisleri toplar. İşlevden kaçan değerin verisi
yaşamalıdır. Yerel hücrenin ve geçici değerin adresi döndürülemez.
`&x`, `&x.alan`, `&*p` ve ham işaretçide `&q[i]` yerin kendisini gösterir.
Dizide `&d[i]` öğenin o anki değerinin kopyasını gösterir; dizi sonra
değişir ya da büyürse başvuru eski değeri okur. `&d[i].alan` ve `&f().alan`
da kopyadır. Kopya geçici değerdir: alındığı blokla birlikte ölür, adresi
bloğun dışına çıkamaz (G006). `&değişken d[i]` yoktur (T022); öğeyi
değiştirmek için `d[i] = v` yazılır.
Kapanış, kendi parametresinden gelen başvuruyu, bir yapının, varyantın
ya da dizinin içinde gelse de, dışarıdaki bir kaba koyamaz (G006). Bölge ataması ve
gerektiğinde verinin üst bölgeye taşınması derleyiciye aittir.
`bölge` ayrılmış bir sözcüktür.
Lineer olmayan bir yapı atamada ve değer olarak geçirildiğinde kopyalanır.
`Dizi<T>` parametresine eklenen öğeyi çağıran da görür.
`r[i]` ile `&Dizi<T>` üzerinden okunabilir, yazmak için `&değişken Dizi<T>` gerekir.
Dönen başvuru, gösterebileceği yerlerin en kısa ömrünü aşamaz (G006).
Lineer olmayan çeşit, `seçimlik` ve `sonuç` değerlerinde yapı yükü kopyalanır.
Dinamik dizi atamada, yapı alanında ve bu yüklerde öğeleri ve boyu paylaşır.
Bir metin değişkenine yeni değer atamak eski metni değiştirmez.
Kapanışın döndürdüğü kaba konan başvuru, kapanışın yakaladığı kaba konmuş sayılır (G006).
Kapanışının `T` taşıyan parametresini dışarıdaki kaba koyan işlevde `T`ye başvuru ya da kapanış bağlayan çağrı G006 alır.

<!-- kos cikis=0 -->
```kemgu
işlev ekle(d: &değişken Dizi<tam32>, x: tam32) { dizi_ekle(d, x); }
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [3];
    ekle(&değişken d, 6);
    yazdir_tam(dizi_al(d, 1));
    ver 0;
}
```
```cikti
6
```

<!-- kos cikis=0 -->
```kemgu
yapı Sayac { n: tam32; }
işlev artir(s: &değişken Sayac) { s.n = s.n + 1; }
işlev koy(r: &değişken tam32) { güvensiz { *r = 9; } }
işlev main() -> tam32 {
    değişken s = Sayac { n: 3 };
    değişken x = 1;
    artir(&değişken s);
    koy(&değişken x);
    yazdir_tam(s.n + x);
    ver 0;
}
```
```cikti
13
```

<!-- ret T022 satir=1 -->
```kemgu
işlev koy(r: &değişken tam32) { *r = 9; }
```

<!-- ret G006 satir=3 -->
```kemgu
işlev yerel() -> &tam32 {
    değişken n = 3;
    ver &n;
}
```

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [3];
    değişken p = &d[0];
    d[0] = 6;
    yazdir_tam(*p);
    ver 0;
}
```
```cikti
3
```

<!-- ret G006 satir=2 -->
```kemgu
işlev ilk(d: Dizi<tam32>) -> &tam32 {
    ver &d[0];
}
```

<a id="cift-basvuru"></a>

#### Aynı çağrıda aynı yere iki başvuru

Aynı çağrıda aynı yere iki başvuru vermek, en az biri `&değişken` ise
T054 üretir. `&x`, `&değişken x`, başvuru tipindeki bağın kendisi ve
yöntemin alıcısı başvuru sayılır. Bir `Dizi` değeri, aynı dizinin
`&değişken` başvurusuyla çakışır. Bu denetim aynı adı, aynı alan yolunu
ve bir yolun diğerinin başlangıcı olduğu durumu kapsar. Örneğin `k` ile
`k.a` çakışır. Ayrı alanlar kullanılabilir. Dizi öğesine doğrudan
`&değişken d[i]` zaten T022 verir.

<!-- kos cikis=0 -->
```kemgu
yapı K { a: tam32; b: tam32; }
işlev yaz(a: &değişken tam32, b: &değişken tam32) {
    yazdir_tam(*a + *b);
}
işlev main() -> tam32 {
    değişken k = K { a: 2, b: 3 };
    yaz(&değişken k.a, &değişken k.b);
    ver 0;
}
```
```cikti
5
```

<!-- ret T054 satir=4 -->
```kemgu
işlev yaz(a: &değişken tam32, b: &değişken tam32) {}
işlev main() -> tam32 {
    değişken x = 1;
    yaz(&değişken x, &değişken x);
    ver 0;
}
```

<!-- ret T054 satir=4 -->
```kemgu
yapı K { a: tam32; }
işlev f(a: &K, b: &değişken K) { b.a = a.a; }
işlev main() -> tam32 {
    değişken k = K { a: 1 }; f(&k, &değişken k);
    ver 0;
}
```

**Denetimin sınırı (G600).** Denetim adlara bakar. Önceden alınmış bir
başvuru başka adla verilirse aynı yer iki kez geçebilir. Bu çağrılarda
birinden yazılan değer diğerinden okunabilir. Başvuru dizisinde
`yaz(d[i], d[j])` çağrısında da derleyici indisleri karşılaştırmaz.

<!-- kos cikis=0 -->
```kemgu
yapı K { a: tam32; }
işlev f(a: &K, b: &değişken K) { b.a = 2; yazdir_tam(a.a); }
uygula K {
    işlev m(&değişken kendin, b: &değişken K) {
        b.a = 3;
        yazdir_tam(kendin.a);
    }
}
işlev main() -> tam32 {
    değişken k = K { a: 1 };
    değişken u = &k;
    f(u, &değişken k);
    değişken p = &değişken k;
    k.m(p);
    yazdir_tam(k.a);
    ver 0;
}
```
```cikti
2
3
3
```

<a id="saklama-olasiligi"></a>

#### Alıcı yerel adresi saklayabiliyorsa

Özellik sınırı üzerinden çağrılan yönteme yerel bir adres verilirse
denetim alıcının tipini de hesaba katar. Örneğin alıcıda
`Dizi<&tam32>` alanı varsa yöntem yalnız `*x` okusa bile G006 gelebilir.
[Aynı çağrı](../../tests/kural169/ornek/temkin.kem) alan
`Dizi<tam32>` olduğunda geçer.

<a id="dt-bel-002"></a>

### DT-BEL-002 Tek kullanımlık değerler

Bir lineer bağlama her çıkış yolunda bir kez tüketilir.
`kullan` iç değeri alır. `imha` değeri bırakır. Taşıma eski adı
geçersiz kılar; eski adın alanı okunamaz, metodu çağrılamaz (L002).
Ada bağlanmayan lineer değerin yalnız bir parçasını okumak onu düşürür
(L001). Dış bağlama döngü içinde tüketilemez. `yapı tekkez`
yapının kendisini lineer yapar.
Lineer öğe diziye konamaz. Lineer alan için `yapı tekkez` gerekir.
Lineer yük taşıyan `seçimlik` ve çeşit de lineerdir.
Yalnız `ve` ya da `veya` işleminin sağında tüketilen değer L005 verir.
Lineer değer tüketen kapanış da lineerdir, düz `işlev` tipine verilemez (LC001).
Lineer değer sıradan bir tip parametresine verilemez (LR002).
Lineer alanı okuyup sonucunu atmak L001 verir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Bileti yalnız bir yol kullanabilir.
    değişken b: tekkez<tam32> = tekkez_olustur(5);
    yazdir_tam(kullan(b));
    ver 0;
}
```
```cikti
5
```

<!-- ret L002 satir=5 -->
```kemgu
işlev main() -> tam32 {
    // İkinci tüketimin reddini sınar.
    değişken b: tekkez<tam32> = tekkez_olustur(5);
    imha(b);
    imha(b);
    ver 0;
}
```

<a id="yapi-tuketimi"></a>

#### Alanı kullandıktan sonra

`kullan(paket.r)` lineer alanı tüketir. Yapının kendisi hâlâ
`paket` adına bağlıdır. Bütün yapıyı da tüketin. Örneğin
`imha(paket);` çağrısını atlamak L001 verir.

L001 iletisi tüketilmeyen bağın adını belirtir. Alan tüketildiyse
iletide bunun yapıyı tüketmeye yetmediği de yazılır.

<!-- kos cikis=0 -->
```kemgu
// Tek kullanımlık alanı taşıyan yapı ayrıca tüketilir.
yapı tekkez K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    değişken paket = K { r: tekkez_olustur(5) };
    yazdir_tam(kullan(paket.r));
    imha(paket);
    ver 0;
}
```
```cikti
5
```

<!-- ret L001 satir=4 -->
```kemgu
// Alanı tüketip taşıyıcıyı bırakmayan yolu sınar.
yapı tekkez K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    değişken paket = K { r: tekkez_olustur(5) };
    kullan(paket.r);
    ver 0;
}
```

<a id="dt-bel-003"></a>

### DT-BEL-003 Yetki ve bölge tahsisi

Yetki kaynak türünü taşır ve lineerdir. Kaynak numarası sabittir.
1 Dosya, 2 Soket, 3 Bellek, 4 Donanim, 5 OTP_Anahtar ve 6 MMIO
kaynağını gösterir. İkinci argüman izin bitlerini taşır. Ödünç alınan yetki
kaçamaz veya tüketilemez. `delege(y, izin)` alt yetki verir; alt yetki
üstünde olmayan izni taşımaz. İki izin de sabitse aşan bit CP004 ile
reddedilir, değilse çalışma zamanında atılır. `geri_al(y)` yetkiyi tüketir;
`imha(y)` da tüketir ama yetkiyi iptal etmez, yalnız bırakır. `bölge_al` bellek
yetkisi, öğe sayısı ve beklenen ham işaretçi tipi ister.
`geri_al` önceki tahsisi serbest bırakmaz, adresin ömrünü bölge belirler.
Eksi öğe sayısında ve yer kalmayınca `bölge_al` panik verir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Geçici bellek tahsisi için izin al.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    değişken p: *tam32 = bölge_al(y, 1);
    güvensiz { p[0] = 9; yazdir_tam(p[0]); }
    geri_al(y);
    ver 0;
}
```
```cikti
9
```

<!-- ret CP004 satir=4 -->
```kemgu
işlev main() -> tam32 {
    // Alt yetki, üstünde olmayan 4 iznini ister.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    değişken a = delege(y, 5);
    geri_al(a);
    geri_al(y);
    ver 0;
}
```

<!-- ret CP005 satir=3 -->
```kemgu
işlev main() -> tam32 {
    // Kapsam sonunda açık kalan izni sınar.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    ver 0;
}
```

<a id="izin-araligi"></a>

#### İzin değeri

Sabit izin değeri 0…65535 aralığındadır. İki uç da geçerlidir.
`yetki_olustur(3, -1)` ve `yetki_olustur(3, 65536)` CP004 verir.
Bu aralık, alt yetkinin üstte bulunmayan bitleri almasına izin vermez.

<a id="dt-bel-004"></a>

### DT-BEL-004 Güvensiz işlemler ve küresel durum

Ham `*T` işaretçisini açmak, başvurudan ham işaretçiye veya
tamsayı ile işaretçi arasında dönüşüm yapmak, `satıriçi_asm` kullanmak
ve küresel değişkene erişmek `güvensiz` blok gerektirir. Adresin ömrü,
hizası ve erişim sınırı çağıranın sorumluluğundadır. Küresel değişken
skaler veya ham işaretçi taşır; `metin` olamaz (E011). Başlangıcı kendi
tipinde bir literaldir, sayının önünde `-` olabilir (E012). Ham işaretçinin
tek başlangıcı `boş`tur (0 adresi).
Modülün küreseli yalnız o modülün gövdesinde görünür, `genel` olamaz (P051);
`modül::ad` yolu T041 verir, değer modülün işlevleriyle okunur ve yazılır.
`çıplak` işlevin çağrıları çıplak veya dış işlevlerle sınırlıdır.
`bellek_al`, `bellek_kopyala` ve `bellek_serbest` de `güvensiz` ister (G001).

<!-- kos cikis=0 -->
```kemgu
küresel değişken sayac: tam32 = -2;
küresel değişken yer: *tam32 = boş;
işlev main() -> tam32 {
    güvensiz { sayac = sayac + 1; yazdir_tam(sayac); yazdir_tam64(yer olarak tam64); }
    ver 0;
}
```
```cikti
-1
0
```

<!-- ret E011 satir=1 -->
```kemgu
küresel değişken ad: metin = "a";
```

<!-- ret E010 satir=2 -->
```kemgu
küresel değişken sayac: tam32 = 2;
işlev main() -> tam32 { ver sayac; }
```

<a id="tahliye-adresi"></a>

#### Tahliyede ham adres

Tahliye canlı veriyi başka bir bölgeye taşıyabilir. Eski ham adres
bu sırada geçersiz kalabilir. Programcı taşıma sonrasında eski adresi
kullanmamalı, adresi yaşayan değerden yeniden almalıdır.
`güvensiz` bloğunun kabul edilmesi adresin geçerli kaldığını göstermez.

<a id="dt-bel-005"></a>

### DT-BEL-005 Yığın ve dinamik dizi

Yığın dizisinden indisle okuma yapılabilir. Başlığı parametre
olarak alan işleve geçirilecek dizi `Dizi<T>` olarak bildirilir.
Doğrudan argüman olarak yazılan dizi literali ise parametreden tipini alır.

<!-- kos cikis=0 -->
```kemgu
işlev ilk(d: Dizi<tam32>) -> tam32 { ver d[0]; }
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [7, 2];
    yazdir_tam(ilk(d));
    ver 0;
}
```
```cikti
7
```

<!-- ret G003 satir=4 -->
```kemgu
işlev ilk(d: Dizi<tam32>) -> tam32 { ver d[0]; }
işlev main() -> tam32 {
    değişken d = [7, 2];
    ver ilk(d);
}
```

<a id="dt-bel-006"></a>

### DT-BEL-006 Tüketim yolları

Her çıkış yolunda tüketilmesi gereken bir değer bırakılamaz.
Bir dalda iptal, diğerinde açma da bu şartı sağlar. Değer, bağlandığı
bloğun sonuna tüketilmeden varamaz: döngü gövdesinde bağlanan değer her
turda tüketilir, döngü hiç bitmese de (L001).

<!-- kos cikis=0 -->
```kemgu
işlev bitir(iptal: mantıksal) {
    // İki çıkış yolundan yalnız biri bileti tüketir.
    değişken b: tekkez<tam32> = tekkez_olustur(7);
    eğer iptal { imha(b); } değilse { yazdir_tam(kullan(b)); }
}
işlev main() -> tam32 { bitir(doğru); bitir(yanlış); ver 0; }
```
```cikti
7
```

<!-- ret L001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    // Sızıntı tanısını göstermek için açık bırakılır.
    değişken b: tekkez<tam32> = tekkez_olustur(7);
    ver 0;
}
```

<!-- ret L001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    iken doğru {
        değişken b: tekkez<tam32> = tekkez_olustur(7);
    }
}
```

<a id="dt-bel-007"></a>

### DT-BEL-007 Ham adres okuma

Bir yerelin adresi, ömrü boyunca aynı tip üzerinden
`güvensiz` içinde okunabilir. Ham adresi bu blok dışında açmak
G001 verir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 7;
    güvensiz {
        değişken p = (&n) olarak *tam32;
        yazdir_tam(*p);
    }
    ver 0;
}
```
```cikti
7
```

<!-- ret G001 satir=1 -->
```kemgu
işlev oku(p: *tam32) -> tam32 { ver *p; }
```

## Eşzamanlılık ve zaman

<a id="dt-es-001"></a>

### DT-ES-001 Görev ve kanal

Başlatma sonucu başarıda bir görev, hatada metin taşır.
Birleştirme görevin bitmesini bekler. Sayılar kopyalanır.

Yakalanan değişebilir dizi görev sürerken yalnız görevindir. Dizinin
kendisine, ona ulaşan başka bir ada, yapıya, varyanta ya da kapanışa
dokunmak L002’dir; yardımcı işlev ve döngü turu ayrıcalık getirmez.
Aynı dizi bir çağrının iki parametresine verilebilir; işlev bunlardan
birini göreve veriyorsa ya da dizi taşıyan bir kanal alıyorsa L002’dir.
Görev birleştirilince dizi geri gelir. Kanala gönderilen dizi geri gelmez.
Görev kapanışı ve kanal öğesi başvuru taşıyamaz; yapı, dizi ya da
kapanış içindeki başvuru da sayılır (DRF008).
Ada yeni bir dizi atanınca ad yeniden kullanılabilir.
Kanal paylaşılan bir kuyruğa erişir. Gönderme yer, alma öğe bekler.
Kapasite 0 ya da eksiyse kuyruk 16 öğe alır.
Öğe tipi `kanal_oluştur`un kullanıldığı yerden gelir; tip veren yer yoksa DRF006.
Yönlü uçların sınırları DT-ES-004’te açıklanır.
Görev sonucu ve kanal öğesi tamsayı, `mantıksal`, `karakter`, `metin`,
yüksüz çeşit ya da dizidir. Kayan nokta, yapı, yüklü çeşit, `seçimlik` ve `sonuç` taşınmaz
(görevde DRF001, kanalda DRF006).
Görev tutamacı lineerdir, birleştirilmeden bırakılırsa L001 verilir.
Konakta bir görev paniklerse süreç sonlanır.

<!-- kos cikis=0 -->
```kemgu
işlev ilet(k: kanal<tam32>) -> tam32 { kanal_gönder(k, 9); ver 0; }
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    eşleş görev_başlat(|| ilet(k)) {
        tamam(g) => { yazdir_tam(kanal_al(k)); ver görev_birleştir(g); }
        hata(e) => { ver 1; }
    }
}
```
```cikti
9
```

<!-- ret DRF006 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken k: kanal<kesirli32> = kanal_oluştur(1);
    ver 0;
}
```

<a id="dt-es-002"></a>

### DT-ES-002 Sabit süre

Sarıcı tamsayı ve mantıksal işlemlerde etiketi taşır.
Etiketli değer doğrudan dal koşulu, dizi indisi veya kaydırma miktarı
olamaz. Bölme ve kalan yasaktır. Normal değeri açıkça `ifşa` ile al.
Etiketli değer düz tipli bir yere kendiliğinden geçmez: işlev ve kapanış
argümanı, metot alıcısı, dizi boyutu ve vektör şeridi de buna girer.
Bu kurallar kaynak düzeyinde denetlenir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: sabitsüre<tam32> = sabitsüre_olustur(4);
    yazdir_tam(ifşa(n + n));
    ver 0;
}
```
```cikti
8
```

<!-- ret CT004 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken n: sabitsüre<tam32> = sabitsüre_olustur(4);
    değişken x = n / n;
    ver 0;
}
```

<a id="gizli-secim"></a>

#### Gizli değere bağlı seçim

`ve` ya da `veya` işleminin sol yanı gizliyken sağ yanda okunması
paniğe yol açabilecek bir sabit kullanılamaz (CT001). Örneğin
`sabit K: tam32 = 1 / 0;` böyle bir sabittir.
Gizli yükü `değer(42)` gibi sabit bir desenle sınamak da CT001 verir.
Yükü bir ada bağlamak, içindeki gizli sayıyı sınamaz.

<a id="dt-es-003"></a>

### DT-ES-003 Gerçek zaman

Niteleyici işlevin en kötü durum maliyetinin hesaplanmasını
ister. Dinamik tahsis, döngü, özyineleme ve sıradan işlev çağrısı
reddedilir. Yerel bir adla çağrılan işlev, metin karşılaştırması ve
değeri tahsis isteyen `sabit` de reddedilir. İç assembly için çevrim maliyeti gerekir. Hesap hedefe
bağlıdır. Bir işlemcide geçen duvar saatini belirtmez.
Çağrılan yöntem de alıcının tipinde `gerçekzamanlı` olmalıdır, tip parametresinin yöntemi reddedilir (RT005).

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev artır(n: tam32) -> tam32 { ver n + 1; }
işlev main() -> tam32 { yazdir_tam(artır(2)); ver 0; }
```
```cikti
3
```

<!-- ret RT002 satir=2 -->
```kemgu
gerçekzamanlı işlev say() -> tam32 {
    iken doğru { ver 1; }
    ver 0;
}
```

<a id="dt-es-004"></a>

### DT-ES-004 Kanal yönü

Kanal uçları `gönderen(k)` ve `alan(k)` çağrılarıyla seçilir.
Kanal doğrudan uç tipindeki parametreye uydurulmaz. Alıcıdan gönderim
ve göndericiden alım, uç işlev parametresi, alan ya da çağrı sonucu olsa
da DRF007 ile reddedilir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    değişken g: gönderen<tam32> = gönderen(k);
    değişken a: alan<tam32> = alan(k);
    kanal_gönder(g, 5);
    yazdir_tam(kanal_al(a));
    ver 0;
}
```
```cikti
5
```

<!-- ret DRF007 satir=4 -->
```kemgu
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    değişken a: alan<tam32> = alan(k);
    kanal_gönder(a, 5);
    ver 0;
}
```

<!-- ret DRF007 satir=1 -->
```kemgu
işlev g(k: alan<tam32>) { kanal_gönder(k, 5); }
işlev main() -> tam32 { ver 0; }
```

<a id="dt-es-005"></a>

### DT-ES-005 Etiketli karşılaştırma

Etiketli tamsayıları karşılaştırma etiketli bir mantıksal
sonuç verir. Açıklanmamış sonucu `eğer` koşulu kullanamaz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken x: sabitsüre<tam32> = sabitsüre_olustur(4);
    eğer ifşa(x == x) { yazdir_tam(1); }
    ver 0;
}
```
```cikti
1
```

<!-- ret CT001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken x: sabitsüre<tam32> = sabitsüre_olustur(4);
    eğer x == x { ver 1; }
    ver 0;
}
```

<a id="dt-es-006"></a>

### DT-ES-006 Çağrı zinciri

Gerçek zaman koşulu çağrılan işleve de taşınır.
Döngüsüz bir yardımcı bile sıradan işlev olarak bildirilirse RT004
verilir.

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev bir_ekle(x: tam32) -> tam32 { ver x + 1; }
gerçekzamanlı işlev iki_ekle(x: tam32) -> tam32 { ver bir_ekle(bir_ekle(x)); }
işlev main() -> tam32 { yazdir_tam(iki_ekle(7)); ver 0; }
```
```cikti
9
```

<!-- ret RT004 satir=2 -->
```kemgu
işlev al() -> tam32 { ver 1; }
gerçekzamanlı işlev çağır() -> tam32 { ver al(); }
```

## Çalışma zamanı

<a id="dt-cal-001"></a>

### DT-CAL-001 Aritmetik ve sonlanma

Tamsayı toplama, çıkarma ve çarpma genişlikte sarar.
Temsil edilebilen işaretli bölüm sıfıra doğru kesilir. Kalan bölünenin işaretini izler.
Tamsayı bölme ve kalanda sıfır bölen paniğe yol açar. Kaydırma
miktarı sıfırdan küçük veya bit genişliğine eşit ya da büyükse panik
oluşur. Kaydırma sonucunun tipi sol işlenenin tipidir; `>>` sol işlenen
işaretliyse işareti korur. Miktar başka genişlikte ve işarette olabilir,
sınırı kendi değeriyle sorulur (`tam64` bir `n` 256 iken `tam8 << n` paniktir;
yazılı `256` ise `tam8`e sığmadığı için T043). Soldaki yalın literal
miktarın tipini alır; başka tip için `1 olarak tam64` yazılır.
Bit işleçleri tamsayı ister. `main` sonucu konak çıkış kodudur.
Sıfır başarıyı bildirir.
İşaretli en küçük sayının eksisi ve `-1` ile bölümü yine kendisi, kalanı sıfırdır.
Kesirli sayılarda sıfırın sıfıra bölümü NaN verir, `%` bölümün tam kısmına göre kalanı bulur.

<!-- kos cikis=7 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam8 = 127;
    yazdir_tam((n + 1) olarak tam32);
    yazdir_tam(-7 / 2);
    yazdir_tam(-7 % 2);
    yazdir_tam(1 << 3);
    değişken u: dtam64 = 1;
    yazdir_tam((n - 127 - 8 >> u) olarak tam32);
    ver 7;
}
```
```cikti
-128
-3
-1
8
-4
```

<!-- ret T028 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 2.0 << 1;
    ver 0;
}
```

<a id="dt-cal-002"></a>

### DT-CAL-002 Sınırlar ve panik

Dizide geçerli indisler sıfır ile uzunluğun bir eksiği
arasındadır. İndis tamsayı olmalıdır. Denetimli erişimde sınır
aşılırsa yürütme durur. Güvensiz blokta yığın denetimine güvenilmez.
[Panik tablosu](panik.md) konak ve yalın makine davranışını ayırır.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [6, 8];
    yazdir_tam(d[0]);
    yazdir_tam(d[1]);
    ver 0;
}
```
```cikti
6
8
```

<!-- ret T005 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [6, 8];
    yazdir_tam(d[doğru]);
    ver 0;
}
```

<a id="panik-dosya"></a>

#### Panik sırasında dosya

Konakta [panik](panik.md) standart çıktıyı boşaltır. Açık bir dosyada
yalnız önceden başarıyla boşaltılmış veriye güvenilebilir.
`dosya_yaz(f, "")` dosya tamponunu boşaltır. Bu işlem verinin
fiziksel diskte kalıcılığını garanti etmez.

## Yerleşikler ve tanılar

<a id="dt-yer-001"></a>

### DT-YER-001 Yerleşik adlar

[İmza dizini](yerlesik.md) normal işlevlerle ayrılmış işlemleri
ayırır. Sembol tablosundaki işlevler dış kapsamda bulunur. Ayrılmış
işlem adını işlev olarak yeniden tanımlamak veya aynı adlı yereli
çağırarak gölgelemek yasaktır. [Tanı dizini](tani.md) KEMGU derleyicisinin
iletilerini ilgili kurala bağlar. `--check` başarıda 0, kaynak hatasında
1 döner. `--checkdump` çıktısı kod, satır ve sütun verir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = dizi_olustur(2);
    dizi_ekle(d, 8);
    yazdir_tam(dizi_boyut(d));
    ver 0;
}
```
```cikti
1
```

<!-- ret T024 satir=1 -->
```kemgu
işlev dizi_al() -> tam32 { ver 1; }
işlev main() -> tam32 { ver 0; }
```

<a id="dt-yer-002"></a>

### DT-YER-002 Normal işlev imzaları

Normal yerleşiklerde argüman sayısı ve tipler kayıtlı imzaya
uyar. `metin_uzunluk` sonlandırıcıdan önceki
bayt sayısını döndürür.
İlk NUL baytı metni sonlandırır.
`metin_baytlardan` seçilen baytları kopyalar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk("ağ"));
    ver 0;
}
```
```cikti
3
```

<!-- ret T010 satir=2 -->
```kemgu
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk());
    ver 0;
}
```

<a id="dt-yer-003"></a>

### DT-YER-003 Çalışma zamanı tutamaçları

`kilit_olustur`, `semafor_olustur`, `bariyer_olustur`, `soket_baglan` ve
`dosya_ac` ayrı tiplerde tutamaç verir: `KilitTutamacı`,
`SemaforTutamacı`, `BariyerTutamacı`, `SoketTutamacı`, `DosyaTutamacı`.
Bu tiplerin literali, alanı ve dönüşümü yoktur (E002); eşitlik
işleçleriyle karşılaştırılmaz (T053), metin yerine geçmez (T001).
Kopyalanabilir, yapıda ve dizide durabilir. Bu beş ad ve öteki temel tip
adları yapı ya da çeşit adı olamaz (T026).

Kapatılan ya da yok edilen tutamaç bir daha geçerli olmaz; aynı kaynağın
kopyaları da geçersizleşir. Kapalı tutamacı kullanmak, ikinci kez
kapatmak ve tutulan ya da beklenen kilidi, semaforu, bariyeri yok etmek
paniktir. `dosya_gecerli` ve `soket_gecerli` kapalı tutamaçta yanlış
verir. Açılamayan dosyanın tutamacında okuma -2, yazma 0 döner
(`dosya_parca_yaz` -1), kapatma etkisizdir. Okunamayan dosyanın metnini `metin_gecerli` ayırır.
`dosya_gecersiz()` ile üretilen tutamacı kapatmak da etkisizdir.

<!-- kos cikis=0 -->
```kemgu
yapı Sayac { kilit: KilitTutamacı; deger: tam32; }
işlev main() -> tam32 {
    değişken s = Sayac { kilit: kilit_olustur(), deger: 4 };
    kilit_al(s.kilit);
    s.deger = s.deger + 1;
    kilit_birak(s.kilit);
    kilit_yok(s.kilit);
    yazdir_tam(s.deger);
    değişken d = dosya_ac("olmayan dosya", "okuma");
    eğer değil dosya_gecerli(d) { yazdir_tam(dosya_bayt_oku(d)); }
    eğer değil metin_gecerli(dosya_oku("olmayan dosya")) { yazdir_tam(0); }
    ver 0;
}
```
```cikti
5
-2
0
```

<!-- ret T001 satir=2 -->
```kemgu
işlev main() -> tam32 {
    kilit_al("abc");
    ver 0;
}
```

<!-- ret T001 satir=3 -->
```kemgu
işlev main() -> tam32 {
    değişken k = kilit_olustur();
    dosya_kapat(k);
    ver 0;
}
```

<!-- ret T026 satir=1 -->
```kemgu
yapı DosyaTutamacı { a: tam32; }
işlev main() -> tam32 { ver 0; }
```

<a id="kararlar"></a>

## Açık dil kararları

Karar yetkisi dil sahibindedir. Öneriler ortak davranışın parçası değildir.

| Konu | Seçenekler | Öneri |
|---|---|---|
| Karakter değeri (C81-003) | İlk baytı korumak veya Unicode kod noktasını esas almak | Çok baytlı karakteri karar verilene kadar uyumluluk sözünün dışında tutmak |
| Tanı ve panik (C81-005, C81-006) | Birebir metin veya kod ve hata sınıfı | Kodu ve hata sınıfını belgelemek, ileti değişikliğine izin vermek |
| D8e | Dinamik çağrıyı dondurmak veya sonraya bırakmak | H2 hedefi uyarınca 1.0 dışında tutmak |

[Ölçümler ve en küçük örnekler](../../docs/drivers/codex81_bulgular.md)

<a id="uyumluluk"></a>

## 1.x uyumluluk sözü taslağı

1.0 kurallarına uygun kaynak aynı hedefte ve aynı belgelenmiş bağımlılıklarla
1.x derleyicisinde de derlenir. Mevcut geçerli programlarda tanımlı
sonuçlar ve yan etkiler korunur. Buna ad çözümü, tamsayı genişlikleri,
dizi sınırları, taşıma kuralları ve belgelenmiş yerleşik çağrılar dahildir.
Yeni uyarı başarıyı hataya çevirmemelidir.

Söz kaynak uyumluluğunu kapsar. İkili yerleşim, nesne dosyası, LLVM
metni, adresler, zamanlama, görevlerin sıra seçimi, tanı cümleleri,
optimizasyon ve hedefe bağlı assembly taşınabilirliği kapsam dışındadır.
Güvensiz işlemin geçersiz adresle sonucu, kaynak tükenmesi ve
[açık kararlardaki](#kararlar) ayrışmalar için garanti verilmez.
Bu taslak dil sahibinin onayını bekler.

## Örnekleri yeniden çalıştırma

[Karar dizinindeki](../../docs/drivers/codex171_kararlar.tsv) örnekleri ve
[sürüm notundaki](../Surum_Notlari_1.0.md) taşıma önerilerini denemek için
`make -f Makefile -f tests/drivers/mk/171-kural.mk calistir_kural171` çalıştırın.

DT örnekleri için depo kökünde `make calistir_dil_tanimi` çalıştırılır. Her örnek ayrı
bir geçici dizinde denenir. Olumlu örnekler tip denetiminden geçer,
LLVM çıktısı Clang ile bağlanır ve program çalıştırılır. Çıktı ile
çıkış kodu birlikte karşılaştırılır. Olumsuz örneklerde insanın
okuyacağı tanı başlığı, ret kodu ve dökümdeki kod ile satır denetlenir.

Bir kural eklerken küçük harfli çapayı ve aynı kimlikteki başlığı
birlikte yazın. Çalışan bloktan önce `<!-- kos cikis=0 -->`, reddedilen
bloktan önce örneğin `<!-- ret T001 satir=2 -->` bulunur. Çalışan
bloğun hemen arkasında `cikti` bloğu gelir. Her iki örnek de zorunludur.
İstisna listesi yoktur. Kaynak tabloları değiştiğinde
`python3 -B -X utf8 tools/belge/dil_uret.py --yaz` ile ekleri yenileyin.

## Madde numaraları

Her kuralın altında örnekler ve başlıklar dışında kalan cümleler, alt
başlıklar dahil, aşağıdaki sırayla numaralanır. Örneğin ilk madde
`DT-SOZ-001.01` olur. Bir cümle taşınırsa numarası da onunla taşınır.
Silinen numara yeniden kullanılmaz.

| Kural | Metindeki sırayla madde ekleri |
|---|---|
| [DT-SOZ-001](#dt-soz-001) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 |
| [DT-SOZ-002](#dt-soz-002) | .01 .02 .03 .04 .05 .06 .07 .08 |
| [DT-SOZ-003](#dt-soz-003) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 |
| [DT-SOZDIZIM-001](#dt-sozdizim-001) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 |
| [DT-SOZDIZIM-002](#dt-sozdizim-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 |
| [DT-SOZDIZIM-003](#dt-sozdizim-003) | .01 .02 .03 .04 .05 .06 .07 .08 |
| [DT-TIP-001](#dt-tip-001) | .01 .02 .03 |
| [DT-TIP-002](#dt-tip-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 |
| [DT-TIP-003](#dt-tip-003) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 |
| [DT-TIP-004](#dt-tip-004) | .01 .02 .03 .04 .05 .06 .07 .08 |
| [DT-TIP-005](#dt-tip-005) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 |
| [DT-TIP-006](#dt-tip-006) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 |
| [DT-TIP-007](#dt-tip-007) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 .23 .24 .25 .26 .27 .28 .29 .30 .31 .32 .33 .34 .35 .36 .37 |
| [DT-TIP-008](#dt-tip-008) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 .23 .24 .25 .26 .27 .28 .29 .30 .31 .32 .33 .34 .35 .36 .37 .38 .39 .40 |
| [DT-TIP-009](#dt-tip-009) | .01 .02 .03 .04 .05 |
| [DT-TIP-010](#dt-tip-010) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 |
| [DT-TIP-011](#dt-tip-011) | .01 .02 .03 .04 .05 .06 .07 .08 .09 |
| [DT-TIP-012](#dt-tip-012) | .01 .02 .03 .04 .05 .06 .07 .08 |
| [DT-TIP-013](#dt-tip-013) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 |
| [DT-MOD-001](#dt-mod-001) | .01 .02 .03 .04 .05 |
| [DT-MOD-002](#dt-mod-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 .23 .24 .25 .26 .27 .28 .29 .30 |
| [DT-MOD-003](#dt-mod-003) | .01 .02 .03 |
| [DT-BEL-001](#dt-bel-001) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 .21 .22 .23 .24 .25 .26 .27 .28 .39 .40 .29 .30 .31 .32 .41 .42 .34 .35 .36 .37 .38 |
| [DT-BEL-002](#dt-bel-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 .20 |
| [DT-BEL-003](#dt-bel-003) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 |
| [DT-BEL-004](#dt-bel-004) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 |
| [DT-BEL-005](#dt-bel-005) | .01 .02 .03 |
| [DT-BEL-006](#dt-bel-006) | .01 .02 .03 |
| [DT-BEL-007](#dt-bel-007) | .01 .02 |
| [DT-ES-001](#dt-es-001) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 .14 .15 .16 .17 .18 .19 |
| [DT-ES-002](#dt-es-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 |
| [DT-ES-003](#dt-es-003) | .01 .02 .03 .04 .05 .06 .07 |
| [DT-ES-004](#dt-es-004) | .01 .02 .03 |
| [DT-ES-005](#dt-es-005) | .01 .02 |
| [DT-ES-006](#dt-es-006) | .01 .02 |
| [DT-CAL-001](#dt-cal-001) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 .11 .12 .13 |
| [DT-CAL-002](#dt-cal-002) | .01 .02 .03 .04 .05 .06 .07 .08 .09 |
| [DT-YER-001](#dt-yer-001) | .01 .02 .03 .04 .05 .06 |
| [DT-YER-002](#dt-yer-002) | .01 .02 .03 .04 |
| [DT-YER-003](#dt-yer-003) | .01 .02 .03 .04 .05 .06 .07 .08 .09 .10 |
