# Dalga 198 · Kitaplık ligi

[Tablodaki](codex198_lig.tsv) 586 ölçümden 312'si C hızının en az %80'ine
ulaştı. Aynı koşumda taban 280 ölçümde bu düzeydeydi. Ölçülen 196 işin
84'ü bütün boylarında eşiği geçti. Dolayısıyla genel hedef açık.

| Yük | Deney | Tabanda ≥%80 | Yeni ≥%80 |
|---|---:|---:|---:|
| 64 B | 196 | 101 | 107 |
| 8 KiB veya sözleşme üst sınırı | 196 | 90 | 100 |
| 1 MiB | 194 | 89 | 105 |

## 1. Ölçümün kapsamı

Depo kökünde `make -j2 build/kemgu build/kdl_runtime.o` sonrasında
`python3 -B tests/lig198/tablo.py` tüm tabloyu yeniden oluşturur.
Bu ölçüm ARM64 Linux, CPU 19 ve Clang -O3 ile alındı. Üç sürecin
başlangıcında bir dakikalık yük 12,46–12,70 arasındaydı. C tarafında
kurulu libsodium.so.23 ve libcrypto.so.3 kullanıldı. İndirme yapılmaz.

- Kurulu kaynaklarda 417 genel işlev bulundu. 195'i ve iç sayaç
  `regex.bayt_say` ölçüldü. Diğer 222'sinin dışarıda kalma nedeni
  kendi satırında. Ayrıca kurulmayan .kem.in dosyalarında 13 tanım var.
  Sabit genişlikli skalerler, tek taşıyıcılar, sabit bloklar ve dış
  hizmetin belirlediği süreler için keyfî bir veri boyu üretilmedi.
- Boy sütunu birincil yükü belirtir. İki metinli işlerde her metin o
  boydadır. tam32 dizilerinde 4 bayt bir öğedir. Kare matrislerde 8 KiB
  yerine 45 × 45 öğe kullanıldı. İki rastgele aygıt işinde üst sınır
  4096 bayt. Desen derlemenin 1 MiB satırı hata yolunu ölçer.
- [Ölçücü](../../tests/lig198/olcu.c) C, yerel Git tabanı
  `6e264a93f` ve güncel kaynağı aynı ikiliye bağlar. Her kol ayrı
  bölgede aynı girdiyi alır. Girdiyi kurma, sonuç karşılaştırma ve
  bölgeyi kapatma süre dışındadır. İş içindeki tahsisler süreye girer.
  Beş turda sıra döner. İlk çağrısı 500 ms'yi aşan işler bir turla
  sınırlıdır. Üç koşumun ortancaları alınır. Süreler çağrı başına
  iş parçacığı CPU nanosaniyesidir. Dosya ve 127.0.0.1 TCP sonuçları
  bekleme süresini veya sunucu CPU'sunu ölçmez.
- C yüzdesi 100 × C / yeni, hızlanma taban / yeni. Sıralama orta
  boydaki C / taban oranıyla yapılır. Değişmeyen işlerdeki oynama da
  görünür. Örneğin `katla_sag` 0,836× ve `harita` 1,220× çıktı.
  Bu iki gövde değişmedi. Tek başına süre farkı değişiklik kanıtı sayılmadı.

### C karşılıklarının sınırları

[İş tanımları](../../tests/lig198/isler.py) ve [uyum deneyleri](../../tests/lig198/uyum.py)
aynı deney girdisine özeldir. Karşılaştırma metnin içeriğini, dizilerin
boyunu, öğe genişliğini ve tüm öğeleri, eşleşme konumlarını, yazılan
dosyaları ve ileti doğrulama etiketlerini içerir. Eşlem ve tablo
güncellemesinde son durum da denetlenir. Komut sınırı aşımında yalnız
`desen cok buyuk` kabul edilir. Başarı beklenen yerde C hata görürse
koşum durur.

C tarafı tüm API'nin bağımsız uygulaması değildir. Örneğin JSON için
kaçışsız ASCII, arama için sabit `Z[0-9]{2}`, yakalama için bunun
parantezli biçimi, liste birleştirmede iki parça ve matris çarpımında
1 × n ile n × 1 seçildi. C bu girdilerde doğrudan sonuca gider.
KEMGU aramada deseni de derler. Bazı ince sarmalayıcılar iki tarafta
aynı C yerleşiğini çağırır. C'nin bu dar alanlar dışındaki hatalara
genel eşliği gösterilmedi. Hata metni ve panik için ayrı eski/yeni
karşılaştırması kullanıldı. Tablonun son sütunu gözlenen işlem farkını
gösterir, maliyetin tamamını tek bir işleme yüklemez.

## 2. En gerideki işler

