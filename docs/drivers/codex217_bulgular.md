# Dalga 217 · 34 iş, üç boy, dört derleme
KEMGU büyük boyda C'ye karşı 8 işte önde, 5 işte %3 içinde, 21 işte geride.
En büyük süre farkları seyrek matriste 2,61×, metin farkında 2,58× ve FFT'de 1,59×.
Giriş denetimli IR kopyaları aynı işlerde sırasıyla 2,12×, 2,54× ve 1,54× hızlandı.
Derleyici değişmedi. Öncelik, metin farkındaki sayaç için taşmama kanıtı.

## 1. Önce ve sonra

Önceki 15 programın yerine bu ölçümde [34 ayrı iş](../../tests/lig217/)
var. Görevde birlikte sayılan CRC ve Adler de ayrıldı. Eski ligle aynı
girdiler kullanılmadığı için iki ligin kazanma sayılarını hız değişimi
olarak karşılaştırmıyorum. [Tam tablo](codex217_lig.tsv) her giriş için
dört süre, dört tepe bellek, dört komut sayısı ve dokuz oran içerir.

| Rakip | Küçük | Orta | Büyük | Toplam |
|---|---|---|---|---|
| C11 | 6 / 4 / 24 | 8 / 3 / 23 | 8 / 5 / 21 | 22 / 12 / 68 |
| C++20 | 4 / 7 / 23 | 7 / 4 / 23 | 6 / 6 / 22 | 17 / 17 / 68 |
| C11 yerli | 4 / 3 / 27 | 7 / 4 / 23 | 8 / 4 / 22 | 19 / 11 / 72 |

Hücre sırası KEMGU önde / %3 içinde / geride. Yavaş olanın süresi
hızlı olanın en az 1,03 katıysa fark sayıldı. K, C, CPP ve N sırasıyla
KEMGU, C11, C++20 ve C11 -march=native. K/C oranı 1'i aşınca
KEMGU daha fazla süre, komut veya bellek kullanmıştır.

[İkinci tur](codex217_tur2.tsv) ve [üçüncü tur](codex217_tur3.tsv)
büyük K/C süre oranında en gerideki üç işi yeniden ölçüyor. Her turda
41 tekrar var. İkinci turda kanıtın bedeli hariç, üçüncüde giriş
denetimi ve gerektiğinde eski kola geçiş kodu dahil. Aşağıdaki ns
değerleri üçüncü turda aynı koşumdan. P yalnız geçici kopya.

| İş | İkinci tur | K ns | P ns | C ns | K/P süre | K/P komut |
|---|---:|---:|---:|---:|---:|---:|
| Metin farkı | D 2,59× | 1275627 | 502725 | 503540 | 2,54× | 1,27× |
| Seyrek matris | RG 2,48× | 129313 | 60944 | 50321 | 2,12× | 3,00× |
| FFT | STB 1,59× | 202593 | 131185 | 126769 | 1,54× | 2,17× |

Ön denetimli metin farkı C ile %3 içinde. Seyrek çarpım hâlâ C'den
%21,1 daha uzun sürüyor. Sütunları baştan doğrulamak ek bellek
geçişi gerektiriyor. FFT'de fark %3,5. Bu sonuçlar üç özel giriş
sözleşmesinin maliyetini gösteriyor. Ürüne aktarılabilecek koşullar
[on bir öneri ve küçük örneklerde](codex217_yamalar/README.md).

## 2. İş bazında nedenler

[ARM64 dökümü](codex217_profil.tsv) her boyda K ve C için yan yana
en sık sekiz komutu, çağrı, koşullu dal, karşılaştırma ve bellek
komutlarını verir. [İlk IR tablosu](codex217_ir.tsv) 11 tekrarlı,
[ayrıştırma](codex217_ince.tsv) 15 tekrarlı, [ek kontrol](codex217_ek.tsv)
17 işte 31 tekrarlı. Her tabloda yeni bir K ölçümü var. Deney
oranları kendi tabanına göre. Birleşik deneyi tek etkiden ayırdım.
Süre kısalmadıysa komut azalması tek başına hız kazanımı sayılmadı.

