# Dalga 225 · 34 işte KEMGU ve C11
Büyük boyda 11 iş C'den hızlı, 11 iş %3 içinde, 12 iş geride. 28 hedefine 6 iş kaldı.
İlk tabanda 16/34, son koşumun taban ölçümünde 15/34, yeni üreticide 22/34.
En büyük hızlanmalar metin farkında 2,45×, seyrek matriste 2,12×, Adler'de 1,47× ve FFT'de 1,38×.
Eski 15 programın 45 ölçümü değişmedi. Lig198 çift kayıtta, lint eski tuş kalıbında duruyor.

## Ölçüm

30 Aralık 2026, Linux ARM64, Clang 18.1.3. [İlk ölçüm](codex225_once.tsv)
31 tekrar, [son ölçüm](codex225_son.tsv) 81 tekrar. T, h0/k119-onar
üreticisi. K yeni üretici, C aynı girdiyi işleyen C11. İlk tabloda
K tabanı gösterir. Son ölçümde kolların sırası her boyda dönüyor.
Aynı işlemciye sabitlenmiş sürelerin en küçüğü kullanıldı. Zamanlama
dışında ayrı kopyada yürütülen ARM64 komutları sayıldı. Bellek sütunu
KiB. Üç boyda 102 girdinin karma değerleri ve tabanın komut sayıları
ilk ölçümle eşleşti. Ölçüm için eski derleyiciden kurulan yeni üreticinin
lig IR'ı, tohumdan kurulan teslim ikilisiyle bayt bayt eşleşti.

| Boy | İlk taban | Son turda taban | Son turda yeni |
|---|---:|---:|---:|
| Küçük | 3 / 4 / 27 | 4 / 3 / 27 | 8 / 6 / 20 |
| Orta | 4 / 2 / 28 | 6 / 0 / 28 | 8 / 4 / 22 |
| Büyük | 11 / 5 / 18 | 10 / 5 / 19 | 11 / 11 / 12 |

Sıra önde, yakın, geride. Yakın aralık 0,97 ≤ K/C ≤ 1,03.
Sınıflandırma yuvarlamadan önce yapıldı. Çarpım 1,02994 ile sınırda.
Aynı komut sayısında da süre oynuyor. Örneğin yaşamda 299302 ve
340007 ns görüldü. Değişmeyen makine kodundaki süre farklarını ve
%3 altındaki farkları kazanç saymadım.

## Büyük boyda aynı turdaki süreler

T/K birin üstündeyse yeni üretici daha hızlı. Son sütun aynı oranın
ARM64 komut sayısı karşılığı. Süreler nanosaniye cinsinden.

| İş | T | K | C | T/K | K/C | Komut T/K |
|---|---:|---:|---:|---:|---:|---:|
| bagac | 2606277 | 2589093 | 2541764 | 1,007 | 1,019 | 1,000 |
| kara | 3253955 | 2684791 | 2137196 | 1,212 | 1,256 | 1,387 |
| oncelik | 429497 | 425657 | 610316 | 1,009 | 0,697 | 1,000 |
| olay | 200773 | 180900 | 138947 | 1,110 | 1,302 | 1,136 |
| lru | 52401 | 52785 | 55953 | 0,993 | 0,943 | 1,000 |
| bfs | 37168 | 36689 | 26481 | 1,013 | 1,385 | 1,000 |
| yol | 119010 | 117618 | 168051 | 1,012 | 0,700 | 1,000 |
| topo | 46721 | 46321 | 57313 | 1,009 | 0,808 | 1,000 |
| lcs | 476938 | 508859 | 386488 | 0,937 | 1,317 | 1,000 |
| canta | 301047 | 241557 | 277270 | 1,246 | 0,871 | 1,070 |
| huffman | 18608 | 17360 | 13184 | 1,072 | 1,317 | 1,000 |
| lz4 | 41345 | 41344 | 48273 | 1,000 | 0,856 | 1,000 |
| crc | 117762 | 117779 | 117794 | 1,000 | 1,000 | 1,000 |
| adler | 184851 | 125763 | 123666 | 1,470 | 1,017 | 1,454 |
| sanal | 324823 | 293958 | 288854 | 1,105 | 1,018 | 1,261 |
| ifade | 18593 | 19809 | 17856 | 0,939 | 1,109 | 1,000 |
| sozcuk | 32096 | 31009 | 30000 | 1,035 | 1,034 | 1,000 |
| csv | 28753 | 28417 | 44177 | 1,012 | 0,643 | 1,000 |
| markdown | 34657 | 31328 | 30913 | 1,106 | 1,013 | 1,075 |
| fark | 1190137 | 484826 | 482457 | 2,455 | 1,005 | 1,266 |
| arama | 205748 | 200180 | 201061 | 1,028 | 0,996 | 1,000 |
| bulanik | 38545 | 38961 | 39889 | 0,989 | 0,977 | 1,000 |
| sobel | 34929 | 34960 | 38417 | 0,999 | 0,910 | 1,000 |
| ses | 9008 | 7488 | 7776 | 1,203 | 0,963 | 1,167 |
| fft | 185156 | 133747 | 115155 | 1,384 | 1,161 | 1,778 |
| seyrek | 119234 | 56242 | 47937 | 2,120 | 1,173 | 3,935 |
| lu | 66705 | 66129 | 65026 | 1,009 | 1,017 | 1,000 |
| kume | 619517 | 610652 | 675998 | 1,015 | 0,903 | 1,000 |
| karar | 154803 | 153795 | 104770 | 1,007 | 1,468 | 1,000 |
| parcacik | 560316 | 563963 | 567500 | 0,994 | 0,994 | 1,000 |
| yasam | 299302 | 340007 | 359192 | 0,880 | 0,947 | 1,000 |
| sudoku | 274789 | 233380 | 180788 | 1,177 | 1,291 | 1,170 |
| satranc | 218228 | 220612 | 202820 | 0,989 | 1,088 | 1,000 |
| carp | 549883 | 426537 | 414137 | 1,289 | 1,030 | 2,999 |

