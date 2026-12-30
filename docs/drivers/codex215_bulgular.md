# Dalga 215 · Kitaplık ölçümleri
90 ölçümün 63'ünde taban süresinin yeni süreye oranı en az 1,03 oldu.
C'yi aynı eşikle geçenlerin sayısı 31'den 47'ye çıktı. Sekiz ölçümde oran 0,97'nin altında kaldı.
32 KiB'de sekiz parçayı birleştirme 38,38×, artan sıralama 25,01×, istatistik sıralaması 6,82× hızlandı.
Altı grupta birer milyon eski ve yeni gövde karşılaştırması geçti. Tek ayırma ve bütün işlerde C'yi geçme hedefleri açık.

## 1. Ölçüm düzeni

[90 satırın süreleri ve oranları](codex215_lig.tsv) çağrı başına iş parçacığı CPU nanosaniyesidir.
[Ölçücü](../../tests/lig215/olcum.py) 0470e4f03 ile çalışma ağacını aynı derleyiciyle ayrı
simgelere çevirir. Clang 18.1.3 -O3, glibc 2.39, ARM64 Linux, CPU 18. Başlangıçta bir
dakikalık yük 26,14. Komutlar depo kökünde çalışır.

```sh
make -j2 build/kemgu build/kdl_runtime.o
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/lig215/olcum.py
/home/msyrt/sinirli.sh python3 -B tests/lig215/esle.py --boz
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig215
```

Lig 198'in saati ve sonuç denetimi kullanıldı. Her süreçte beş tur, her turda dönen
sıra ve her kolda ayrı bölge var. Üç sürecin her birindeki en düşük sürenin en küçüğü
alındı. Girdi kurulumu, karşılaştırma ve bölge kapatma süre dışında. İş içi tahsisler
süreye dahil. İlk tur tek çağrı. Sonraki turlarda sayılar 1024 çağrı, yerinde sıralama
ve dosya tek çağrı, diğer işler 64 KiB toplam girdi. Çok kısa tek çağrılarda saat
okumanın payı yüksek. Gürültü nedeniyle tekil oranları genellememek gerekir.

Küçük, orta, büyük boylar 64 B, 2 KiB, 32 KiB. Sayılarda aynı sırayla tamsayılar
3, 10, 19 bayt, kesirliler 3, 9, 16 bayt. Dizi boyu girdi baytlarıdır.
TSV'de C yüzdesi 100 × C süresi / son süre, hızlanma taban / son.
Üç boyda C'yi en az %3 geçenler sırasıyla 13, 17, 17. Saat farkı kapı koşulu değildir.
Tabanla karşılaştırmada 19 ölçüm eşik içinde kaldı. Sekiz gerilemenin
üçü rastgele sıralamada. Diğer beşi en küçük boyda istatistik sıralaması,
i harfini büyütme, karma UTF-8, tekrar ve tamsayı yazımında görüldü.

## 2. Eşlem ve küme

Genel eşlem sekiz karşılaştırma yapıp ilk eşleşen konumu soldan çözüyor.
Küme üyeliği 16 eşitliği birlikte değerlendiriyor. Kısa kümenin doğrudan ekleme
yolu var. İlk görülme sırası korundu. 2 KiB'de eşlem 1,13×, küme 3,86×.
Kümede girdi 257 olası değerden seçiliyor. Büyük boyda iyi bir C karma
kümesinin hızının yalnız %6,3'üne ulaşıldı. Genel türde yalnız eşitlik var.
Metinle vektör yüklemesi V001 veriyor. Genel kümenin en kötü süresi hâlâ karesel.

Tablo zaten tek dizide. İlk yuvadan sonra 16 işaret ve 16 anahtardan aday
maskesi hesaplanıyor. Boş veya canlı eşleşme varsa sırayı tekil yol belirliyor.
Tam olmayan dizide geniş okuma yapılmıyor. Kurma ve bütün anahtarları arama
32 KiB'de 1,19×, uzun başarısız yoklama 2,20×. İlk kapasite anahtar sayısının
iki katı. [C karşılığı](../../tests/lig215/karsilik215.h) çarpımsal karma,
ikinin kuvveti maske, bayt işareti ve doğrusal yoklama kullanıyor.

`tablo.buyut` çağıranın kapasiteyi ikiye katlayıp dolu yuvaları yeni tabloya
taşımasını ve her değeri yeniden bulmasını da ölçüyor. 32 KiB'de 1,06×.
KEMGU'da dışarıdan okunabilen yuva yerleşimi ve doluda −1 dönüşü korunuyor.
Otomatik büyüme ve yeni karma eklenmedi. Eski mod K çakışma davranışı sürüyor.
Kapasite maskesi denemesi hiz180'in kalan işlemi sayacını değiştirdi, kaldırıldı.

## 3. Sıralama

Genel yol artan girdiyi doğrulayıp döner, yalnız sıkı azalan diziyi ters çevirir.
Eşitlikte sıra korunur. NaN içeren karşılaştırma eski kararlı birleştirmeye düşer.
Rastgele tamsayılarda üç boyda 0,95 / 0,92 / 0,95×, artanda 1,70 / 9,70 / 25,01×,
terste 1,50 / 7,00 / 13,36× ölçüldü. 256 öğeden itibaren istatistikteki
tam32 kopyası dört kararlı geçişle sıralanır. En yüksek baytın işaret biti
çevrilir. Küçükte 0,96×, ortada 1,59×, büyükte 6,82×. C tarafı qsort.