| Kod | Geçici IR değişikliği |
|---|---|
| S, R, W | Yardımcıdaki indis sınırını iki yönde, yalnız okumada veya yalnız yazmada doğru varsay |
| G, V, Z | Genel erişimde öğe enini, dış döngüde genişlik koşulunu veya başlığın boş olmadığını varsay |
| H, Y | Başlık alanlarını veya doğrudan okunan x ve y girdilerini değişmez varsay |
| T, D, E | tam32 toplama, çıkarma, çarpmada veya yalnız +1 ya da −1 işleminde işaretli taşma yok |
| A | Doğrudan veri erişimlerinde ayrı dizilere ayrık LLVM kapsamları ver |
| U | Negatif olmayan pay ve pozitif bölen için işaretsiz bölme ve kalan |
| B | Kanıtlı pozitif aralıktaki yardımcı indislerinde işaret genişletme |
| J | Son atama başlık koşulunu yanlış kılıyorsa doğrudan çık |
| I, F | Erişim yardımcılarını veya void yaprak yardımcısını satır içine al |
| M | İki sınırla kırpmayı min/max içsellerine indir |

İşaretler [deney betiğinde](../../tests/lig217/deney.py) üst üste
uygulanabilir. Bunlar kapalı test girdilerinde tavan denemeleridir.
Derleyicinin dışarıdan gelen tüm diziler için böyle varsayımlar
yapması güvenli olmaz. Aynı komut sayısıyla ilgisiz bir koldaki süre
değişimini neden saymadım. Özellikle ayrıştırma koşumunda B-ağacı ve
kırmızı-siyah ağacın büyük tabanları yaklaşık iki kat uzadı.

Aşağıdaki süre oranları küçük / orta / büyük K/C, iki basamağa
yuvarlanmıştır. Bulgulardaki deney büyük boydadır, başka boy
kullanıldıysa belirtildi. Sayılar lig çıktısına bağlıdır.

