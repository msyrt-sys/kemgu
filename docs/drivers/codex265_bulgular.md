# Dalga 265 · Üretilen kodun hızı
Büyük boyda KEMGU 34 işin 9'unda C'yi geçti, 7'sinde %3 içinde kaldı, 18'inde geride.
Metin farkı 2,58×, olay kuyruğu 1,21×, ses karıştırma 1,09× hızlandı.
Eski 15 programın ARM64 ve x86_64 nesneleri ayrı ayrı tabanla aynı.
Seyrek matris, FFT ve Sudoku geride. Altın sonuç kapısı yorumdaki girişler yüzünden kırmızı.

## 1. Önce ve sonra

[İlk ölçüm](codex265_taban.tsv) ve [karşılıklı son ölçüm](codex265_lig.tsv)
aynı 34 işin üç boyunu kapsıyor. T, 7bfbc5f1c görev commit'indeki
derleyici. K, ilk ölçümde T, son ölçümde güncel derleyici.
C, Clang 18 ile C11. K/C süre oranı 1'i aşınca K daha uzun sürüyor.
Aşağıdaki sayılar aynı son koşumda önde / %3 içinde / geride sırasıyla.

| Boy | T ile C | K ile C |
|---|---|---|
| Küçük | 3 / 6 / 25 | 6 / 6 / 22 |
| Orta | 6 / 3 / 25 | 6 / 5 / 23 |
| Büyük | 9 / 3 / 22 | 9 / 7 / 18 |

Yalnız üç işin makine komutu sayısı değişti. Öbür 31 işte süre
oynamalarını kazanç saymadım. Büyük boyda metin farkı ve ses C'ye
%3 içinde yaklaştı. Olay kuyruğu C'den hâlâ %26,7 uzun sürüyor.

| Büyük boy | T ns | K ns | C ns | T komut | K komut | Küçük / orta / büyük T÷K süre |
|---|---:|---:|---:|---:|---:|---|
| Metin farkı | 1313870 | 509451 | 507051 | 11218991 | 8862002 | 2,04 / 2,45 / 2,58 |
| Olay kuyruğu | 237397 | 196036 | 154708 | 3863865 | 3402379 | 1,12 / 1,12 / 1,21 |
| Ses | 9568 | 8768 | 8624 | 213051 | 196666 | 1,11 / 1,12 / 1,09 |

## 2. Makine kodunda nedenler

[Önceki](codex265_profil.tsv) ve [son](codex265_son_profil.tsv) profillerde
her iş ve boy için ARM64 komutları C ile yan yana. Beş komut sınıfı
ve yürütme adedi en yüksek sekiz komut var. Aşağıdaki gözlemler
büyük boy için. Aynı anda birden fazla fark bulunduğunda her birine
ayrı bir süre payı atamadım.

| İş | K/C süre | Farkı açıklayan gözlem |
|---|---:|---|
| kara | 1,49 | Özyinelemeli çağrı sayısı eşit. Renk ve çocuk güncellemelerinde genişlik seçimiyle birlikte 10,62 ve 4,35 milyon bellek komutu. |
| olay | 1,27 | Çağrı kalktı. Çocuk seçiminde 927023 ve 345035 koşullu dal kaldı. |
| bfs | 1,49 | Dört ardılda bellek komutu 196627 ve 196609. Dolaylı indislerdeki ek dallar baskın. |
| lcs | 1,24 | Önceki sütun koşullu yazılıyor. İşaretli genişletme azalınca da süre kazancı çıkmadı. |
| canta | 1,06 | Azalan indis ve koşullu yazma. C'nin 1,17 milyon dalına karşı 2,34 milyon. |
| huffman | 1,31 | İki kuyruğun bellek yükü yakın. Kaynak seçimi ve erişimde 169231 ve 92806 dal. |
| adler | 1,49 | C işaretsiz kalanda umull ve lsr kullanıyor. K'de smull sonrası işaret düzeltmesi var. Girdi tam32, negatif de olabilir. |
| sanal | 1,12 | Eşleşme iki tarafta da karşılaştırma ağacı. Maskeli yazmaç erişiminde K ek cmp ve b.hs yürütüyor. |
| ifade | 1,09 | Rakam taramasında 61340 ve 41928 bellek komutu. |
| sozcuk | 1,04 | Benzer yük sayısıyla harf ve sayı döngülerinde 255403 ve 175529 dal. |
| markdown | 1,12 | Uzayan çıktıdaki etiket yazımları ve dallar. Toplam komut oranı 1,03, süre farkının tümü ayrışmadı. |
| arama | 1,07 | KMP geri adımında önek ve metin dizileri. K'de yaklaşık iki kat dal. |
| fft | 1,62 | Kelebek başına ardışık reel ve sanal indisler, cmp ve b.hs çiftleri. Kesirli sıra sabit. |
| seyrek | 2,56 | Satır sonu, sütun ve dolaylı yükler. Başlık eni seçimi iç döngüde kalıyor. C265-001. |
| karar | 1,48 | Özellikten çocuk seçimine kadar bellek komutu farkı 22, koşullu dal farkı 409609. |
| sudoku | 1,52 | İki tarafta 40691 çağrı. Maske ve tahta başlıklarını yeniden okuma, öğe eni seçimi ve geri yazmalar. |
| satranc | 1,07 | Işın taramasında maske, boş göz ve durma koşulu. Dörtlü açmanın etkisi boya bağlı. |
| carp | 1,33 | Basamak başına öğe eni seçimleri, sonuç yükü, işaretli bölüm ve kalan. C'de yardımcı çağrısı yok. |

