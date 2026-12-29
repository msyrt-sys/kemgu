# KEMGU ile 40 komut satırı programı

Her program tek bir metin alır. Örneğin 2024’ün 60. gününden sonraki tarihi
bulmak için depo kökünde şu komutları sırayla çalıştır.

```sh
make -j2 build/kemgu build/kdl_runtime.o
build/kemgu --check ornekler/gercek/takvim.kem
build/kemgu --llvm ornekler/gercek/takvim.kem > build/takvim.ll
clang -O2 build/takvim.ll build/kdl_runtime.o -pthread -lm -o build/takvim
build/takvim '2024,2,29'
```

Çıktı `60 2024 3 1` olur. Başka bir örnek için komutlardaki `takvim` adını
tablodan seçtiğin adla değiştir. Girdiyi tek tırnak içine al. `--yardım`
girdi biçimini gösterir. Çıkış kodu başarıda 0, bozuk girdide 1, yanlış
argüman sayısında 2 olur. Girdiler 1024 baytla sınırlıdır.

`dosya` örneğini boş bir geçici çalışma dizininde çalıştır. Bulunduğu dizinde
`satirlar.txt` oluşturur. Diğer örnekler dosya yazmaz.

## Programlar

İlk on satırda hesap ayrı bir `_model.kem` dosyasındadır. Bütün örnekler
[girdi.kem](girdi.kem) içindeki metin ve sayı yardımcılarını paylaşır.

