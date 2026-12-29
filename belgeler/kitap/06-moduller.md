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