B-ağacı, LZ4, CRC, metin farkı, bulanıklaştırma, ses ve LU büyük
boyda %3 içinde. C'de LZ4 için 2049 dış kopya çağrısının içi sayaca
girmiyor. Öncelik kuyruğu, LRU, en kısa yol, topolojik sıra, CSV,
Sobel, kümeleme, parçacıklar ve yaşam oyunu bu koşumda önde.

Bu ligde metin işleri tam32 dizileriyle yazılmış. Sıcak yolda KEMGU
metin tahsisi, yapı kopyası ya da kapanış çağrısı yok. Dolayısıyla
bu üçüne hız payı atfetmedim. Ayrıca eski ligdeki yapı taşıyan ağaç
ve üç ayrı korpusta metin sayacı, metin birikimi ve kapanışın
konak IR'ı tabanla aynı çıktı. Veri düzeni sabit tutuldu. Başlık
enini koşulsuz dört varsaymak dar dizilerde geçerli olmaz.

## 3. Üç genel kural

[Aday deneyinde](codex265_aday.tsv) H gömme ipucu, F boş dönen
yardımcının bütün çağrılarında zorunlu gömme, T iç sayacın son artışı,
M lig217 kırpma deneyi. Her kolda 71 tekrar. Son kod daha dar koşullarla
[doğrudan derleyicide](../../selfhost/codegen.kem) uygulanıyor.

1. Kapalı üst sınırlı artan tam32 sayacında var olan hızlı kopya
   son adımın da sarmadığını 64 bitte sınar. İç döngüde doğrudan
   dizi ataması varsa yalnız son toplama `add nsw` olur. Dizi
   sınamalarının yeri, sayısı ve yavaş kopya korunur. Sayaç ve
   sınır yerel, işaretli ve adressiz olmalı. Adım pozitif sabit.
   Metin farkında önceki göz yazmaçta kalıyor. [Koşullu yazma
   denemesi](codex265_kosullu.tsv) küçük ve orta LCS'yi yavaşlattı.
2. Döngü içinde tek atamalı `x > c` veya `x < c` kolu aynı x'e aynı
   sabiti yazıyorsa karşılaştırma ve `select` üretilir. Diğer kolda
   eski değeri yazmak yalnız adresi alınmamış yerelde güvenli.
   İki kırpma birleşmez, kaynak sırası korunur. Ses işinde 16384'er
   vektör smin ve smax çalıştı.
3. Döngüden doğrudan çağrılan, boş dönen, tek döngülü ve en çok 96
   gövde düğümlü yaprakta en az iki sabit argüman varsa yalnız çağrı
   yerine `alwaysinline` gelir. Diğer çağrı yerleri ve dönüş düzeni
   korunur. H çağrıyı kaldırmadı. F büyük öncelik kuyruğunu
   hızlandırmadı. Son durumda olay işinde 16384 çağrı kalktı,
   değişken boylu öncelik kuyruğunda 16384 çağrı kaldı.

Kurallar çıplak hedef, gizli değer veya gerçek zaman niteleyicisi
olan birimde etkinleşmez. Kapanış gövdesi, küresel sayaç ve küresel
kırpma hedefi dışarıda. Yeni ayrıklık varsayımı, kesirli işlem,
bölge değişikliği ya da sınır denetimi değişikliği yok.

## 4. Koruma ve gerileme

[Korpus](../../test/cg_korpus/cg_lig265.kem) ve [kısa kapı](../../tests/lig265/denetle.py)
üç olumlu üretim izini, değişen sınırı, çift atamayı, kapanışa giren
değeri ve tek koşulu değişen altı ikizi sınar. [C kâhini](../../tests/lig265/kahin.c)
aynı ve ayrı dizilerde mod 2³² hesaplıyor. İki kolda toplam 200000
girdi ve 68 panik izi. En büyük tam32 üst uçlu örnekte yavaş kopya
gerekiyor. İlk geçersiz indis, panik metni ve o ana kadar yazılan tüm
öğeler denetleniyor. Korpus -O0 ve -O3'te 42, bozulan eşikte 3 verdi.
Üç bağımsız [tohum bozması](../../tests/lig265/boz.py) yalnız ilgili
üretim izini düşürdü. Değişmemiş taban üç kontrolde de kırmızı.

