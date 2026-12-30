# C217 · Üretici için ölçülmüş öneriler

[On bir küçük örnek](ornekler.kem.in) aynı numaralı erişimleri gösterir.
Her örnek en çok 15 satır. Süreler [gerçek işler](../codex217_lig.tsv)
üzerinde ölçüldü. Küçük örnekler için süre iddiası yok.

```sh
/home/msyrt/sinirli.sh build/kemgu --check docs/drivers/codex217_yamalar/ornekler.kem.in
/home/msyrt/sinirli.sh build/kemgu --llvm docs/drivers/codex217_yamalar/ornekler.kem.in >build/217-ornek.ll
```

Aşağıdaki sıra büyük boyda belirtilen müdahalenin hızlanmasına göre.
İlk üç satırda giriş denetimi de ölçüldü. Sonrakilerde kanıt maliyeti
hariç. Önerilen değişiklikler genel kurallardır. İşlev adı, lig boyu
veya veri tohumu hiçbirinin eşleştirme koşulu olamaz.

| Bulgu | İş ve deney | K / deney | Ölçülen fark |
|---|---|---:|---|
| C217-001 | fark P | 2,54 | Geri kenarda taşmama |
| C217-002 | seyrek P | 2,12 | Dolaylı indislerin toplu denetimi |
| C217-003 | fft P | 1,54 | Çift adreslerin aralığı |
| C217-004 | adler U | 1,49 | İşaretsiz kalan |
| C217-005 | huffman S | 1,43 | Kuyruk uçlarının tekrar denetimi |
| C217-008 | kara G | 1,18 | Öğe genişliğini yineleme |
| C217-007 | markdown W | 1,14 | Ardışık çıktı sınırları |
| C217-006 | olay F | 1,11 | Yardımcı çağrısı |
| C217-011 | satranc J | 1,07 | Son atamadan doğrudan çıkış |
| C217-009 | ses M | 1,06 | Vektörde kırpma |
| C217-010 | canta S | 0,93 | Tek başına denetim azaltma geriledi |

## C217-001 · Birikimli satır

K gövdesinde `sbfiz`, `sub #4` ve önceki göz için `ldr` var.
C'de önceki sonuç yazmaçta sonraki `csinc` girdisi oluyor.
K'de fazladan iki yük tam 589824'er defa çalışıyor.
[Üçüncü tur](../../../tests/lig217/koruma.py) yalnız sayacın geri
kenarındaki `add i32` için `add nsw i32` kullanır. Önce `n < INT32_MAX`
kanıtlanır. Son turdan sonraki artış, atlamalı kenarlar, sayaç adresinin
kaçması ve içeride ikinci atama dahil bütün yollar kontrol edilmeli.
Veri aritmetiği sarmalı kalmalı. `n == INT32_MAX` eski kola gider.

## C217-002 · Dolaylı okuma

K'de `cmp w25,#4`, başlık yükleri ve `b.ls` varken C'de `ldpsw`
iki sütun indisini alıyor, iki bağımsız `madd` birikiyor. Üçüncü
turda satır uçları ve sütunlar bir kez doğrulanıyor. Kapsanan tüm
uçlar 0 ile son arasında, son her iki kaynak uzunluğuna sığmalı.
Sütunlar işaretsiz karşılaştırmayla vektör boyundan küçük olmalı.
Çıktı, önceden doğrulanan alanlara değmemeli. Başlık, öğe eni, veri
adresleri ve alan ömrü sabit kalmalı. Ön tarama yeni bir panik veya yan
etki üretmemeli. Başarısız kanıtta ilk erişimden önce eski kola dön.
Bu yöntem kısa dizilerde maliyet modeline bağlıdır.

## C217-003 · Çift yük ve yazma

K'de `mul w9` ardından ayrı `cmp/b.hs` çiftleri, C'de `mul x3`
ardından `ldp d0,d1` var. İç döngüde 114688 kelebek çalışıyor.
Döngü başında alt ve üst indisleri geniş türde hesapla. Adım, çarpan,
komşu `+1` ve son artış taşmıyorsa kanıtlı aralıkta doğrudan eriş.
Yalnız işaret biti sıfır olan indislerde sıfır genişletmeyi işaret
genişletmeyle değiştirmek eşdeğer. Deneyde kuvvet ve boy kontrolleri
[ön denetim kodunda](../../../tests/lig217/koruma.c). Başlık boyları
ve `4*n` sınırı da denetleniyor. Ondalık işlemlerin sırası korunuyor.

## C217-004 · Pozitif kalan

K'de `smull/asr/add` işaret düzeltmesi, C'de `umull/lsr` var.
Her iki birikim de 65521 ile indirgeniyor. Payın en küçük değeri
sıfır veya üstü, bölen pozitif ve önceki toplam taşmasızsa `srem`
yerine `urem` üret. Adler için baytların 0..255 olduğu da bilinmeli.
Bu bilgi keyfi tam32 dizisinde yoktur. Negatif pay, sıfır bölen veya
kanıtsız toplamda dilin işaretli işlem ve panik yolu korunur.