| İş | K/C süre | Sıcak yol ve deney |
|---|---|---|
| B-ağacı (`bagac`) | 1,36 / 0,88 / 1,08 | Dört çocuklu dolu ağaçta arama. K'de 3,27 milyon, C'de 2,09 milyon koşullu dal. S küçükte 1,07×, büyükte 1,01×. J ile son atamadan doğrudan çıkış 1,04×. |
| Kırmızı-siyah ağaç (`kara`) | 1,72 / 1,76 / 1,42 | LLRB ekleme ve arama. Aynı çağrı sayısında fazladan öğe eni seçimi. G 1,18×, S 1,36×. |
| Öncelik kuyruğu (`oncelik`) | 1,99 / 1,22 / 0,71 | İkili min öbeğinde indir çağrısı ve çocuk sınırları. S 1,13×. C++ standart öbeği büyük boyda K'den 1,23× hızlı. |
| Olay kuyruğu (`olay`) | 1,45 / 1,37 / 1,44 | 256 kaynağı yeniden zamanlarken C sabit boyu görüyor. F ile 16384 çağrının gömülmesi 1,11×. |
| LRU (`lru`) | 0,55 / 0,87 / 1,01 | 128 kayıt, çift bağlı liste. C'ye göre kayıp yok. Küçükte N ile fark sınırda. Z daha az komutla yavaşladı. |
| BFS (`bfs`) | 1,71 / 1,68 / 1,26 | Dört ardılda dolaylı uzaklık erişimi. Yaklaşık aynı bellek komutunda 311299 ve 81920 koşullu dal. S 1,39×. |
| En kısa yol (`yol`) | 0,90 / 0,77 / 0,71 | Yoğun Dijkstra. K 2,48 milyon, C 3,10 milyon komut. Üç boyda da K önde. |
| Topolojik sıra (`topo`) | 1,03 / 1,06 / 0,75 | Kahn kuyruğunda giriş derecesine dolaylı erişim. R ortada 1,10×, büyükte 0,62×. Genel kazanç yok. |
| Ortak alt dizi (`lcs`) | 1,34 / 1,33 / 1,19 | Önceki satır gözü için ek karşılaştırma ve değişmeyen girişin yeniden yüklenmesi. A 1,03×, ST 1,21×. İki etki birlikte. |
| Sırt çantası (`canta`) | 1,18 / 1,18 / 1,22 | Azalan indis. R küçükte 1,20×, büyükte 0,96×. Yalnız STYB büyük kaybın önemli kısmını kapattı. C217-010 açık. |
| Huffman (`huffman`) | 1,38 / 1,34 / 1,44 | İki sıralı kuyruktan birleşme ağırlıkları. R 1,27×, S 1,43×. Tam bit akışı kodlaması kapsam dışı. |
| LZ4 blok açma (`lz4`) | 1,06 / 1,02 / 1,03 | Kısa sabit kopya ve örtüşen eşleşme. R küçükte 1,05×. C'deki 2049 memcpy çağrısının içi sayaç dışında, süre içinde. |
| CRC-32 (`crc`) | 1,00 / 1,00 / 1,02 | Tablo okuma denetimi. S ile komut azalsa da 1,02× eşik altında. |
| Adler-32 (`adler`) | 1,48 / 1,48 / 1,44 | İki kalanın işaret düzeltmesi. U 1,49×. |
| Baytkod (`sanal`) | 0,99 / 0,84 / 1,07 | Dört yazmaçlı sekiz işlem. Maskeli hedef indisinin yazım sınırı. W 1,12×. |
| İfade ayrıştırma (`ifade`) | 1,12 / 1,11 / 1,06 | Onluk sayılar, çarpma önceliği ve toplama. R 1,14×. K bir rakamı yeniden yüklüyor. |
| Sözcüksel çözümleme (`sozcuk`) | 1,11 / 1,04 / 1,04 | ASCII ad, sayı ve noktalama. K ve C'nin yük sayıları yakın. S 1,04×. |
| CSV (`csv`) | 0,67 / 0,64 / 0,63 | Tırnak, virgül, kaçış ve boş alanlar. K 946721, C 1101055 komut. K önde. |
| Markdown → HTML (`markdown`) | 1,19 / 1,12 / 1,13 | Başlık, paragraf, vurgu ve kaçışlar. Etiket yazımı W 1,14×, S 1,22×. |
| Metin farkı (`fark`) | 2,15 / 2,49 / 2,58 | Levenshtein uzaklık satırı. P 2,54×. Önceki göz yazmaçta taşınıyor. |
| Dizgi arama (`arama`) | 1,06 / 1,08 / 1,02 | Örtüşmeli KMP geri adımında önek sınırı. R ortada 1,06×. Büyükte C ile %3 içinde. |
| Bulanıklaştırma (`bulanik`) | 1,17 / 1,01 / 0,99 | 3 × 3 kutu. Pozitif toplamın dokuzla bölünmesi U küçükte 1,05×, büyükte 1,07×. |
| Sobel (`sobel`) | 0,95 / 0,91 / 0,88 | İki yönde mutlak gradyan toplamı. C'ye karşı üç boyda K önde. Küçükte CPP farkı bir saat adımı düzeyinde, neden ayrışmadı. |
| Ses karıştırma (`ses`) | 1,00 / 1,05 / 1,11 | İki kanal, 16 bit kırpma. İki vektör seçimini min/max ile birleştiren M 1,06×. |
| FFT (`fft`) | 1,78 / 1,81 / 1,59 | İkili kelebek. R 1,32×, W 1,15×. Giriş denetimli P 1,54×. |
| Seyrek matris (`seyrek`) | 2,76 / 2,76 / 2,61 | CSR matris ve vektör. R 2,00×, W 0,99×. Dolaylı okuma denetimi baskın. |
| LU (`lu`) | 1,42 / 1,17 / 1,04 | Köşegeni baskın matriste yerinde çarpanlara ayırma. Satır adresinde taşmama T 1,19×. |
| K-means (`kume`) | 1,23 / 1,21 / 0,89 | Sekiz merkez, altı Lloyd adımı. Küme toplamına dolaylı yazım W ortada 1,04×. Büyükte K önde. |
| Karar ağacı (`karar`) | 1,47 / 1,49 / 1,49 | Sekiz seviye. Özellik indisi için üç cmp/b.hs çifti. R 1,29×. |
| Parçacıklar (`parcacik`) | 0,87 / 0,82 / 0,82 | Yerçekimi ve duvardan yansıma, 32 adım. A daha fazla komut üretti ve yavaşladı. |
| Yaşam oyunu (`yasam`) | 0,94 / 0,93 / 0,92 | Bir kuşak, ölü kenar. Üç boyda da K önde. S 0,98×. |
| Sudoku (`sudoku`) | 1,73 / 1,51 / 1,53 | 9 × 9 bit maskeli geri izleme. İki tarafta da 40691 çağrı. S 1,15×, G 1,09×. |
| Satranç hamleleri (`satranc`) | 1,28 / 1,25 / 1,05 | At, fil, kale ve vezirin sözde yasal hamleleri. R ortada 1,28×, büyükte 0,91×. Büyükte doğrudan çıkış J 1,07×. |
| Büyük tam sayı (`carp`) | 1,44 / 1,39 / 1,32 | 10000 tabanında okul çarpımı. Sonuç gözü sınırı W 1,34×, pozitif bölüm ve kalan U 1,26×. |

