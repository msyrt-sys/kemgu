# Genel işlevler ve modüller

`T` bir tip parametresidir. `ayni` aldığı değeri aynen döndürür.
`yaz` ise bir ölçü ister. `T: Olculu` kısıtı (bound), `boy`
metodunun varlığını bildirir. `özellik` imzayı tanımlar, `uygula`
bu imzanın `Kutu` için nasıl çalışacağını gösterir.

<!-- kos cikis=0 -->
```kemgu
işlev ayni<T>(x: T) -> T { ver x; }
özellik Olculu { işlev boy(kendin) -> tam32; }
yapı Kutu { uzunluk: tam32; }
uygula Olculu için Kutu {
    işlev boy(kendin) -> tam32 { ver kendin.uzunluk; }
}
işlev yaz<T: Olculu>(x: T) { yazdir_tam(x.boy()); }
işlev main() -> tam32 {
    değişken k: Kutu = Kutu { uzunluk: ayni(14) };
    yaz(k);
    ver 0;
}
```
```cikti
14
```

## Bir modüle üç yoldan ulaşmak

[Karşılaştırma modülünde](../../stdlib/temel/karsilastir.kem)
`genel` ile başlayan bildirimler dışarı açılır. Dosya yolundaki
ayraçları `::` ile değiştir, `.kem` uzantısını bırak.
Bir ad yeterliyse onu süslü ayraçlarla seç.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::{en_kucuk_uc};
işlev main() -> tam32 {
    yazdir_tam(en_kucuk_uc(8, 3, 5));
    ver 0;
}
```
```cikti
3
```

Tüm genel adlar için yıldız (glob) kullan. İki modül aynı adı
sunuyorsa takma ad ile hangi modülü çağırdığını göster.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir::*;
işlev main() -> tam32 {
    yazdir_tam(en_buyuk_uc(8, 3, 5));
    ver 0;
}
```
```cikti
8
```

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::temel::karsilastir olarak sira;
işlev main() -> tam32 {
    yazdir_tam(sira::karsilastir(8, 8));
    ver 0;
}
```
```cikti
0
```

## Yapıyı başka dosyada kur

Aynı dizinde iki dosya aç. Her `// dosya` satırından sonraki
kodu adı verilen dosyaya yaz. İlk dersteki komutlarda kaynak
olarak `build/ana.kem` kullan. Derleyici kardeş dosyayı bulur.

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan sayfa::{Sayfa};
işlev main() -> tam32 {
    değişken s = Sayfa { ham: "ilk satır" };
    yazdir_metin(s.ham);
    ver 0;
}
// dosya: sayfa.kem
genel yapı Sayfa { genel ham: metin; }
```
```cikti
ilk satır
```

İlk `genel` yapı adını açar. İkincisi `ham` alanını açar.
İkinciyi silersen başka dosyadan o alana erişim T045 verir.
Alanı gizli tutmak istersen yapıyı kendi modülünde kur ve
dışarıya bir işlev sun.

Aşağıdaki örnekte alanı yalnız ikinci dosyadan kullanabilirsin.

<!-- ret T045 -->
```kemgu
// dosya: ana.kem
kullan sayfa::{Sayfa};
işlev main() -> tam32 {
    değişken s = Sayfa { ham: "ilk satır" };
    ver 0;
}
// dosya: sayfa.kem
genel yapı Sayfa { ham: metin; }
```

## Özelliği modülün içinde tut

Bir şeklin alanını başka bir dosyadan sormak istiyorsun. `genel` sözcüğünü
dışarıdan çağrılacak işlevin önüne koy. `genel özellik` bildirimi yoktur.
Özelliği, onu uygulayan tipi ve bu tipi kullanan genel işlevi aynı modülde
tutabilirsin. Aşağıdaki iki dosyanın ilki yalnız `kare_alanı` adını görür.

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan sekil::{kare_alanı};
işlev main() -> tam32 {
    yazdir_tam(kare_alanı(6));
    ver 0;
}
// dosya: sekil.kem
özellik Ölçü { işlev alan(kendin) -> tam32; }
yapı Kare { kenar: tam32; }
uygula Ölçü için Kare {
    işlev alan(kendin) -> tam32 { ver kendin.kenar * kendin.kenar; }
}
işlev ölç<T: Ölçü>(x: T) -> tam32 { ver x.alan(); }
genel işlev kare_alanı(n: tam32) -> tam32 {
    ver ölç(Kare { kenar: n });
}
```
```cikti
36
```