| Program | Ne yapar? | Dil özelliği | Deneme girdisi |
|---|---|---|---|
| [defter](defter.kem) · [model](defter_model.kem) | Hesap bakiyesini, en düşük bakiyeyi ve ilk açık sırasını yapıda tutar. | Yapı kopyası ve durum güncelleme | `20,-8,-15,6` |
| [takvim](takvim.kem) · [model](takvim_model.kem) | Gregoryen tarihten yılın gününü ve ertesi tarihi koşullu dallarla bulur. | Mantıksal işleçler ve ay tablosu | `2024,2,29` |
| [matris](matris.kem) · [model](matris_model.kem) | Satır sıralı iki kare matrisi dinamik dizilerle çarpar. | Yapı içinde dinamik dizi | `2,1,2,3,4,4,3,2,1` |
| [cizge](cizge.kem) · [model](cizge_model.kem) | Yönlü çizgede ilk düğümden uzaklıkları kuyrukla hesaplar, erişilemeyene -1 yazar. | Dizi, kısa devre ve kuyruk | `5,0,2,2,3,0,1,1,3,3,0` |
| [oncelik](oncelik.kem) · [model](oncelik_model.kem) | İkili min yığınında öncelikleri ekler ve sıfır komutunda en küçüğü çıkarır. | İndisli yazma ve erken dönüş | `7,2,5,0,1,0,0` |
| [ifade](ifade.kem) · [model](ifade_model.kem) | Çarpma önceliğini koruyarak işaretsiz terimleri toplar, seçimlikle sözdizimini sınar. | Seçimlik terim ve tam64 | `2+3*4+5` |
| [sanal](sanal.kem) · [model](sanal_model.kem) | Yığın makinesinde komutları çözer, işlenen sayısını ve taşma sınırını denetler. | İşaretli kodlar ve genişletme | `7,2,-2,-4,-3` |
| [sirala](sirala.kem) · [model](sirala_model.kem) | Eklemeli sıralama ve sayma sıralamasını aynı veride karşılaştırır. | Dizi dolaşımı ve metin eşitliği | `4,-1,4,0,2` |
| [kesir](kesir.kem) · [model](kesir_model.kem) | Kesirleri Öklid algoritmasıyla sadeleştirip tam64 ara değerlerle toplar. | Yapı, tam64 ve kalan | `1,6,1,3` |
| [benzetim](benzetim.kem) · [model](benzetim_model.kem) | Tek gişenin geliş sıralı kuyruğunda bekleme ve boş kalma sürelerini toplar. | Yapı döndüren işlev | `2,5,4,2,10,3` |
| [kutu](kutu.kem) | Tip parametreli iki gözlü kapta son iki ölçümü nanosaniyeye çevirip etiketleriyle saklar. | Genel yapı ve genel işlev | `12,5,37` |
| [tarife](tarife.kem) | İki ücret tarifesine aynı özellik sınırı üzerinden indirim uygular. | Özellik sınırı, iki uygulama | `10,30,20` |
| [boru](boru.kem) | Yakalanmış katsayılarla ölçümleri düzeltir, süzer ve üstten sınırlar. | Değer yakalayan kapanışlar | `2,1,3,8,0,1,3,9` |
| [isbol](isbol.kem) | Kareler toplamını ana görev ile kanal kullanan yardımcı göreve bölüştürür. | Görev başlatma, kanal ve birleştirme | `2,6` |
| [rezervasyon](rezervasyon.kem) | Koltuk hakkını tekkez ile kullanır ya da iptal eder, kalan kapasiteyi bildirir. | Tekkez, kullan ve imha | `8,3,-4,2` |
| [sayac](sayac.kem) | Türkçe sözcükleri küçük harfe çevirir, ilk görülme sırasına göre frekans döker. | Türkçe küçük harf ve seçimlik indis | `İncir IĞDIR incir` |
| [sarma](sarma.kem) | UTF-8 kod noktalarını sayar ve sözcükleri bölmeden satıra dizer. | UTF-8 baytı ve bit maskesi | `7 bir iki üç dört` |
| [buyuk](buyuk.kem) | Onluk büyük sayıları sağdan sola elde taşıyarak toplar. | Metin kesiti ve tamsayı bölme | `99999999999999999999,2` |
| [sikistir](sikistir.kem) | Ardışık harfleri tekrar sayısıyla kodlar ve geri açarak doğrular. | Bayt okuma ve sonuç eşleme | `aaabbcaaaa` |
| [donustur](donustur.kem) | İki sütunlu yalın CSV satırını JSON nesnesine çevirir, metin alanını kaçışlar. | Kod noktası ve iç içe eşleşme | `Ali,27` |
| [dosya](dosya.kem) | Satırları numaralayıp dosyaya yazar, kapattıktan sonra boyutu ve içeriği yeniden okur. | Dosya tutamacı ve hata yolu | `çay,su` |
| [depo](depo.kem) | Metin anahtarlı veritabanında güncelleme, silme ve seçimlik sorgu yapar. | Seçimlik indis ve iki dizi | `a:3,b:4,?a,a:7,?a,-b,?b` |
| [oyun](oyun.kem) | Üçtaş hamlelerini sırayla uygular, yatay, dikey ve çapraz galibiyeti denetler. | Mantıksal işlevler ve kısa devre | `1,2,5,3,9` |
| [parantez](parantez.kem) | İç içe üç ayraç türünü yığınla ayrıştırır, en derin düzeyi ve çift sayısını verir. | Seçimlik kapanış ve dinamik yığın | `([]) ()` |
| [paylas](paylas.kem) | Ödeme emrindeki hatayı sonuç tipleriyle taşır, kalan kuruşları sırayla dağıtır. | Yapı taşıyan sonuç | `17/4` |
| [turnike](turnike.kem) | Yüklü çeşit ve tam eşleşmeyle turnike olaylarını işler, geçen ve reddedilenleri sayar. | Yüklü çeşit ve tam eşleşme | `2,0,0,0,3,-1,0` |
| [fark](fark.kem) | İki dizgi arasındaki ekleme, silme ve değiştirme uzaklığını tek satır bellekte hesaplar. | Bayt dizisi ve yerinde güncelleme | `kitten,sitting` |
| [esleme](esleme.kem) | Genel eşitlikle aynı görünen sayıların ilk sayısal ve metinsel eşleşmesini bulur. | Genel işlevde metin ve tam64 eşitliği | `7,007,2,7` |
| [poligon](poligon.kem) | Kapalı çokgenin iki kat alanını ve yönünü işaretli tam64 çarpımlarla bulur. | Yapı alanları ve geniş çarpım | `0,0,4,0,4,3,0,3` |
| [aralik](aralik.kem) | Başlangıca göre sıralı zaman aralıklarını birleştirip toplam dolu süreyi verir. | Yapı değerleri ve akış | `1,4,2,6,8,10` |
| [bozukluk](bozukluk.kem) | Dinamik programlamayla en az madeni parayı bulup seçilen paraları geri izler. | Dinamik dizi ve geri izleme | `6,1,3,4` |
| [ses](ses.kem) | Tam sayı örneklerine simetrik üç katsayılı alçak geçiren süzgeç uygular. | İşaretli bölme ve yapı | `1,2,0,8,0` |
| [oda](oda.kem) | Bit maskesiyle koltuk ayırıp serbest bırakır, dolu numaraları listeler. | Kaydırma ve bit işlemleri | `8,5,1,-5,3` |
| [denge](denge.kem) | Denge noktasına en yakın yük paylaşımını önek toplamıyla seçer. | Yapı kopyası ve en küçük fark | `2,3,6,1` |
| [yagmur](yagmur.kem) | Yükseklik profilinde biriken suyu soldan ve sağdan en yüksek duvarlarla ölçer. | Ters döngü ve önek dizisi | `3,0,2,0,4` |
| [rota](rota.kem) | Özellik sınırıyla yürüyüş, bisiklet ve otobüs sürelerini aynı işlevde hesaplar. | İki yöntemli özellik, üç uygulama | `1000,5` |
| [agac](agac.kem) | Özyineli çeşit ile önek ağacının değerini ve yüksekliğini hesaplar. | Özyineli çeşit ve sonuç | `+2*34` |
| [halka](halka.kem) | Genel halka tamponunda son üç ölçümü ve sıra numaralarını birlikte döndürür. | Genel dizi işlevleri ve iki tip | `a,b,c,d,e` |
| [asansor](asansor.kem) | Kapı ve kat durumlarını kapalı çeşitle izler, açık kapıda hareketi reddeder. | Yüksüz çeşit ve eşitlik | `3,-1,-2,1,-1` |
| [labirent](labirent.kem) | Engelli ızgarada yalnız sağa ve aşağı adımlarla yol sayısını hesaplar. | Metin baytları ve dinamik dizi | `.../.#./...` |

## Doğrulama

Depo kökünde `make -j2 calistir_gercek162` ile tamamını çalıştır.
[Örnek tablosunda](../../tests/gercek162/ornekler.tsv) her girdinin beklenen
çıkış kodu ve çıktı satırı var. Dosya örneğinin kalıcı çıktısı da karşılaştırılır.
Her ikili ayrı bir dizinde, 2 GiB adres alanı ve 10 saniye sınırıyla çalışır.

`python3 -B tests/gercek162/bozma.py` yanlış beklenti, eksik kaynak, boş küme
ve süre aşımında kapının doğru iletiyle durduğunu geçici kopyalarda sınar.

[Ek örnekler](../../tests/gercek162/ek.py) her programa bir girdi daha verir.
Örneğin takvim için Python tarih hesabı, tam açık ızgara için binom katsayısı
kullanılır. Bozma betiği ayrıca [40 kuralı](../../tests/gercek162/kurallar.tsv)
teker teker değiştirir ve her programın çıktı karşılaştırmasında yakalanmasını ister.