## C217-005 · Kuyruk başı

İki kuyruktan seçilen baş hem karşılaştırmada hem eklemede okunuyor.
K 169231, C 92806 koşullu dal yürüttü. Sadece okuma sınırını çıkaran
R kopyası da 1,27×. Koşulun baskın olduğu kolda aynı başlık ve aynı
indisin bir kez denetlenmiş değerini kullan. Önceden okunmamış diğer
kuyruğa istekli erişim ekleme. Başlık değişikliği, araya giren yazı,
örtüşme veya çağrı kanıtı geçersiz kılar.

## C217-006 · Küçük yaprak çağrısı

Olay kuyruğunda K 16384 defa `bl indir` yürüttü, C çağrıyı gömdü.
F kolu yalnız gövdesi bulunan void yardımcısına `alwaysinline`
işareti koydu. Çağıranda sabit argüman varsa özelleştirmeden sonraki
boyutu maliyetlendir. Döngü, özyineleme, yığın bütçesi, bölge ömrü
ve büyük çağrı grafı için sınırsız gömme yapma. Öncelik kuyruğunda
aynı müdahale 1,01× kaldı.

## C217-007 · Çıktı alanı

Markdown'da K 355838, C 288851 koşullu dal çalıştırdı. W yalnız
yazım sınırını kaldırıyor. Bir yürütme yolundaki ardışık ve sabit
ofsetli yazmalar için son gözü taşmasız hesapla. Yeterli alan varsa
tek denetimle ilerle. Aksi halde özgün sırayla yaz ve ilk geçersiz
gözde dur. Önceki yazıları veya aradaki yan etkileri kaybetme.

## C217-008 · Özyinelemede başlık

Her iki kırmızı-siyah ağaç 229839 çağrı yaptı. K'de tek bir
`cmp w20,#4` bile 853820 kez çalıştı. G kolu genişlik seçimini
kaldırıyor. Somut öğe eni bütün çağrı zincirinde kanıtlıysa başlık
bilgisini iç işleve taşı. Yeniden boyutlandırma, bilinmeyen çağrı,
boş başlık ve genel taşıyıcıyı ayrıca ele al. Genel temsil ve farklı
öğe eni için eski yardımcı korunmalı. Sudoku'da G 1,09×.

## C217-009 · İki yönlü kırpma

K'de `smin` sonrasında `cmgt/bit`, C'de `smax/smin` var.
[IR deneyi](../../../tests/lig217/deney.py) sabit alt ve üst
karşılaştırmalarını LLVM min/max içsellerine indiriyor. Alt sınır üst
sınırı geçmiyorsa, iki kol aynı yerel değeri güncelliyorsa ve arada
gözlenebilir işlem yoksa uygulanabilir. Bölme aşağı değil sıfıra doğru
yuvarlanmalı. Kayan noktaya bu kuralla geçilmez.

## C217-010 · Azalan indis

K'de 584132 kez ağırlık farkı için sınır sınaması ve değer yükü var.
C'de değişmez değer iç döngü dışında. S kolu komutları 1,25× azalttı
ama süre uzadı. Sabit giriş, sınır, taşmama ve adres genişletmesini
birleştiren STYB kolu 1,15×. STY ile STYB arasındaki tek değişken indis genişletmesi.
İki ayrı koşumda bu adım 1,18× hızlandırdı. ARM64 içinde her adımda
`mov w2,w2` yerine geniş sayaç ve iki adres için ortak `lsl` var.
Sıfır ve işaret genişletme yalnız negatif olmayan, işaret biti temiz
indislerde değiştirilebilir.
Salt sınır kaldırmayı uygulama. Genel öneri, ayrıklık ve adım kanıtı
birlikte sağlanınca yükü dışarı taşıyıp azalmanın son adımını denetlemek.
Ağırlık sıfır ya da negatif olabiliyorsa eski yol korunmalı.

## C217-011 · Doğrudan çıkış

B-ağacında sonuç bulunduğunda son indis sınır değerine atanıyor.
Sonraki başlıkta aynı indisin pozitif katı sınır ile karşılaştırılıyor.
C doğrudan çıkıyor. [J deneyi](../../../tests/lig217/cikis.py)
atamayı koruyup geri kenarı doğrudan çıkışa bağlıyor. Genel koşul,
son atamadan sonra koşulun yanlış olduğunun ve başlıkta başka
gözlenebilir işlem olmadığının kanıtlanması. Çarpma taşması, çağrı,
panik, bölge temizliği veya canlı phi değeri bu kanıtı bozar.
Tahta sınırında AND maskesiyle döngüden çıkış da aynı biçimdedir.