### Boya duyarlılık

[61 tekrarlı ek ölçüm](codex217_tekrar.tsv) on işte üç boyu dört
derleme kolu ve yedi deneyle yeniden karşılaştırdı. Sırt çantasında
STY → STYB ile işaret genişletme tek başına 319556 → 271043 ns
ve 6251834 → 5669235 komut verdi. İlk ek ölçümde de bu adım
1,18× idi. Yalnız sınır kaldırmayı uygulamak ters etki yaptı.
LRU'nun küçük boyunda yerli C farkı tekrarlanmadı.

[Çıkış deneyi](codex217_cikis.tsv) B-ağacı ve satrançta beş geri
kenarı ayırdı. J ile küçük, orta, büyük B-ağacı sırasıyla 1,17×,
1,15×, 1,04× hızlandı. Büyük satrançta S komutları 1,28× azalttı
ama süreyi kısaltmadı. Tek başına J ile 233091 → 216834 ns,
JS ile 213170 ns ölçüldü. C aynı koşumda 212194 ns idi. Önceki
denemede tek başına J satrançta 1,025× kaldı. Bu işte etki yük ve
kod yerleşimine duyarlı.

## 3. Ölçümü yineleme

ARM64 Linux, Clang 18.1.3, görev tabanı b8b5622eb. Saatli kopyalar
taskset ile CPU 19'a sabitlendi. İlk yük ortalaması 19,19. Girdi ve
sıfırlanmış çalışma alanları ortak. Dizi başlığına erişim süreye
dahil. Bellek tahsisi, girdi üretimi, kopyaların geri yüklenmesi ve
çıktı eşliği saat dışında. Bir ısınmanın ardından CLOCK_MONOTONIC ile
11 ölçümün en küçüğü kullanıldı. Kol başlangıcı iş ve boyla dönüyor.
Tepe bellek her ayrı sürecin /proc/self/status VmHWM değeri.
Beklenen sonuç ve önceden ayrılmış diziler de buna dahil. Küçük
farklar yük ve sayfa yerleşiminden etkileniyor.

