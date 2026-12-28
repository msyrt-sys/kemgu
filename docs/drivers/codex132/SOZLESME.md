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

## Tam oran yöntemi

Kod, basamak üretmek için kayan nokta işlemi yapmaz. Başlangıç noktası
konaktaki hassasiyet döngüsü ve Donald Knuth, The Art of Computer Programming,
cilt 2, §4.3.1, Algorithm D'deki normalleştirilmiş uzun bölmedir. Burada
2^30 tabanında iki üst uzuvdan tahmin yapılıp fazla çıkarılan bölen geri
eklenir. Ara çarpım ve borç işaretli 64 bite sığar.

Okuma, saklanan rakamları A tamsayısına toplar. A × 10^e için 5^|e|
pay veya paydaya gider. İkinin kuvveti kaydırmadır. Bit uzunlukları farkı
gerçek üssü en fazla bir fazla verir. Bölümün bir veya iki koruma biti,
kalan ve atılmış sıfır dışı rakamlar tek yuvarlama kararına girer.
Alt normalde üs −1022'de tutulur. En uzun yarım sınır (2^54−1) × 5^1075
katsayısından uzun olamaz (768 basamak). Bu yüzden 800 anlamlı rakamdan
sonrası yalnız tam yarımı ayırır. Onaltılıkta 32 rakam yeterlidir.

Yazma, m × 2^e değerini 10^(17−d) ile ölçekler. Burada d, en yüksek
bitin onluk üssüdür. `python3 -c 'import math; assert all((n*78913>>18)
== math.floor(n*math.log10(2)) for n in range(-1074,1024))'` eşitliğiyle
doğrulanabilir. Bölüm 10^17 ile 2 × 10^18 arasındadır. Hassasiyetler aynı
bölüm ve kalan üzerinden bağımsız yuvarlanır. Geri okuma sayı öbeği
üzerinde yapılır. Metin yalnız seçilen hassasiyet için yazılır.

İki 512 baytlık yerel yapı vardır. Her birinde uzunluk ve 127 uzuv yer
alır. Okumada en çok 800 basamak, en küçük ölçek −1123. 5^1123 ve
10^800, 2658 bite sığar. Pay ve payda hizalaması sonrasında buna en
çok 55 bölüm biti, 29 normalleştirme biti ve bir ek uzuv gelir. Yazma
daha küçüktür. Sabit ortak tampon, yineleme ile derinleşen çağrı veya
ara yığın öbeği tahsisi yoktur. Sıkı okuma ve doğrudan biçimleme ayırmaz.
Seri yazıcı ayrıca 32 bayt yerel alan kullanır. Sonuç döndüren sarmalayıcılar
40 veya 64 baytı bölgeden ister. Kesme yolunda bölge ayırıcısına ya da
engelleyebilen seri çıkışa girmeden, önceden ayrılmış alana ks_bicim
kullanılmalıdır. Bunlar gerçekzamanlı işleyici değildir.