Genel `hizli_sirala` metinle T003 veriyor. Kitaplığın bayt sırası karşılaştırıcısında
ilk işaretsiz bayt önek anahtarıdır. Fark varsa iki metnin tamamını taramaz.
`metin.sozluk` ilk baytta fark, `metin.sirala` sekiz baytlık rastgele sözcükler
kullanır. İkinci işte [üç kol da glibc qsort_r](../../tests/lig215/sirala215.h)
çağırır. C'de strcmp, diğerlerinde eski ve yeni kitaplık karşılaştırıcıları
çalışır. 2 KiB'de bu sıralama 1,27× hızlandı ve C'nin %44,7'sine ulaştı.

## 4. Metin

- Aramada memmem ile sonda bulunan ve bulunmayan üç bayt, ayrıca bulunmayan
  11 bayt karşılaştırıldı. Kısa metinde uzun desen yokluğu 3,69× hızlandı.
  Koşulsuz yokluk taraması 32 KiB'de 0,25× verdiği için kaldırıldı.
- Tek bayt ayraçta ilk dolu şeritten devam eden bölme 32 KiB'de 1,50×.
  I/i içermeyen ASCII harflerde vektör denetimi ve sabit genişlikli dönüşüm
  12,68–14,38× kazandırdı. Türkçe i genişletmesinde eski yol kaldı.
  Kısa i örneğinde 0,94×. C yalnız bu ASCII girdilerini ve i genişlemesini işler.
- Kod noktalarında bozuk dizilerin yerine U+FFFD kuralı sürüyor. 512 baytta
  bir ç geçen metinde ASCII blokları yeniden topluca genişletiliyor.
  Üç boyda 0,95 / 1,65 / 1,53×. Saf ASCII'de belirgin değişim yok.
- 16 tekrar ve sekiz parçayı virgülle birleştirmede uzun girdide 1,71 ve
  38,38×. Kısa tekrar 0,95×. Genel yol son boyu önceden ayırıyor.
  Son metne dönüşüm ayrı kopya istiyor. [C215-001](codex215_yamalar/README.md)
  en küçük örneği, ölçülen çağrıları ve yama önerisini içeriyor.

## 5. Sayılar

Tek başına kısa sayı yapısal dizin kurmadan okunuyor. En çok 15 rakamlı
ondalıkta tam pay ve payda bir kez bölünüyor. Tam64'te ilk 18 rakamı kullanıp
19. basamağı eklemeden önce sınır denetleniyor. Uzun sayı yazımında ikişer
basamak, sabit noktalı kısa yazımda sondan dolan tek çalışma dizisi kullanılıyor.
Üs biçimi ve en kısa yazım seçimi değişmedi. Tamsayı okuma 2,13–2,88×,
kesirli okuma 2,52–3,12×, kesirli yazma 1,62–2,78×. Üç haneli tamsayı yazımı
0,91×, 19 haneli yazım 1,61×.

C tarafı strtoll, strtod ve snprintf kullanır. %lld ve %.15g seçilen üçer
girdide birebir eşleşiyor. %.15g genel en kısa dönüş algoritması değildir.
Eski gövdeye karşı yazı eşliği ve sonlu değerlerde strtod ile bit düzeyinde
geri dönüş ayrıca sınandı. NaN ve sonsuzlarda eski çıktıya bakıldı.

## 6. JSON, regex ve dosya

Yalın dizgi ve tekil sayı okurken girdi baytları salt okunur görünümdür.
Genel ayrıştırıcının yapısı artık ayrı işlevde kuruluyor. Sonuç metni kendi
NUL sonlandırıcısını alır. Kaçışsız ASCII JSON dizgisinde 1,16–1,42×.
C karşılığı bu alt dilde tırnakları ve yasak baytları denetleyerek kopyalar.

Sabit ASCII regex'in 64 baytlık yükünde ilk adayın bulunduğu çeyrek seçiliyor.
Canlı durum varken atlama yapılmıyor. Z[0-9]{2} için sonda eşleşme
1,06–1,30×. Yoklukta %3 altında. C kolu POSIX regcomp, regexec, regfree
çalıştırıyor. İki dilde de derleme dahil. Dosyada ilk 128 bayt kapasite
ipucunu veriyor. LF ve NUL maskesi ilk olaya kadar atlıyor. Sekiz baytta
bir LF ve aralıklı CRLF içeren dosyada getline karşısında 32 KiB'de C'nin
%93,1'i, tabana göre 1,26×. Bekleme süresi ölçülmedi.

## 7. Eşlik ve ek turlar

[Eşlik aracı](../../tests/lig215/eslik.c) 215 tohumuyla altı grupta birer
milyon tur koştu. Boş, tek, eşit, ters, işaretli sıfır, NaN, tamsayı sınırları,
bozuk ve kesik UTF-8, geçersiz desen, NUL, CRLF ve 64 KiB çevresi dahil.
Rastgele girdiler tekrar edebilir. Çıktı ve ilgili yerinde yazımlar iki
ayrı bölgede karşılaştırılıyor. Bellek tükenmesi ve 2 GiB sınırı koşulmadı.
Dokuz modülde 169 genel bildirim satırı değişmedi. Altın çıktıda değişen
tek arayüz özeti JSON'a ait. İki yeni özel işlevin çağrılarını bildiren
`GOREV` satırlarının farkını `--arayuz` ile doğruladım. Tanılar aynı.

Ek turlarda ilk 28 işin orta boyunda C'ye en uzak küme, tablo kurma ve i
genişletme seçildi. Büyütme ve metin sıralama satırları sonradan eklendi.
Kümede önce 16'lı gruplama, sonra kısa dizide doğrudan ekleme kaldı.
Diğer dört deneme geri alındı. [İlerleme kaydı](../../otomasyon/chatgpt/codex215_ilerleme.md)
ara oranları ve kapı sonuçlarını veriyor. [Belge envanteri](codex215_belgeler.tsv)
yalnız başlık içeriyor. Başvuru sayfası araçla üretiliyor.
