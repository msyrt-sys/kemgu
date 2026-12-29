# Dalga 202 · Kitaplık liginin ikinci turu

[Karşılaştırma tablosunda](codex202_lig.tsv) 30 işin 90 ölçümü var.
Aynı C karşılığına göre %80 eşiğini geçen ölçüm sayısı tabanda 24,
yeni kitaplıkta 41 oldu. 8 KiB'de tabanda 6, yeni kitaplıkta 12
iş eşiği geçti. Özellikle metin ve tek satır okuma hedefin altında kaldı.
Bu sayılar son ölçümden geliyor. Ortak konakta %80'e yakın işler
koşumlar arasında eşik değiştirebiliyor. Önceki ölçümün sonuçları
[ilerleme notunda](../../otomasyon/chatgpt/codex202_ilerleme.md) saklandı.

| Boy | Ölçüm | Tabanda ≥%80 | Yeni ≥%80 |
|---|---:|---:|---:|
| 64 B | 30 | 10 | 13 |
| 8 KiB | 30 | 6 | 12 |
| 1 MiB | 30 | 8 | 16 |

## 1. Kıyasın kapsamı

[İşler](../../tests/lig202/olc.py) ve [C kodu](../../tests/lig202/karsilik.h)
198 ölçücüsünün saatiyle çalışır. Taban görev commit'i `dca568407`.
`python3 -B tests/lig202/tablo202.py --yaz` tabloyu yeniden üretir.
ARM64 Linux, CPU 19, Clang -O3, başlangıçta bir dakikalık yük 13,54.
Beş sürecin ortancası alındı. Her süreçte beş turda kol sırası döner.
Süreler çağrı başına iş parçacığı CPU nanosaniyesidir. Girdi kurulumu,
eşlik ve bölgeyi kapatma süre dışındadır. Çağrının yaptığı tahsisler ve
dosya açma, okuma, kapama süre içindedir.

`198_C_yüzde` [eski ligin](codex198_lig.tsv) tarihsel değeridir.
`taban_C_yüzde` ve `202_C_yüzde` aynı koşumda 100 × C süresi / ilgili
KEMGU süresi, `hızlanma` ise taban / yeni. Değişiklik kazancını
son sütun gösterir. 198'in diğer işleri yeniden ölçülmedi.
Orta yük 2048 tam32 veya 8192 bayttır. Karede 45 × 45 öğe kullanılır.
İki girdili işlerde boy her bir girdiye uygulanır.

- Arama için C de her çağrıda aynı ifadeyi derler ve bırakır.
  POSIX ERE ve KEMGU, ölçülen sabit genişlikli ASCII sınıflarında
  ve tek dış grupta aynı konumları üretir. 198'in sabit Z ve iki
  basamak arayan C kodu derleme yapmıyordu. Bu yüzden `ara` için
  tarihsel %12,81 ile güncel %474,84 arasındaki farkın çoğu
  ölçüm tanımıdır. Kitaplık kazancı 1,56×.
- Desen derlemede iki kol da düz ASCII desenini denetler, üç komut
  dizisini ve karşılaştırma paketini üretir. Paket iki yanda da
  baştan boyutlandırılır. 1 MiB boyunda komut sınırı hata yolu
  ölçülür. Geçersiz desen iletileri eski/yeni eşlikte karşılaştırılır.
- C satır ölçüsü uzunluğu dışarıdan almaz. `getline`, LF, son CR,
  NUL denetimi ve sonuç kopyası dahildir. Çok satırlı girdide 64
  baytta bir CRLF var. Çıktı karşılaştırması bütün satırları içerir.
- UTF-8 kod noktaları ve JSON metni için C genel dönüşüm ve kaçış
  yollarına sahip. Seri ölçümdeki metin ASCII'dir. Tek bayt aramasının
  yanında Z31 alt dizisi ve yalnız sınıfla başlayan desen de ölçülür.
  En sık öğe için C de dar aralıkta sayar, eşitlikte ilk görüleni seçer.
  Tam32 sıralı karşılaştırma uzunluk farkını da gözetir.
- Bu eşlik, belirtilen girdiler içindir. C tarafında örneğin dosya
  hatası ölçümü durdurur. Tüm API ve hata uzayının bağımsız C
  uygulaması olduğu iddia edilmiyor. Dönüş, hata ve panik koruması
  ayrı olarak doğrudan eski kitaplığa karşı ölçülür.