Son tablonun taban sırasındaki en yavaş 20 işten 12'sinde kaynak
değişikliğine bağlanabilen orta boy kazanç kaldı. İlk sıralamada
20. olan çekirdek şifreleme son tabloda 22. sırada. Aşağıdaki sayılar üçlü son ölçümden gelir.

| İş | Taban / yeni | Değişen iş |
|---|---:|---|
| regex.derle | 6,44× | Düz harf ve rakamlardan doğrudan komut üretimi |
| metin.birlestir_liste | 38,09× | İki parçada ara bayt dizisini kaldırma |
| metin.bos_mu, dolu_mu, sarmala | 37,86–38,56× | NUL sonlu metnin ilk baytına bakma |
| regex.degistir | 12,54× | Eşit genişlikte eşleşmeleri özel kopyada değiştirme |
| sifre_baytlara | 2,22× | Her giriş sözcüğünü bir kez okuma |
| metin.bul_tum, son_indeks | 17,48× ve 7,48× | Aday olmayan blokları geçme |
| regex.ara_gruplar | 1,37× | Canlı kol yokken zorunlu ASCII başlangıcını tarama |
| dizi.aralik_adim | 16,56× | Son öğeden sonra toplama yapmayan sayılı döngü |
| sifre_sifir32 | 2,15× | Dört sözcüğü birlikte doldurma |
| Çekirdek sözcük tabanlı AEAD şifreleme | 1,41× | Sözcük dönüşümü ve sıfırlama |

İki Ed25519 işi için ara kapasite ayırmak kazandırmadı. Geri çağrı alan
`harita`, `indirgeme`, `katla_sag`, `say_tam`, `say` ve sıralamada
hemen yanındaki `indirgeme_tam` için sayaçlı ve dörderli döngü denendi.
Dörderli yolun 8 KiB oranları 0,72–0,95× arasında kaldı. Tekil deneyde
kazanan `say_tam` tüm grupla 1,00× çıkınca geri alındı. Ed25519 ve
geri çağrı gövdelerinde değişiklik kalmadı. İlk sıralama ile son tablo
arasında yakın işler yer değiştirdi.

Kazanç çıkmayan işlerin ardından ölçüm havuzu genişletildi.
Eşlemde kalan anahtar ve değerler için baştan yer ayırma 4,88× ve
3,95× kazandırdı. Karma çarpımını tam64 içinde yapmak 4,20× verdi.
İki varyans ve iki standart sapma yolunda oran 3,84–3,87×.
Karelerin yüksek ve düşük 32 bitleri ayrı toplanır. Her toplamın
üst sınırı (2³² − 1) × (2³¹ − 1). Düşük yarının eldesi yüksek yarıya
eklenir. Yüksek bölümün kalanı ve düşük yarı birlikte bölünür.
Böylece öğe başına bölme kaldırılır ve kırpma yalnız sonuçta yapılır.
Rakam, harf, sol ve sağ kırpma için düz ASCII bloklarında sırasıyla
5,46×, 8,02×, 7,20× ve 7,66× ölçüldü. Karışık blokta önceki
karakter kuralları geçerlidir. Bu yollar 128 bayttan itibaren bir
bayt kopyası ayırdığından erken ret ve karışık metin aynı kazancı
vermeyebilir.

## 3. Kalan derleyici ve çalışma zamanı işleri

`python3 -B tests/lig198/incele.py` aşağıdaki örnekleri üretir ve
geçici LLVM kopyalarını karşılaştırır. Üç öneriye yalnız
`git apply --check` uygulandı. Derleyici ve çalışma zamanı değişmedi.

```text
işlev katla(x: Dizi<tam32>, f: işlev(tam32,tam32) -> tam32) -> tam32 {
    değişken t = 0;
    için z: x { t = f(t,z); }
    ver t;
}
işlev dene(x: Dizi<tam32>) -> tam32 { ver katla(x,|a: tam32,c: tam32| a+c); }
işlev kesit(s: metin) -> metin { ver metin_kes(s,1,16); }
işlev ayir(n: tam32) -> Dizi<tam32> { ver dizi_olustur(n); }
```

**[C198-001 · Kapanış](codex198_yamalar/C198-001.patch)**

`katla` içinde `call i32 %15(ptr %rho, i32 %12, i32 %13)` var.
Gerçek `indirgeme_tam` için -O3 sonrasında da
`tail call i32 @indirgeme_tam(... { ptr @lambda_0, ptr null })`
ve bölge açma/kapama kalıyor. `inlinehint` çağrıyı kaldırmadı.
Yalnız bu gövdeye geçici olarak `alwaysinline` verilince dolaylı
çağrı kalktı. 8 KiB'de aynı deneyde 2945 → 1772 ns, 1 MiB'de
303264 → 229072 ns ölçüldü. Bu tek deneyde 1,66× ve 1,32×.
Dizi okumasının yavaş kolu ve bölge çağrıları duruyor. Öneri küçük
konak işlevleriyle sınırlı. Özyineleme ve ikili boyutu ayrıca sınanmalı.