Modül yüklenemezse ana dosyada birçok ad aynı anda tanımsız görünebilir.
Önce tanıda yolu verilen modülü düzelt. [Çizim örneğinde](../../test/ornekler/gunluk122/ciz/model.kem)
üç şekil aynı çizim işlevini paylaşır.

## Bitleri say

`stdlib::bit` içindeki `bit_say` bir `tam32` alır. Sonuç, sayının
ikilik yazımında kaç tane 1 olduğudur. Örneğin 10 sayısı ikilikte
1010 diye yazılır.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::bit::{bit_say};
işlev main() -> tam32 {
    yazdir_tam(bit_say(10));
    ver 0;
}
```
```cikti
2
```

## Ad hangi dosyaya ait?

Bir modül kendi adlarını kendi kapsamında çözer. Giriş dosyasında
aynı adlı bir işlev bulunması bunu değiştirmez. Birden çok dosyalı
örneklerde her dosya başlığının altını ayrı kaydet.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T001 | `g: işlev(metin) -> metin = f` | Bir başka dosyanın özel işlevi imzayı belirlemez. Seçtiğin işlev sayı alıp sayı döndürüyor. | [`g: işlev(tam32) -> tam32 = f`](../../tests/kural169/ornek/secim.kem) |
| T045 | `k.f()` | İşlev tutan alan da özel olabilir. Modülün sunduğu yöntemi çağır. | [`k.oku()`](../../tests/kural169/ornek/ozel.kem) |
| T041 | `k: Giz = m::kur()` | Özel tipi dışarıda adıyla yazamazsın. Açık kurucudan gelen değerin tipini derleyici çıkarsın. | [`k = m::kur()`](../../tests/kural169/ornek/tip.kem) |
| T006 | `sabit metin_uzunluk` | Sabit, yerleşik işlevin adını örtüyor. Sabite başka bir ad ver. | [`sabit uzunluk`](../../tests/kural169/ornek/golge.kem) |
| T002 | `yazdir_tam(K)` | İç modülün sabiti dışarıdan yalın adıyla görünmez. Yolunu yaz. | [`yazdir_tam(m::K)`](../../tests/kural169/ornek/ic.kem) |
| T016 | `yazdir_tam(n::f())` | İçteki modüle ulaşırken onu saran modülü atlama. | [`yazdir_tam(m::n::f())`](../../tests/kural169/ornek/icad.kem) |
| T024 | `işlev f() -> tam32 { ver 2; }` | İç modülde iki işlev aynı adı taşıyor. İkinci işleve ayrı ad ver. | [`işlev g() -> tam32 { ver 2; }`](../../tests/kural169/ornek/ciftad.kem) |
| T002 | `kullan m;` | Düz içe aktarma dışa açılan işlevi yalın adla getirmez. Kullanacağın adı seç. | [`kullan m::{kare};`](../../tests/kural169/ornek/disa.kem) |
| T024 | `kullan m::{f};` | Seçilen ad dosyanın dışa açtığı işlevle çakışıyor. Yalnız modülü yükle. | [`kullan m;`](../../tests/kural169/ornek/secili.kem) |
| T002 | `genel kullan a::{f};` | İki modül birbirine gönderiyor ve hiçbiri işlevi tanımlamıyor. Birinde gövdeyi yaz. | [`genel işlev f() -> tam32 { ver 42; }`](../../tests/kural169/ornek/cevrim.kem) |
| T016 | `uygula yok::P` | Özelliğin yolu yüklenmeyen bir modüle gidiyor. Tanımlandığı modülü kullan. | [`uygula m::P`](../../tests/kural169/ornek/modul.kem) |
| T046 | `modül a { sabit K: tam32 = 40; }` | Aynı ad iç içe iki yerde ve dolaylı yüklenen dosyada geçiyor. Dıştaki modülü yeniden adlandır. | [`modül b { sabit K: tam32 = 40; }`](../../tests/kural169/ornek/cakisma.kem) |

Yıldızla alım, yeniden yayımlanan üyeleri ve dışa açılan işlevleri
de getirir. Aynı adlı tipler varsa işlevi hangi modülden istediğini
yoluyla belirt. İç modül ile başka bir dosyanın yüklediği adaş
modül ayrıdır. Başka bir modüldeki adaş sabit, senin küresel
değişkenini salt okunur yapmaz. İşaretsiz büyük bir sabit de
modül arayüzünden geçtiğinde işaret değiştirmez.

### Tanıyı kendin gör

<details>
<summary>T001 tanısını dene</summary>

<!-- örnek T001 -->
<!-- ret T001 -->
```kemgu
// dosya: ana.kem
kullan a;
kullan b::{f};
işlev main() -> tam32 {
    değişken g: işlev(metin) -> metin = f;
    yazdir_tam(f(42));
    ver 0;
}
// dosya: a.kem
işlev f(x: metin) -> metin { ver x; }
// dosya: b.kem
genel işlev f(x: tam32) -> tam32 { ver x; }
```

</details>

<details>
<summary>T041 tanısını dene</summary>

<!-- örnek T041 -->
<!-- ret T041 -->
```kemgu
// dosya: ana.kem
kullan m;
işlev Giz() -> tam32 { ver 1; }
işlev main() -> tam32 {
    değişken k: Giz = m::kur();
    yazdir_tam(k.x);
    ver 0;
}
// dosya: m.kem
yapı Giz { genel x: tam32; }
genel işlev kur() -> Giz { ver Giz { x: 42 }; }
```

</details>

<details>
<summary>T006 tanısını dene</summary>

<!-- örnek T006 -->
<!-- ret T006 -->
```kemgu
sabit metin_uzunluk: tam32 = 42;
işlev main() -> tam32 {
    yazdir_tam(metin_uzunluk("abc") olarak tam32);
    ver 0;
}
```

</details>

<details>
<summary>T002 tanısını dene</summary>

<!-- örnek T002 -->
<!-- ret T002 -->
```kemgu
modül m { sabit K: tam32 = 42; }
işlev main() -> tam32 {
    yazdir_tam(K);
    ver 0;
}
```

</details>

<details>
<summary>T016 tanısını dene</summary>

<!-- örnek T016 -->
<!-- ret T016 -->
```kemgu
modül m { modül n { genel işlev f() -> tam32 { ver 42; } } }
işlev main() -> tam32 {
    yazdir_tam(n::f());
    ver 0;
}
```

</details>

<details>
<summary>T024 tanısını dene</summary>

<!-- örnek T024 -->
<!-- ret T024 -->
```kemgu
modül m {
    genel işlev f() -> tam32 { ver 42; }
    genel işlev f() -> tam32 { ver 2; }
}
işlev main() -> tam32 {
    yazdir_tam(m::f());
    ver 0;
}
```

</details>

<details>
<summary>T046 tanısını dene</summary>

<!-- örnek T046 -->
<!-- ret T046 -->
```kemgu
// dosya: ana.kem
kullan ara;
modül q { modül a { sabit K: tam32 = 2; } genel işlev al() -> tam32 { ver a::K; } }
modül a { sabit K: tam32 = 40; }
işlev main() -> tam32 {
    yazdir_tam(ara::al() + q::al());
    ver 0;
}
// dosya: ara.kem
kullan a;
genel işlev al() -> tam32 { ver a::K; }
// dosya: a.kem
genel sabit K: tam32 = 40;
```

</details>

## Alıştırma 1

İki metinden ikincisini seç. Aynı genel işlevle iki tamsayıdan da
ikincisini seç. Her çağrıda iki değer aynı tipte olsun.

[Çözümü aç](cozumler.md#ders-06-1)

## Alıştırma 2

Yalnız iki işlevi içe aktar. Üç sayının en büyüğü ile en küçüğünün farkını bul.

[Çözümü aç](cozumler.md#ders-06-2)

## Alıştırma 3

`stdlib::bit` modülüne takma ad ver. 13 sayısındaki bir bitlerini say.

[Çözümü aç](cozumler.md#ders-06-3)

[Sonraki bölüm · Eşzamanlılık](07-gorev.md)
