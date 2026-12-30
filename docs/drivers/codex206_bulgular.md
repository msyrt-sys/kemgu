# Dalga 206 · Kitaplık ligi

[90 ölçümden](codex206_lig.tsv) 43'ü C hızının en az %90'ına ulaştı.
Aynı koşumda taban 39 satırda bu eşiği geçti. 8 KiB ve üstünde
C'yi geçme hedefi de açık. En büyük kısa girdi kazancı 16 eşit
tam32 öğeyi karşılaştırmada, en büyük uzun girdi kazancı ise
1 MiB metinde bulunmayan bir baytın son konumunu aramada görüldü.

| Boy | Taban ≥%80 | 206 ≥%80 | Taban ≥%90 | 206 ≥%90 |
|---|---:|---:|---:|---:|
| 64 B | 12 | 15 | 12 | 13 |
| 8 KiB | 12 | 15 | 12 | 13 |
| 1 MiB | 15 | 18 | 15 | 17 |
| Toplam | 39 | 48 | 39 | 43 |

## Ölçüm

ARM64 Linux, CPU 19, Clang 18 -O3, başlangıçtaki bir dakikalık yük
14,88. `python3 -B tests/lig206/tablo206.py --yaz` aynı derleyiciyle
`522b410ae` ve güncel kitaplığı ayrı simgelerle tek ikiliye bağlar.
Üç kol her turda sırasını değiştirir. Her süreçte beş turun, sonra
beş sürecin ortancası alınır. İlk tur tek çağrıdır. Sonrakilerde salt
okunur işlerde her kola eşit sayıda, en az bir çağrı ve yaklaşık
256 KiB girdi düşer. Dosya ve yerinde değiştirme tek çağrı kalır.
İş parçacığı CPU süresine girdi kurulumu, sonuç denetimi ve bölgeyi
kapatma girmez. Çağrı içindeki ayırmalar ve dosya işlemleri girer.
Kısa, tek çağrılı işlerde saat okuma maliyetinin payı büyüktür.

TSV'deki `202_C_yüzde` tarihsel değerdir. Diğer iki yüzde aynı
koşumun C süresinin ilgili kitaplık süresine bölümünün 100 katı.
Hızlanma taban süresinin yeni süreye oranı. Aşağıda yalnız değişen
14 iş var. 42 hücreden 35'i hızlandı, ikisi eşit kaldı, beşi yavaşladı.
%90'a ulaşanlar 9'dan 13'e çıktı. 8 KiB'de yalnız karşılaştırma ve
desen derleme C'yi geçti. 1 MiB'de bunlara temel eşitlik katıldı.

| İş | 64 B × | 8 KiB × | 1 MiB × | 64 B %C | 8 KiB %C | 1 MiB %C |
|---|---:|---:|---:|---:|---:|---:|
| `json.yaz` | 5,274 | 1,343 | 1,362 | 32,37 | 59,79 | 39,08 |
| `metin.cift` | 3,740 | 2,107 | 1,277 | 19,21 | 50,83 | 37,68 |
| `metin.indeks` | 1,411 | 1,186 | 1,043 | 14,33 | 56,60 | 7,50 |
| `metin.son_indeks` | 3,605 | 2,036 | 13,261 | 60,31 | 98,19 | 95,89 |
| `metin.bul_tum` | 1,224 | 1,179 | 1,033 | 40,30 | 53,49 | 7,78 |
| `metin.degistir_ilk` | 1,064 | 1,128 | 0,998 | 27,43 | 89,73 | 52,30 |
| `metin.kod_noktalari` | 1,267 | 1,151 | 1,018 | 52,51 | 66,08 | 80,97 |
| `sirali.birlestir_sirali` | 1,858 | 1,879 | 1,594 | 89,37 | 85,71 | 92,60 |
| `obek.obek_kur` | 1,000 | 1,099 | 1,112 | 100,00 | 79,01 | 77,28 |
| `dizi.esit_mi` | 1,463 | 1,000 | 0,958 | 80,51 | 74,90 | 93,62 |
| `temel/karsilastir.dizi_esit_mi` | 1,400 | 0,996 | 1,037 | 79,37 | 77,42 | 106,87 |
| `temel/karsilastir.dizi_karsilastir` | 7,780 | 0,991 | 1,033 | 218,75 | 515,59 | 367,26 |
| `regex.derle` | 1,109 | 1,006 | 0,983 | 57,35 | 109,80 | 116,82 |
| `istatistik.ist_en_sik` | 1,008 | 1,026 | 1,019 | 55,87 | 97,40 | 95,88 |

En büyük kayıp 1 MiB `dizi.esit_mi` işinde %4,2 hız kaybı oldu.
Aynı iş 64 B'de %46,3 hızlandı. 1 MiB'de desen derleme ve ilk
değiştirme, 8 KiB'de temel eşitlik ve karşılaştırma da tabanın
altında kaldı. İlk koşumda 35 kazanç, bir eşitlik ve altı kayıp vardı.
Küçük zaman farklarının yönü her koşumda aynı kalmadı.

## 1. JSON

Kaplar anahtar, ayraç, kaçış ve basamakları sayıp sonucu tek diziye
yazar. Tam64, en küçük değer dahil, negatif tarafta bölünür. Sabit
ondalık yolunda da rakamlar doğrudan yazılır. Genel ondalıklarda
önceden 32 bayt pay ayrılır ve eski biçimleyicinin geçici metni
kullanılır. Böylece sınır değerlerin yuvarlaması değişmez. Tekil metin
kendi bayt dizisinde sondan 64 ve 16 baytlık gruplarla taranıp kayar.
Kaçış bulunursa temiz son bölüm yeniden kullanılır. Kopyalar tümüyle
kalkmadı. Kaçışlı tekil metinde ikinci dizi, kap içindeki metinlerde
bayt dönüşümleri var. Lig girdisi kaçışsız ASCII'dir. Bu işte 64 B
süresi 140,76 ns'den 26,69 ns'ye indi.