[Eski 15 işin nesneleri](codex265_eski.tsv) iki derleyicinin barındırılan
IR'ından üretildi. ARM64 Linux için -mcpu=native, x86_64 Linux için
-march=x86-64 kullanıldı. 30 nesnenin tamamını bayt bayt karşılaştırdım.
ARM64'te ayrıca 45 çıktıyı sınadım. x86_64'te bu 15 iş için
yerli süre veya çalışma sonucu yok. Altın aracındaki x86_64 QEMU
koşumları farklı programlara ait. Çıplak ARM64, x86_64-none ve Windows
x86_64 hedeflerinde 21 kaynağın IR'ı ayrı karşılaştırıldı.

## 5. Ek havuz ve kalanlar

İlk büyük boyda en geride metin farkı, seyrek matris ve FFT vardı.
Son tabloda Sudoku metin farkının yerini aldı. Her iki üçlüyü de
[ikinci](codex265_tur2.tsv) ve [üçüncü](codex265_tur3.tsv) tura aldım.
Her boyda 91 tekrar. Tablodaki oran K süresinin deney süresine bölümü.

| İş | İç döngüyü iki aç | Dört aç | 64 bayt hizala | Boyutu gözet |
|---|---:|---:|---:|---:|
| Seyrek matris | 1,005 | 1,064 | 0,994 | 0,967 |
| FFT | 0,993 | 1,003 | 0,997 | 0,962 |
| Sudoku | 1,061 | 1,027 | 1,024 | 1,065 |
| Metin farkı | 1,018 | 1,023 | 1,009 | 1,005 |

[Dokuz dönüşümlü ölçümde](codex265_tekrar.tsv) her çiftin iki
kolunda 81 tekrarın en küçüğü alındı. Ortanca, dokuz çiftin
oranlarının ortancası. D iki, U dört açma isteği. R yalnız özyinelemeli
işlevlerde optsize. Büyük seyrek matriste U 1,038×, Sudoku'da D 1,012×
ve R 1,037× kaldı. FFT'nin büyük boyunda iki açma da %1'in altında.
Örneğin satrançta U 1,159× verdi, ama aynı genel kural
[önceki ligde](codex265_ac_eski.tsv) Floyd'u 55,8 milyondan 241,6
milyon komuta çıkardı. İkili açmada da 243,0 milyon. LLVM bazı
döngüleri açamadığını bildirdi. Bu istekler ürüne eklenmedi.

[C265-001 ve C265-002](codex265_yamalar/README.md) sırasıyla seyrek
satırın hiç seçilemeyen hızlı kolu ve araçta yorum içindeki giriş
adının program sayılması. İkisi de bu dalganın değişiklik izni dışında.
[İlerleme notu](../../otomasyon/chatgpt/codex265_ilerleme.md) resmî
kapıları ayrı listeler. Kök veya belgeler altında elle yazılan genel
belge yok, [envanter](codex265_belgeler.tsv) yalnız başlık içeriyor.

## 6. Yineleme

ARM64 Linux, CPU 19, Clang 18, -O3 ve -ffp-contract=off.
İlk ölçümde bir dakikalık yük 13,85, sonda 14,80. Ortak girdi ve
çıktı kâhini Dalga 217'den. Süre CLOCK_MONOTONIC ile bir ısınma
sonrasında en küçük değer. Girdi hazırlığı, sıfırlama ve karşılaştırma
süre dışında. Ayrı sayaçlı kopya, ARM64 temel blok uzunluğu ile
çalıştırılma sayısının çarpımını topluyor. Dış kitaplık ve çalışma
zamanı gövdeleri bu toplama dahil değil. 41 tekrarlı ilk ölçüm
C11 yanında C++20 ve yerli C'yi de içeriyor. Sonda 81 tekrar,
aynı derleme bayrakları ve dönüşümlü kol sırası kullanıldı.

Aşağıdaki TABAN, değişiklikten önce saklanan derleyici. İlk komut
taban ağacında, kalanı yeni derleyici kurulduktan sonra çalışır.
DIZIN değişkenine olcum.py'nin standart hataya yazdığı dizini verin.

```sh
/home/msyrt/sinirli.sh python3 -B tests/lig217/olc.py --tur 41
/home/msyrt/sinirli.sh python3 -B tests/lig265/olcum.py "$TABAN" build/kemgu
python3 -B tests/lig217/profil.py "$DIZIN"
/home/msyrt/sinirli.sh python3 -B tests/lig265/ek.py "$DIZIN/K.ll" 2
/home/msyrt/sinirli.sh python3 -B tests/lig265/ek.py "$DIZIN/K.ll" 3
/home/msyrt/sinirli.sh python3 -B tests/lig265/tekrar.py "$DIZIN/K.ll"
/home/msyrt/sinirli.sh python3 -B tests/lig265/ac_eski.py
/home/msyrt/sinirli.sh python3 -B tests/lig265/eski.py "$TABAN" build/kemgu
/home/msyrt/sinirli.sh python3 -B tests/lig265/boz.py "$TABAN"
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig265
```
