İlk yazımda 39 satır derlenmedi, sonraki bir desen denemesiyle toplam 40 oldu.
Bunların hiçbirinde derleyici kusuru doğrulanmadı.
KEMGU, bu 30 programın denenen kapsamı için hazır görünüyor, ancak modül hatalarının ardından gelen tanılar asıl nedeni bulmayı zorlaştırıyor.

## H3 · Ölçüm ve kusur ayrımı

[İlk deneme tablosu](codex122_ilk_deneme.tsv) ilk kaynak satırını korur.
Dosya adında `/model` yoksa satır `ana.kem` içindedir. Numaralar ilk
denemeye aittir. Aynı satırdaki aynı kodu bir kez saydım. Örneğin
`â` için her UTF-8 baytında bir L013 geldi. Satırlar bağımsız kusur sayısı
değildir. İlk 12 P319'un nedeni taslakları biçimlendirirken yaptığım
aynı boşluk hatasıydı. 20 satırı kendi hatam, ikisini kitapta eksik
açıklama, 18'ini modül yüklenemedikten sonra ortaya çıkan anlaşılması
zor tanı olarak sınıflandırdım. P220, ilk başarılı sürümden sonra ayrıca
denediğim kol koşuluna aittir. İlk derlemelerle sınırlı sayı 39'dur.

Huffman yardımcısına yanlışlıkla `yazdir_metin` adını verdiğimde derleme
başarılıydı ve süreç 0 döndü ama standart çıktı boştu. İşlevi
`frekans` olarak adlandırınca `abrakadabra` için toplam 23 bit bulundu.
[DT-YER-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-yer-001)
ve [yerleşik dizini](../../belgeler/dil/yerlesik.md) bu adı normal
işlevler arasında sayıyor. Kendi işlevimi çağırmıştım. Bu gözlemi
derleyiciye bağlamadım.

İki kipte de Python hesabıyla uyuşmayan kalıcı sonuç, beklenmedik ret
veya adres ihlali görülmedi. Bu yüzden C122 numaralı kusur kaydı yok.
ASan adres erişimlerini denetler. Süreç sonunda kapanış ortamının
serbest kalması, işçilerin adil çalışması ve farklı mimariler kapsam dışı.
Kayıtlı büyük örneklerde 2.500 ölçüm, 1.800 havuz işi, 700 ve 690
basamaklı iki çarpan ile 2³³'ü aşan hesap tutarları var.
Örnekler biçimlerin alt kümelerini işler. Örneğin satrançta şah tehdidi
aranmaz, PGM aracı yorumsuz P2 okur, desen aracı ASCII üzerinde çalışır.

## H2 ve H8 · En sık on tanı

Sıklık satır bazındadır. İleti önerileri derleyiciye uygulanmadı.

| Kod | Satır | Mevcut iletinin yararı | Önerilen ileti |
|---|---:|---|---|
| P319 | 12 | Kapanışı söylüyor, var olan büyüktür işaretini açıklamıyor. | Türü kapatan `>` ile atama işareti arasına boşluk koyun. Burada `>=` okundu. |
| T002 | 11 | Adın bulunamadığı açık. Başarısız içe aktarma görünmüyor. | Bu ad bulunamadı. Önce yüklenemeyen modülün ilk tanısını düzeltin. |
| L013 | 5 | Beklenmeyen karakterin hangisi olduğu belirsiz. | `â` tanımlayıcıda kullanılamıyor. Örneğin `kazanç` yazabilirsiniz. |
| T007 | 4 | Yöntem için yapı alanı aramaya yöneltiyor. | Alıcının özellik sınırı çözülemedi. Özelliğin tanımını ve modülünü denetleyin. |
| P046 | 2 | Sorunlu ad görünüyor. | `uygula` ayrılmış bir sözcük. İşleve başka ad verin. |
| T040 | 2 | Hangi dosyanın neden yüklenemediği açık değil. | `model.kem` ayrıştırılamadı. Önce bu dosyadaki ilk hatayı düzeltin. |
| P010 | 1 | Kurucudaki tip ile değeri ayırmıyor. | Değeri `Halka { … }` ile kurun. `Halka<T>` tip konumunda kullanılır. |
| P051 | 1 | `genel` sonrasında geçerli bildirimleri söylemiyor. | Özellik önüne `genel` yazılamaz. Dışarıya bir işlev açabilirsiniz. |
| P220 | 1 | Beklenen oku belirtiyor. Koşulun yeri eksik. | Desenden sonra `=>` yazın. Koşulu kolun içindeki `eğer` ile sınayın. |
| T031 | 1 | Sorunlu sınır belli, kaynağı belirsiz. | `Çizilebilir` özelliği bu kapsamda bulunamadı. Bildirimi kullanan işlevle aynı modüle alın. |

[Modül dersi](../../belgeler/kitap/06-moduller.md) P051 için iki dosyalı
çözümü, [genel tipler dersi](../../belgeler/kitap/11-generic.md) P010 için
iki somut tipte kurucuyu gösteriyor. P319'un boşluk ayrımı da aynı derste.

## H2 · On yazım güçlüğü

Konumlar [örnek dizini](../../test/ornekler/gunluk122) altındadır.
Öneriler mevcut dilde yardımcı ad veya düzenleme kullanır. Geriye uyum
sütunu, çağıran kodun değiştirilmesi gerekip gerekmediğini gösterir.

| Konum | Bugünkü yazım ve güçlük | Önerilen yazım | Geriye uyum |
|---|---|---|---|
| hesap/ana.kem 15 | `b == 43 veya b == 45` işleçleri gizliyor | `b == ARTI veya b == EKSİ` için iki adlandırılmış sabit | Evet |
| hesap/ana.kem 99 | İç içe iki `metin_birlestir` | `konumlu(a.sorun, a.son)` yardımcısı | Evet |
| ini/ana.kem 88 | `Dizi<metin> = dizi_olustur(16)` boşluğa duyarlı | `değişken tablo = sütunlar(16);` ile tipli kurucu | Evet |
| sanal/ana.kem 15–27 | Tekrarlanan `metin_esit(t, …)` zinciri | `eşleş komut_oku(t)` ile sözcüğü bir kez ayırmak | Evet |
| kap/model.kem 12 | `Halka` kurucusunda üç alan aynı satırda | `ver Halka { … };` içinde her alanı ayrı satıra almak | Evet |
| kap/ana.kem 32–47 | İki seçimlik için iç içe `eşleş` | İkinci açmayı `karşılaştır(b, j, y)` işlevine taşımak | Evet |
| kesir/ana.kem 88 | İki kez `olarak tam64` | `çifti_oku(d, i)` içinde genişletmek | Evet |
| havuz/ana.kem 65–72 | İkinci görevin hatasında birinci görev hâlâ bekliyor | Durdurma ve birleştirmeyi `işçiyi_durdur(iş, birinci)` yardımcısına taşımak | Evet |
| pgm/ana.kem 60 | `r.veri[y * r.en + x] olarak tam32` | `piksel(r, x, y)` ile indis ve genişletmeyi birleştirmek | Evet |
| rapor/ana.kem 55–59 | Beş kez `dizi_ekle(alan, …)` | Yüzdelikleri `[0, 25, 50, 75, 100]` üzerinden dolaşmak | Evet |

## 1.0 sonrası

Bu deneyde H2, H3 ve H8 dışında karar gerektiren öneri çıkmadı.