## On bir bulgunun kararı

[Taban tavan deneyi](codex225_tavan.tsv), [ilk üç kural](codex225_uc.tsv)
ve [ara ölçüm](codex225_ara.tsv) ayrı. Aşağıdaki kazançlar son turda
T/K. Kural seçimi işlev adına, lig boyuna veya beklenen çıktıya bakmıyor.

| Bulgu | Karar ve kanıt | Büyük boy |
|---|---|---:|
| C217-001 | Satırda koşulsuz yazma, tek son adım ve iki işaretli uç. Yalnız kanıtlanan son artışa nsw. | fark 2,45× |
| C217-002 | Uçları ve dolaylı indisleri tara. Her yazma ile iki yönde veri aralığı ayrıklığını sor. | seyrek 2,12× |
| C217-003 | İki tek atamalı ara indis için ara işlemler dahil alt ve üst sınır. Adres geniş, kesirli işlemlerin sırası aynı. | fft 1,38× |
| C217-004 | Kalan zincirinde ilk değerler, bölenler ve tüm ilk terimler toplamın taşmayacağını gösterirse urem. | adler 1,47× |
| C217-005 | [Kuyruk başlarına iki adım pay verme](codex225_kuyruk.tsv) 521402 → 581496 komut ve 17873 → 18961 ns. Geri alındı. | huffman 0,94× |
| C217-008 | Yalın özyinelemede aynı sıra ve aynı diziyle aktarılan başlığı taşı. Büyüme ve dış çağrı elenir. | kara 1,21× ve sudoku 1,18× |
| C217-007 | Ardışık sabit yazmalarda son göze için geniş sınır. Başarısızsa ilk yazmadan itibaren denetimli sıra. | markdown 1,11× |
| C217-006 | Döngüde pozitif sabit girdisi olan küçük çağrısız yardımcının o çağrısını göm. | olay 1,11× |
| C217-011 | [Doğrudan çıkış](codex225_cikis.tsv) satrançta 243243 → 237483 ns, B-ağacında yavaşlama. %5 tavanını aşmadı. | yazılmadı |
| C217-009 | Aynı yerelin ardışık sabit üst ve alt kırpmaları, işaretli en küçük ve en büyük işlemleri. | ses 1,20× |
| C217-010 | Azalan sayaçta pozitif ve sabit ağırlık, girdiyle yazma aralıkları ayrık. | canta 1,25× |

[Ek iki kural](codex225_ek.tsv) için ara üreticiye karşı ölçüm de var.
Dış sayaçta değişmeyen ofseti iç döngünün yazılarını da sayarak kapıya
aldım. Büyük çarpım 1,29× hızlandı. Türü bildirilmeyen kaydırma ve
maskelemede kaynağın 32 bitlik gözeden geldiğini ve iki yerelin
atamasız olduğunu doğruladım. Sanal makine son turda 1,10× hızlandı.

## İkinci ve üçüncü tur