**[C198-002 · Metin kesiti](codex198_yamalar/C198-002.patch)**

`call ptr @kdl_metin_kes_r(ptr %rho, ptr %2, i32 1, i32 16)`
çalışma zamanında önce `strlen(s)` çağırıyor. Öneri pozitif ve
taşmayan sınırda yalnız istenen önekte NUL arar. Örnekte 8192 bayt
yerine en çok 17 bayt okunur. Ligdeki daha uzun kesitte 8 KiB girdi
için C 46,83 ns, KEMGU 118,67 ns. Bu farkın tamamı kapansa üst sınır
2,53×. Hızlanma tahminidir, yama derlenmedi. Negatif uzunluk ve aşan
toplamda eski yol kaldı.

**[C198-003 · Kapasiteli dizi](codex198_yamalar/C198-003.patch)**

`call ptr @kdl_dizi_olustur(ptr %rho, i32 4)` arkasından
`call void @kdl_dizi_kapasite_ayarla(ptr %rho, ptr %3, i32 %2)`
geliyor. Konak yardımcısı aynı bölgeyle aynı sırada iki adımı
çalışma zamanında birleştirir. Beklenti her kapasiteli dizi başına
bir dış çağrı daha az. Tahsis sayısı ve öğe maliyeti değişmez.
İki taraf birlikte derlenmeli ve yeni simgenin bağlanması sınanmalı.

## 4. Dalga 195'ten devralınan üç deney

| 8 KiB | C ns | Yeni ns | C yüzdesi | Taban / yeni |
|---|---:|---:|---:|---:|
| JSON yazma | 377,07 | 1023,37 | 36,85 | 0,95× |
| JSON okuma | 560,00 | 784,00 | 71,43 | 1,00× |
| Sabit sınıf arama | 157,30 | 1228,27 | 12,81 | 1,21× |
| Hazır dizide bayt sayma | 78,10 | 124,82 | 62,57 | 1,00× |

Sabit sınıf yolunda 128 geçiş için kapasite baştan ayrıldı, Pike
dizileri yalnız gerektiğinde kuruluyor. C sabit önekte doğrudan
`strchr` kullanıyor. Bu tablo farklı C işlerinden veya önceden
derlenmiş desenlerden alınan yüzdelerle doğrudan karşılaştırılamaz.

JSON'da iki maske denemesinde yazma 0,687× ve 0,768×, okuma 1,00×
ve 0,96× çıktı. Kopyalar kaldı. Hazır dizide maske ve 128 bayt açma
denemeleri 1,007× ile 0,996× verdi. Dördü de geri alındı.
187 kapısı 512 vektör yükünü, 64 yatay toplamı ve JSON'da 2 metin
üretimini doğruladı. 195 kapısında 502.500 girdi altı işte eşleşti.
Bunların 204.650'si bozuk JSON. Üç deney de hedefin altında.

## 5. Eşlik ve kapı

`python3 -B tests/lig198/eslik.py` eski ve yeni işlevleri ayrı simge
adlarıyla aynı ikiliye bağlar. Sabit tohum 198, 100.000 tur, 0–200
bayt, kesik ve bozuk UTF-8, blok komşuları, Türkçe, boş ve geçersiz
desenler, işaretli tamsayı uçları ve 65.535–65.537 komut sınırı
karşılaştırıldı. Derleme hatası metni, komutlar, sınıflar, gruplar,
yakalama konumları ve değiştirilmiş içerik dahildir. Taşan varyansta
ayrı iki süreç aynı ileti ve SIGABRT ile durdu. Bellek tükenmesi ve
2 GiB üstü sözleşme dışı metinler üretilmedi.

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig198`
19 saniyede geçti. Kapı 4096 eşlik turu, 29 dinamik LLVM komut tavanı,
11 ayrı derlenebilir bozma ve tablonun kaynakla bire bir hesabını
denetler. Bozmada yalnız beklenen işte çıktı farkı kabul edilir.
Duvar saati eşik değildir.

Özgün 175 ve 180 kapılarında tabanla aynı başarısızlıklar var.
`python3 -B tests/lig198/sayac_tanisi.py` yalnız geçici kopyada
`kdl.alk` ve `kdl.yazk` erişimlerini de sayınca 175'te 15 yerine 13,
180'de dört yerine bir hata (7) kalıyor. Örneğin 175'te `aralik`
için 519 dal ve sıfır tekil ekleme ölçülüyor. Sayılı toplu yazım
`kdl.boyyaz` tekil `kdl.ekle` olmadığı için aynı sayaçla sınanamaz.
`ja_sayi` için metin sayacı sıfır, `tablo_bos_mu` için okuma sayacı
beklenen ikinin altında. Tanı koşumu da kırmızı. Eşikler değiştirilmedi.