## 2. Düzenli ifade

Kısa harf, rakam, tek aralık ve kesin tekrar dizileri ara ağaç
kurmadan komutlara dönüşür. Diğer biçimlerde ilk ayrıştırıcı tüm
deseni işler. Tek dış grubun iki yuvası sabit eşleşmenin sınırlarından
alınır. İç kayıt veya dal varsa Pike, en sol ve en uzun eşleşme ile
eşitlikteki kol önceliğini korur. Yuva sayısı sıfırken üç ayrı dizi
ayrılmaz. Shift-And geçişleri arama başına bir kez hazırlanır.
Canlı eşleşme varken aday bloğu atlanmaz.

8 KiB'de derleme 1,19×, ara 1,56×, eslesir 1,60×, tum_bul 1,55×,
ara_gruplar 5,99×, baştaki sabit sınıf 9,57×. Altısı da bu boyda
C eşiğini geçti. Desen boyunu üç komut dizisine kapasite yapmak ve
komutları üç ayrı döngüye ayırmak tutulmadı.

## 3. Metin

İlk ve son baytların eşleşebildiği ilk bloktan itibaren KMP çalışır.
Bu sayede yoğun ve örtüşen girdilerde doğrusal üst sınır korunur.
Tek baytta 512 bayt ve üzeri için 64 baytlık yük ve 16 şeritli
karşılaştırmalar kullanılır. Kısa girdide doğrudan 16 şeritli tarama
korunur. Eş genişlikte tek bayt değiştirme özel kopyada yapılır.
ASCII öneki sayılı döngüde genişletilir. Tekrarda ilk dolu blok için
boş metne ekleme kalktı.

| 8 KiB | Taban / yeni | C yüzdesi |
|---|---:|---:|
| indeks | 1,27× | 44,85 |
| son_indeks | 1,85× | 43,10 |
| bul_tum | 1,22× | 43,57 |
| Z31 alt dizisi | 26,66× | 23,18 |
| degistir_ilk | 2,97× | 73,42 |
| kod_noktalari | 1,68× | 47,01 |
| tekrarla | 1,67× | 47,26 |

Arama için önce 8192 bayt kopyalanır. C aynı girdide doğrudan
strchr, strrchr veya strstr çağırır. Z31 için C 142 ns, KEMGU 611 ns.
Kod noktalarında ASCII öneki doğrulandıktan sonra ikinci geçişte
genişletilir. C ASCII'de doğrulamayı ve yazmayı birleştirir.
64 baytta indeks 0,90×, son_indeks 0,88× ve bul_tum 0,91×.
Bu üç kısa arama yavaşladı. Aynı üç işte 1 MiB hız oranları
1,06×, 1,29× ve 1,20× oldu. 512 bayt sınırının iki yanında eşlik
sınandı. Kısa yolda da hangi döngünün çalışacağına karar veriliyor.
Bu kararın tek başına ek süreyi açıkladığı gösterilmedi.

Üçlü ve iki parçalı liste birleştirme gövdeleri değişmedi.
Üçlü biriktirme denemesi 0,86× oldu. Üç metin birleştirirken ve
üç tekrarda tek tahsis hedefi açık. C bir kez ayırır. İki iç içe
çağrı burada iki sonuç ayırır. 1 MiB tekrarda C oranı %79,37.
JSON'da işaret bitini çevirme denemesi de geri alındı. Yazarken
alıntı işaretiyle birleştirme, bayt kopyası ve sonuç metni kalıyor.
8 KiB'de C 490 ns, kitaplık 1064 ns.

## 4. Matris, karşılaştırma ve ek işler

Toplamda girdi ve sonucun işaret bitleri taşmayı gösterir.
Sabit çarpımda iki uç tam64 içinde denetlenir. Negatif çarpanda da
iki uç bütün ara değerleri sınırlar. Transpoz bir kez biçim denetler.
Tek satır ve sütun düz kopyalanır. Genel biçimde 4 × 4 bloklar
yer değiştirir. Kalan satır ve sütunlar tekil işlenir.
Toplama 9,50×, skaler çarpım 22,50×, tek sütun 5,12× ve kare
transpoz 1,86× kazandı.

