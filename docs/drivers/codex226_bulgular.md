# Dalga 226 · Kitaplık ve paralel programlama
90 ölçümün 50'sinde KEMGU, C'yi en az %3 geçti. Dalga 215'te bu sayı 47 idi.
Önceki sekiz gerilemenin altısı hızlandı. Kısa tekrar ve sayı yazımı dal tabanına göre %3 içinde kaldı.
Büyük rastgele sıralama 1,59 kat, 19 basamaklı JSON tamsayısı okuma 2,32 kat hızlandı.
Dört koşucu isteğinde satır başına sözcük sayımı 2,55 kat, JSON işleme 1,53 kat hızlandı.
İki kâhin kaydı tamamlandı. İşçi belleği, panik ve paylaşım açık. Belge 154 ve lint geçmedi.

## 1. Ölçüm ve sekiz gerileme

[90 satırlık ölçüm](codex226_lig.tsv) aynı derleyiciyle 4d7084565 ve bu
dalın kitaplık gövdelerini C ile karşılaştırır. ARM64 Linux, CPU 18.
Lig 215'in iş parçacığı CPU saati, beş turda dönen sıra ve üç süreçte en
küçük süre kullanıldı. Tablo sütunları çağrı başına ns, C/son yüzdesi ve
taban/son oranıdır. C sonucu, eski ve yeni sonuç her çalıştırmada eşleşmek
zorunda. Zaman kapı koşulu değildir. Tek çağrıda ölçülen kısa sıralamalarda
saatin çözünürlüğü belirgin. Makine paylaşımlı. Dal tabanına göre 23 satır
1,03 ve üzeri. Değişmeyen gövdelerdeki oynama da buna dahil.

```sh
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/lig226/olc.py
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/lig226/olc.py --gruplu
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/lig226/olc.py --taban 0470e4f03 --desen 'sirali.hizli|istatistik|buyuk_i|karma|tekrarla|tam_yaz'
```

| İş ve boy | 215'teki oran | Dal tabanı → son (ns) | Dal tabanı / son | 215 öncesi / son |
|---|---:|---:|---:|---:|
| Rastgele 64 B | 0,947 | 288 → 256 | 1,125 | 1,133 |
| Rastgele 2 KiB | 0,920 | 7568 → 5568 | 1,359 | 1,399 |
| Rastgele 32 KiB | 0,955 | 257776 → 161936 | 1,592 | 1,607 |
| İstatistik 64 B | 0,962 | 99,59 → 66,02 | 1,508 | 1,423 |
| Türkçe i 64 B | 0,937 | 65,58 → 47,66 | 1,376 | 1,289 |
| Karma UTF-8 64 B | 0,954 | 36,25 → 25,73 | 1,409 | 1,222 |
| Tekrar 64 B | 0,955 | 65,25 → 65,73 | 0,993 | 0,963 |
| Tamsayı yazma 3 B | 0,910 | 5,19 → 5,30 | 0,979 | 0,923 |

Son sütun aynı makinede 0470e4f03 ile ayrı koşudur. Son iki satırda eski
ikiye katlama ve `tam_metin` kullanılır. Büyük girdi yolunu seçme maliyeti
kalır. 215 öncesine karşı süre açığı kapanmadı. 32 KiB tekrarı 1,70 kat,
19 basamaklı yazımı 1,58 kat hızlandıran yolları korudum.

Dal tabanına göre üç ölçümde taban/son oranı 0,97'nin altında kaldı.
`tablo.zincir` 64 B'de 5,25 → 5,70 ns, 2 KiB'de 33,5 → 35 ns oldu.
İlk yuvada eşleşmeyi önce sınamak büyük tablo kurulumuna yaradı,
küçük çakışma zincirinde aynı kazanç görülmedi. `metin.yok` 32 KiB'de
736 → 776 ns oldu. Arama gövdesi değişmedi. Bir önceki koşuda oran
0,981 olduğundan bu farkın nedeni belirlenemedi.

Sıralamada ilk iki geçiş dört öğelik gruplarda birleştirildi. NaN ile
sırasız karşılaştırmalarda da eski sol önceliği korunur. 1024 öğenin
altında tüketilmeyen baş saklanır. Daha büyük dizide her iki baş okunur.
Türkçe i için ASCII doğrulandıktan sonra yalnız genişleyen harfte fazladan
bir bayt eklenir. Karma girdide iki baytlı karakterden sonra yeniden
blok aranır ve ASCII kuyruğu birlikte genişletilir.

## 2. Dalga 215'te C'ye en uzak on satır

Sıralama ölçütü 215 tablosundaki C/son yüzdesinin küçüklüğüdür.
43 satırın üçünde yeni ölçüm %3 eşiğini geçti. Bunlar 64 B ve 2 KiB
rastgele sıralama ile 64 B istatistik. En büyük on açığın tamamı sürüyor.

