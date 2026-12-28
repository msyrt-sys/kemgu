# Tanı yazımı

İlk cümle sorunu, varsa adı ve bilinen tipi bildirir. İkinci cümle
yapılacak düzenlemeyi söyler. Tam Türkçe harflerle en çok 160 karakter
kullanılır. Örneğin “Yerel değişken bildirimi bitmedi. Sonuna ';' koyun.”
Kod, dosya, konum ve kaynak çizimi bu sınıra dahil değildir.
Kullanıcının uzun bir adı tek başına sınırı aşabiliyorsa adı kesmeden
kısa açıklamaya dönülür. Dilin yazıldığı gibi kullanılması gereken
yerleşik işlev adları korunur. Bilinmeyen tip işareti öneriye konmaz.

## Sözlük

Başvuru, işaretçi, kapanış, şerit, işleç, içe aktarma, kapsam, yöntem,
tip belirtimi, öğe, taşıma, yığın, bağlam ve hassasiyet kullanılır.
Dil tanımı 549, 819, 845 ve 1008. satırlarda çeşit için
**varyant** ve **varyant yükü** der. Seçenek ve seçenek verisi
yerine bu terimler kullanılır. Tanım 1194–1199'da **lineer** der.
Bu nedenle tek kullanımlık değer için lineer değer denir. Bir kez
tüketmenin ne anlama geldiği düzeltme cümlesinde gösterilir.

## Kod kararlılığı

Kod birden çok nedenle üretildiğinde aynı kod ve konum saklanır.
Ayrıştırıcı ancak tanı gerçekten eklendiğinde açıklamayı kaydeder.
Aynı konumdaki ikinci hatayı bastırma ve ayrılmış sözcük için P046
seçme kararları korunur. Tip denetiminde açıklama ilgili tanının
diziniyle taşınır. Modülden gelen ekler mevcut taşıma yolunu kullanır.
Yedi noktalı virgül tanısı sırayla sabit, küresel değişken, içe aktarma,
yerel değişken, dönüş, atama ve ifade deyimini adlandırır.