## 2. Birleştirme ve öbek

İki artan dizinin her biri belirtilen bayt sayısında. Sonuç tek
kapasite isteğiyle ayrılır. Her turda tek öğe eklenir. Eşitlikte sol
seçilir. ARM64 çıktısında iki geçerli baş arasındaki karşılaştırma
`b.gt` üretiyor. Ayrı adım değişkeniyle `csel` ve `cinc` üreten
denemede 8 KiB 8312,5 ns, taban 8246 ns oldu. 1 MiB'de 1559648 ns,
taban 1464928 ns idi. Kaybeden denemeyi almadım. Öbek alt düzeyden
başlıyor. Yaprakların ebeveynleri yalnız bir kez aşağı inebilir.
Eşit çocuklar, işaretli sıfırlar ve NaN için eski sıra korundu.

## 3. Metin

`metin.cift` ligde `indeks` ile Z31 araması. İki ve üç baytlık
desende KMP öneki ve desen dizisi kurulmaz. Uzunda ilk baytın
olmadığı gruplar atlanır, adaylarda ilk ve son bayt 16 şeritte
karşılaştırılır. Tek baytlı aramada dolu şerit maskesinden ilk bit
seçilir. `son_indeks` yokluğu kopyasız saptar. 64 bayta kadar tek
baytın ters taraması da kopyasız. İleri arama, değiştirme ve UTF-8
çözme için bütün kısa kopyaları kaldırma hedefi açık. Skaler deneme
hiz185'in vektör sayımlarını bozdu ve kod noktalarında 0,22× verdi.

Tek bayt ilk arama, tüm yerler ve değiştirmede Z sondan üçüncü
baytta. Son indeks işinde Z yok. Z31 başlangıcı sondan 33. baytta.
Tarihsel C sırasıyla `strchr`, `strrchr` veya `strstr` kullanır.
[Alternatifler](../../tests/lig206/karsilik.h) beş işin her boyunda
aynı sonucu üretmek zorundadır. `memmem` ve düz taramada NUL sonlu
girdinin boyunu bulma süreye dahildir. 8 KiB Z31 için `strstr`
152,5 ns, `memmem` 2143 ns, düz döngü 2509,5 ns, KEMGU 300 ns.
C yüzdesinde tarihsel karşılık korunur.

## 4. Eşitlik ve sıralama

16 öğeye kadar tek döngü, uzun eşitlikte artan parça için önceki
blokla örtüşen son 16 öğe kullanılır. Karşılaştırmada eşitlik
başarısızsa ilk fark ve sırasız değerler eski kuralla çözülür.
Ligde her iki girdi eşit. İlk öğede fark varsa aynı kazanç beklenmez.

## 5. Kısa girdi gideri

[Komut tablosu](codex206_komut.tsv) her işin iki boyda ve iki sürümde
ayrımını verir. `python3 -B tests/lig206/say.py` LLVM temel bloklarına
sayaç ekler. Ayırma yerel `alloca` ve ayırıcı çağrıları, kapı karşılaştırma
ve denetim akışını, başlık boy ve kapasite yardımcılarını, kopya yükleme,
saklama ve metin aktarımlarını kapsar. Geri kalanı diğer sütununda.
Her komut bir sınıfta. Sayılar makine komutu, süre veya aktarılan bayt
değildir. C çalışma zamanı gövdeleri sayılmaz.

64 B JSON kopya grubu 1220 → 143, indeks kapıları 242 → 87,
Z31 başlık gideri 870 → 31, birleştirme kapıları 1059 → 561 oldu.
En sık değer için aralık 16 öğelik gruplarla bulunuyor. Toplam
1618 → 1279. Desen derlemede ikişerli sıfırlama ile 64 B süresi
azaldı ama kopya 2598 → 2800 ve toplam 6441 → 6582 oldu. Her işte
en büyük komut grubunu azaltma hedefi sağlanmadı.

## 6. Eşlik ve kapı

`python3 -B tests/lig206/esle.py` ile altı grupta 100000'er tur,
ayrıca 1 MiB, boş girdi, bozuk UTF-8, örtüşme, blok sınırlarının iki
yanı ve dört panik denetlendi. Yeni gruplarda tohum 206, önceki
gruplarda 202. `python3 -B tests/lig206/boz.py` derlenebilen 12
bozmayı beklenen işlevdeki sonuç farkıyla yakaladı.

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig206`
tabloyu, 28 canlı komut tavanını, grup başına 1024 tur ve 1 MiB'ı,
12 bozmayı 29 saniyede doğruladı. Saat oranı kapı eşiği değildir.

## 7. Ayrılan alanlar

C202-002 ve C202-003 için `metin.birlestir*`, `metin.tekrarla` ve
`dosya.*` yalnız ölçüldü. [C206-001](codex206_yamalar/README.md)
yerel adın işlev adıyla çakışmasını gösterir. Derleyicide değişiklik
yok. Kök ve belgeler altında el ile düzenlenen belge olmadığından
[envanter](codex206_belgeler.tsv) yalnız başlık içerir.
[Koşum notu](../../otomasyon/chatgpt/codex206_ilerleme.md) kapı
sonuçlarını ve yürütülemeyen örnekleri listeler.