| İş | Boy | Dal tabanı → son (ns) | C (ns) | Neden ve sonuç |
|---|---:|---:|---:|---|
| Genel küme | 32768 | 106136 → 107744 | 6824 | Eşitlikle tarama, tam32 yolunda 12704 ns |
| Genel küme | 2048 | 4336 → 4336 | 560 | Eşitlikle tarama, tam32 yolunda 1196 ns |
| Tablo kurma | 2048 | 5903 → 5923 | 895,5 | Kalan, sınır ve çakışma denetimi baskın |
| Tablo kurma | 64 | 204,97 → 206,73 | 31,83 | Üç alanı sıfırlama ve üç yazım sürüyor |
| Tablo büyütme | 2048 | 8766 → 8841,5 | 1475 | İkinci kapasitede tüm dolu yuvalar yeniden yerleşiyor |
| Tablo büyütme | 64 | 278,78 → 281 | 53,27 | İkinci kurulumun sabit gideri sürüyor |
| Tablo büyütme | 32768 | 273656 → 221216 | 59776 | İşaretsiz kova sınaması, 1,24 kat |
| Tablo kurma | 32768 | 163584 → 131312 | 29224 | Negatif anahtarda ayrı dal kaldırıldı, 1,25 kat |
| JSON tamsayısı | 19 | 59,33 → 25,59 | 16,73 | Son rakamdan önce sınama, yapısal dizin yok |
| Liste birleştirme | 64 | 88,61 → 71,44 | 27,34 | Tek baytlı ayracı bir kez oku |

`benzersiz<T>` ile `grup_benzersiz` farklı işlevlerdir. Genel yol aynı
kaldı. Tam32 yolunda aralık en fazla öğe sayısıysa her değer için bir
bayt kullanılır. İlk görülme sırası ve seyrek anahtarlardaki eski yol
korunur. Ayrı kıyasta 2 KiB ve 32 KiB için sırasıyla 3522 → 1196 ve
48608 → 12704 ns. C tablosu çarpımsal karma ve bayt işareti kullanır.
KEMGU'nun dışarıdan görülen üç tam32 alanını ve anahtar mod K yerleşimini
değiştirmedim. Liste sonucunda son metne kopya sürüyor.
[Derleyici için sınırlar ve örnekler](codex226_yamalar/README.md).

## 3. Paralel işlerin karşılaştırması

[Çalışan örnekler](../../belgeler/paralel_programlama.md) girişleri,
geri çağrıları ve hata durumlarını gösterir. Ölçüm komutu
`python3 -B tests/paralel216/kiyas.py 0 6 7 8`. GCC -O3 -fwrapv ve
Clang -O3, CPU 5–9 ve 15–19. Yedi ayrı sürecin en kısa duvar süresi
ms cinsinden. Satır listeleri ve sayı girdisi süre dışında kurulur.
İşçi açma, dilim kopyası ve katılma süreye dahildir. Boy, sıraya duyarlı
özet ve toplam dört sütunda aynı. Doğruluk kapısı ayrıca her öğeyi okur.

| İş | C | OpenMP 4 | KEMGU tek | KEMGU pay 4 |
|---|---:|---:|---:|---:|
| Sıralama, 16777216 tam32 | 161,93 | 101,50 | 146,59 | 116,49 |
| Eşleme, 196608 Mandelbrot noktası | 22,14 | 10,11 | 23,55 | 8,88 |
| Sözcük sayma, 131072 satır | 4,59 | 1,41 | 9,28 | 3,64 |
| JSON, 32768 satır | 1,28 | 0,79 | 12,82 | 8,36 |

Sıralama eşiği nedeniyle bir işçi ve çağıran çalıştı. Eşleme
`esle` ile bağımsız nokta dönüşümüdür. Metin işlerinde `satir_esle`
gerçek satır dizisini alır. Girdiler aynı 16 satırı tekrarlar.
Sözcük ayraçları boşluk ve sekmedir. JSON'da C yalnız tamsayı dizilerini
strtol ile okurken KEMGU genel ayrıştırıcıyla değer ağacı kurar.

## 4. Bellek ve kâhinler

C216-004 çözüldü. 44 modül kayıtlı. İki yeni kâhin düz ve ASan ile
tahliye açık kiplerde ayrı ayrı 2004 girdi doğruladı. C216-001 panik,
C216-002 dondurulmuş başvuru ve C216-003 bellek sınırları sürüyor.
Sızıntı ölçümü hâlâ kırmızı. İşçi çıktısını çağıranda ayırmak, satır
deneyinde kalan belleği 196848 bayttan 168 bayta indirdi. Bu ölçüm
yalnız uzunluk geri çağrısı içindir. JSON ağacı gibi tahsisler eklenebilir.

## 5. Kılavuz ve ek turlar

Dört program ve beklenen çıktıları otomatik sınanıyor. Bağ kapısı için
[envanter](codex226_belgeler.tsv) eklendi. Belge 154'teki iki kapsam dışı
engel C226-004'te, lint'in Sol/Sağ hatası C226-005'te kayıtlı.
Ek turların ölçümleri ve kapıların durumu
[ilerleme kaydında](../../otomasyon/chatgpt/codex226_ilerleme.md).