[Ara ölçümde kalan 16 iş](codex225_tur2.tsv) için lig217 deneyinde R
okuma, W yazma, S ikisi birlikte, T taşmama, B indis genişletmesi, Y
değişmez girdi, U işaretsiz bölüm ve kalan, G göze genişliği varsayımı.
Bunlar yalnız sabit deneme verisinde ölçülen üst sınırlar. Birbirine
eklenemezler. Girdinin garantisi genel programa taşınmadı.

[En gerideki üç işte](codex225_tur3.tsv) hızlı kopyanın okuma yerlerini
ayırdım. ABCD o kopyadaki tüm denetimli okumalar. Önce özgün program
aynı girdileri denetimli çalıştırdı. Her kolda çıktı karşılaştırıldı.

- Karar ağacında A iki tablonun aynı düğüm indisi, B dolaylı özellik
  okuması. 158211 ns, yalnız A ile 142915, yalnız B ile 153236,
  AB ile 138531, yaprakla birlikte 119826. Düğümü ikiyle büyüten
  dallar ile yaprak ofsetinin ortak aralık kanıtı eksik.
- BFS'de A ziyaret işareti, B önceki düğüm. 38513 ns, A ile 35744,
  B ile 39441. Okuma ve yazmayı birlikte varsayan ikinci turda
  1,39× var. Kuyruk ve ziyaret dizisi yazılabildiği için tek bir
  ön tarama değerin kuyruktan tekrar çıktığındaki sınırını kanıtlamıyor.
- Huffman'da A ilk, B ikinci kuyruğun başı. 17360 ns, A ile 15024,
  B ile 14881, ikisiyle 12897. İkinci kuyruk da yazılıyor. Gerçek
  ön denetim maliyeti eklendiğinde C217-005 geriledi.

Kalanlarda olay ve ifade okumaya, sudoku ve Markdown yazmaya,
kara tekrar okumalara duyarlı. LCS'de koşullu önceki göze 10455683 →
8788153 komut, 465739 → 460186 ns. Süre farkı %3'ü geçmediği için
alınmadı. Sözcükte birleşik varsayım 1,09×. Arama, FFT, seyrek ve
satrançta ikinci turun tekil kolları %5 kazanç göstermedi.
Seyrek ve FFT'de kapının kendi maliyeti ve geniş indis hesabı da
ölçüme dahil. Son turda 12 iş C'nin %3'ten fazla gerisinde kaldı.

## Doğrulama ve tekrar

[Eski 15 uygulama](codex225_eski.tsv) tests/lig211 içinde. Üçer boyda
komut sayıları değişmedi. Özdeş derlenmiş gövdelerde tek sayım yeterli.
Lig198 ayrıca çalıştırıldı. [Açık bulgular ve küçük örnekler](codex225_yamalar/README.md)
envanter çakışmasını, tavan farklarını, altın tabloyu ve lint hatasını gösteriyor.

Kök dizinde, build/d225/taban ilk üreticinin saklanan ikilisiyken
ölçüm ve bozma komutları aşağıdaki gibi çalışır.

```sh
/home/msyrt/sinirli.sh python3 -B tests/lig225/karsilastir.py build/d225/taban build/kemgu --boy 0 1 2 --tur 81
/home/msyrt/sinirli.sh python3 -B tests/lig225/eski.py build/d225/taban build/kemgu
/home/msyrt/sinirli.sh python3 -B tests/lig225/ayir.py
/home/msyrt/sinirli.sh python3 -B tests/lig680/boz.py --225 build/d225/taban
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig225
```

Son kaynakta 83 ayrı kaynak bozması 83 kez kırmızı. Bozuk derleyicinin
kurulamaması başarı sayılmadı. Kısa kapıda 11 olumlu ve 106 olumsuz
IR izi, 13 bağımsız değer ve 42 çıkış kodu var. 11 × 154 çağrıda
kapalı -O1, açık -O3 ve ASan kopyalarının her biri 281 panik verdi.
Sinyal, dönüş değeri, panik iletisi ve değişen bütün dizilerin son
içeriği eşleşti. Ayrıca tabanla teslim ikilisinin açık -O3 kopyalarında
992166 bayt çıktı ve 12121 bayt hata akışı birebir aynı.

GNU/Linux ARM64 üzerinde iki kuşak 377591 IR satırında aynı sonuca
ulaştı. Çıplak ARM64 ve x86_64 hedeflerinde yeni örnek, lig ve eski
15 uygulama için 34 IR karşılaştırması geçti. [İlerleme notu](../../otomasyon/chatgpt/codex225_ilerleme.md)
kapı sonuçlarını ve tam takımın neden çalıştırılmadığını içeriyor.
