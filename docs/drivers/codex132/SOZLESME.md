# Kesirli sayıların çalışma zamanı sözleşmesi

H1, H5 ve H6 için kâhin [konak C gövdeleri](../../../runtime/kdl_runtime.c).
Karşılaştırma ortamı Linux, C yerel ayarı, en yakına ve eşitlikte çifte yuvarlama.
Çağrılar NUL ile biten bayt dizileri kullanır. İlk NUL sonrasını görmezler.

| Çağrı | Kabul ve sonuç |
| --- | --- |
| `kesirli_metin` ve bölge seçen `_r` | 40 baytlık sonuç. Sonlu binary64 için sırayla %.15g, %.16g ve %.17g denenir. Tekrar okunduğunda aynı değeri veren ilk metin seçilir. Sıfır dışı en çok dokuz basamaklı tam değerlerde doğrudan aynı metin yazılır. |
| `ondalik_bicimle` | Tüm alt çizgileri siler. Baştaki boşluğu atlayan strtod en uzun sayı önekini okur. Artı, .5, 1., onaltılık, inf ve nan kabul edilir. Önek yoksa 0, taşmada işaretli sonsuzluk. Aynı 15–17 kuralı, 64 bayt. |
| `kdl_yazdir_kesirli` | C yardımcı işlevi, %g ve LF. Altı anlamlı basamakla sınırlı. Derleyicide bu adla bir yerleşik veya ayrı bir kesirli32 yazıcı yok. |
| `metin_kesirli_gecerli` | Tam eşleşme `-?[0-9]+([.][0-9]+)?([eE][+-]?[0-9]+)?` ve sonlu sonuç. Başta sıfırlar kabul edilir. Boşluk, boş metin, artı öneki, alt çizgi, eksik kesir veya üs, inf, nan, onaltılık ve taşma geçersiz. |
| `metin_kesirli` | Geçersizse +0. Aksi halde doğru yuvarlanmış binary64. Alt normal ve sıfıra yuvarlanan değer geçerlidir. Negatif sıfırın işareti korunur. |

%g yuvarlamadan sonraki onluk üs −4'ten küçük veya hassasiyete eşit ya da
büyükse bilimsel biçimi seçer. Küçük e, zorunlu üs işareti ve en az iki üs
basamağı vardır. Kesrin sonundaki sıfırlar ve boş nokta düşer. Sıfırlar
`0` ve `-0`, sonsuzluklar `inf` ve `-inf` olur. İlk satır her NaN'ı
`nan` yapar. Diğer iki yazıcı glibc'de negatif NaN için `-nan` verir.
Binary32 karşılaştırması değerin binary64'e tam genişletilmesinden sonradır.

Yerel ayarı değiştiren gömülü bir konakta strtod ve %g ayıracı değişebilir.
Yalnız kesirli_metin sonradan ayıracın ilk baytını noktayla değiştirir.
Sıkı yazım denetimi hep ASCII nokta arar. C'de NULL girdi geçersiz veya
biçimleyicide 0'dır. C ayırıcı NULL döndürürse yazıcı 0 metnine düşer.
Çıplak hedefte bellek tükenmesi kem_heap sözleşmesine göre paniktir.

[Başvuru](../../../belgeler/dil/yerlesik.md) satır 65, 85, 86 ve 102'nin
belirtmediği ayrıntılar C132-001'de kayıtlıdır.