Tüm kollarda -O3 ve -ffp-contract=off. C11 ayrık işaretçiler,
C++20 std::span kullanır. İki dilin bağımsız derlemeleri
[ortak gövdeden](../../tests/lig217/karsilik.h) gelir. C++ öbek,
kopyalama, metin görünümü ve sınırlandırmada standart kitaplığı da
kullanır. Bayt değerleri tüm kollarda birer tam32, LU ve FFT öğeleri
kesirli64. Grafik, metin, görüntü ve sayı boyları tablodaki n
sütunundadır. Karelerde kenar, Sudoku ve satrançta tahta sayısı,
metinde girdi uzunluğu, FFT'de örnek sayısı kullanılır.

[Python kâhini](../../tests/lig217/girdi.py) tohum 217, 218 ve 219 ile
aynı ikili paketi üretir. Tüm sonuçlar her tekrarda uzunluk ve içerik
olarak karşılaştırılır. Tablodaki FNV-1a 64 özeti yalnız çıktı baytlarını
tanımlar. Örneğin Huffman'da bütün birleştirme ağırlıkları, LZ4'te açılan
dizi, FFT'de bütün reel ve sanal öğeler, ağaçta derinlik ve renk, satrançta
hamlelerin sırası karşılaştırılır. Desenler ve dosya biçimleri belirtilen
altkümeleri kapsar. Ölçüm işlevleri dış girdiye açık kitaplık API'leri değildir.

perf izni kapalı. [Sayaç](../../tests/lig217/olc.py) Clang'ın ürettiği
aynı assembler dosyasından ikinci kopya kurar. Etiket ve kontrol
aktarımları blok sınırıdır. Blok uzunluğu ile çalıştırılma sayısı
çarpılır. Yalnız iş ve o derleme birimindeki yardımcıların yürütülen
ARM64 komutları sayılır. Dış kitaplık, çalışma zamanı, sayaç ve ölçücü
kodları sayılmaz. Bu sayı donanımın emekli komut sayacından gelmez.
Kısa kapı ayrıca Dalga 195'in optimizasyon öncesi LLVM sayacını kullanır.
Her iki tavan da küçük boydaki sayıya %10 pay eklenerek hesaplandı.

```sh
make -j2 build/kemgu build/kdl_runtime.o
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig217
/home/msyrt/sinirli.sh python3 -B tests/lig217/olc.py > build/lig217.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/deney.py > build/ir217.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/deney.py --kollar R W D E M B ST SG SA STA --tur 15 > build/ince217.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/deney.py --kollar Y SY STY STYB V Z VZ SGVZ --isler canta satranc topo lz4 sobel lru bagac kara oncelik olay kume arama lu ses seyrek fark fft --tur 31 > build/ek217.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/deney.py --isler seyrek fark fft --kollar R RG RGZ D DA SD STB SGTB --tur 41 > build/tur2.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/koruma.py > build/tur3.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/tekrar.py > build/tekrar217.tsv
/home/msyrt/sinirli.sh python3 -B tests/lig217/cikis.py > build/cikis217.tsv
```

Ölçüm betikleri ilk satırda çalışma dizinini stderr'e yazar.
`python3 -B tests/lig217/profil.py DİZİN` ilk koşumdan komut dökümünü
yeniler. `python3 -B tests/lig217/tablo.py` kayıtlı oranları ve sayıları
çapraz denetler. Kısa kapı kalıcı ölçüm dosyalarına yazmaz.

## 4. Kalan işler

Metin farkındaki kazanımın genellenmesi için geri kenardaki son
artışa kadar taşmama kanıtı gerekli. Seyrek veri için ön tarama bedeli
ayrı ölçülmeli. B-ağacı ve satrancın büyük boyunda
doğrudan çıkışın yararı değişken. Sırt çantasında indis genişletmenin
kazancı diğer üç kanıtın varlığına bağlı.
Sobel'in küçük C++ farkı ve LRU'nun küçük yerli C farkı yeniden ölçüme
duyarlı. Aynı komut sayısı her koşumda aynı süreyi vermedi.
Bu işleri doğrulanmış derleyici kazançlarına katmadım.
[Kapı sonuçları ve başarısız ilk denemeler](../../otomasyon/chatgpt/codex217_ilerleme.md)
ayrıca kayıtlı.