Genel T için doğrudan vektör yükleme metin ve karakterde V001
verdi. İşlevler genel işleçleri korur. Eşitlikte 16'lık bloklar,
uzun girdide 16 bloğu ortak indirgeyen döngü kullanılır. Sıralama
ilk farklı blokta tekil işleme döner. Sıralama 19,81× hızlandı.
İki eşitlik 4,86× ve 4,99× hızlandı. C memcmp her iki işte de yaklaşık 86 ns sürerken
genel döngüler 116 ve 113 ns sürdü. Oranlar %74,23 ve %76,02.

Dar aralıkta sınırlı sayaç dizisi ve özgün sıra geçişi en sık öğede
49,58× kazandırdı. Geniş aralıkta sıralama yolu korundu.
Öbekte kökü elde tutmak 1,58× kazandırdı. C çocuklara doğrudan
erişiyor. Kitaplığın 8 KiB ölçümünde 186095 dinamik LLVM komutu
var. Sıralı birleştirmede iki adayı birlikte alma 0,83× ve tek
ekleme noktasına indirme 0,75× oldu. İkisi geri alındı. Geriye
kalan iki ayrı ekleme kolunda 385213 komut sayıldı. C tek sonuç
yazımıyla 2976 ns, kitaplık 7504 ns. Sayılar çalışma zamanı
gövdelerini kapsamaz, tek başlarına nedensel süre hesabı değildir.

## 5. Dosya

Normal dosyada boy kapasite ipucu olur. İçerik tek akıştan
okunur. LF ve NUL aynı taramada bulunur. Son CR atılır,
son LF için ek boş satır üretilmez. Özel yollar ve boyu alınamayan
dosyalarda eski okuma kuralı korunur. Uzantısız yolda nokta
bulunamazsa kopya gerekmez. Uzantı 5,61×, satır listesi 1,75×,
çok satırlı girdi 1,31×, tek satır 1,12× kazandı.

8 KiB noktasız yolda C 352 ns, kitaplık 448 ns sürdü. Aynı kitaplık
önceki koşumda 432 ns ile eşiği geçmişti. 1 MiB'de doğrudan C araması
18,9 µs, kitaplıkta uzunluk ve nokta araması birlikte 31,1 µs.
Bu ölçümün girdilerinde uzantı çıkarma maliyeti yok.

Çıktı başına bir metin üretilir. İşaretsiz okuma dizisinden işaretli
bayt dizisine ayrıca kopya gerekir. Tek satırda bu nedenle bir kopya
hedefi açık. LF kipinde çalışma zamanı her baytı ayrı ekler. 8 KiB'de
tek satırda C 4144 ns, kitaplık 17872 ns. 64 baytta tek satır 0,82×,
çok satır 0,95× oldu. 1 MiB'de tek satırda hız oranı 1,11×.

## 6. Doğrulama

`python3 -B tests/lig202/eslik.py` dört grupta ayrı ayrı 100000 tur
ve 1 MiB örneği koşar. Tohum 202. İki sürüm aynı ikilide ayrı
simgeler ve bölgeler kullanır. Eksik veya bozuk UTF-8, NUL, boş
girdi, blok komşuları, gruplar, tamsayı uçları ve dosya hataları
dahil. Dört matris paniğinde çıkış sinyali, stdout ve stderr aynıydı.
Bellek tükenmesi ve 2 GiB metin üretilmedi.

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig202`
dört grupta 1024 tur ve 1 MiB, 30 dinamik LLVM tavanı ve 20
derlenebilir bozmayı denetler. Bozma yalnız hedef işte karşılaştırma
kodu 3 verirse kabul edilir. Son iki koşum 25 ve 19 saniye sürdü. Duvar saati eşik
olarak kullanılmaz. Diğer kapıların sonucu [ilerleme notunda](../../otomasyon/chatgpt/codex202_ilerleme.md).

## 7. Çalışma zamanı ve üretici

[Dört küçük örnek ve öneriler](codex202_yamalar/README.md)
geniş maskenin komutlarını, birleşim ve satır okuma çağrılarını,
bayt dizisi kopyasını gösterir. Derleyici ve çalışma zamanı kaynakları
değişmedi. Ölçüm için QEMU veya uzak koşucu kullanılmadı.
