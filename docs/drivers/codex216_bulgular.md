# Dalga 216 · Çok çekirdekte sıralı sonuç

- İki taslak içe aktarılabiliyor. [İki örnek](codex216_kullanim.md) ve 14 genel bildirim için test var.
- Dört koşucu isteğiyle altı kıyasta da sonuç boyu, sıralı özet ve toplam tek çekirdekle aynı.
- İlk çeyreği ağır işte 32 parçaya geçiş 2,37 kat hızlandı. Tek ağır öğe bölünemedi.
- Üçüncü turda JSON çıktısını sıralı yazmak iki ayrı ölçümde %9 ve %14 süre kazandırdı.
- Panikte süreç duruyor. İşçi ve kanal belleği kalabiliyor. Kâhin dizininde iki kayıt gerekiyor.

## 1. Görev, kanal ve sahiplik

ARM64 Linux, `taskset -c 5-9,15-19`, clang -O3, GCC -O3 -fwrapv.
`python3 -B tests/paralel216/olc.py` yedi ayrı sürecin en küçük süresini
verir. İkinci koşunun sonuçları aşağıda. Birim işlem başına nanosaniyedir.

Görev | Aç ve katıl | tam32 gidiş dönüş | 64 KiB dizi gidiş dönüş
---:|---:|---:|---:
1 | 15861 | 3289 | 3148
2 | 19221 | 3425 | 3270
4 | 21938 | 2421 | 2567
8 | 200778 | 3192 | 2501
16 | 88118 | 5015 | 2650

Açma süresi 16 grup için toplam sürenin 16 × görev sayısına bölümüdür.
Kanal süresi 256 × görev sayısı iletiye bölünür. Birden fazla ileti aynı
anda yoldadır, bu yüzden son iki sütun tek iletinin gecikmesini vermez.
Diziler ölçümden önce ayrılır. İşçi ilk öğeyi artırıp aynı dizinin
sahipliğini geri verir. Sayaç toplamı, kalan iletiler ve işçi sonuçları
birlikte doğrulanır. 16 işçi on işlemciyi paylaşır. Makine yükü değişkendi.
İlk koşuda tek görev çifti 816298 ns sürdü. Eksi farkı dizi taşımanın
daha ucuz olduğuna kanıt saymadım.

## 2. Kitaplık ve doğruluk

Önce yalnız Dalga 185'in kaynak şablonları vardı. Mevcut .in dosyaları
o deneylerin çağrı sayısını koruyor. Ürün `stdlib/paralel.kem` ve
`stdlib/gruplu.kem` üzerinden kullanılır. `esle` her öğeyi bağımsız
dönüştürür. `tara` kapsayıcı önek, `indirge` tek değer üretir. Sağ
parça soldan sonra birleştirilir. Birleşmeli ve değişmeli olmayan
ilk dolu değer işlemiyle yön sınanır. İşlemin saflığı ve birleşmeliliği
çağıranın sorumluluğudur. `kesirli_topla` için sabit 1024'lük gruplar
sıralı işlenir. 2⁵⁴, sıfırlar, −2⁵⁴ ve 1 örneği düz toplamanın
1 verdiği yerde sabit gruplama ile 0 verir.

`parcala` kırpılmış yarı açık aralığı ayrı depoya alır. `sirala`
işaretli tam32 anahtarlarını yerinde sıralar. Dört öğede vektör ağı,
küçük dizide karşılaştırmalı sıralama, 256'dan itibaren kararlı dört
bayt geçişi kullanır. `gruplu` 16 adayın izlerini birlikte sınar, dolgu
yuvalarını dışarıda tutar, mezardan sonra da aynı anahtarı arar.

Kapı komutu `make -j2 -f Makefile -f tests/drivers/mk/216-paralel.mk calistir_paralel216`.
Dışarıdan içe aktarma, boş ve tek öğe, sınırın iki yanı, tek sayılı
parçalar, tam32 sarma, 1–16 koşucu ile aralık dışı istekler, bağımsız
Python sıralaması, panel artıkları ve L002 reddi sınandı. Görevli
sıralamanın 16777216 öğesinin tümü denetlenir. Hata enjeksiyonu
`python3 -B tests/paralel216/boz.py` yalnız geçici kopyalarda çalışır.

## 3. Eşik, uyku ve ömür

`python3 -B tests/paralel216/esik.py` sonuçları ms cinsinden.
Eşleme eşiği 8192 öğe ve işçi başına en az 2048 öğe. Tek işlemli
geri çağrıda 8192 öğe bile 0,022 → 0,181 ms sürüyor. Bu tür işte
payı 1 seçin. Derleyici geri çağrının maliyetini vermiyor.

Öğe × tur | 1 koşucu | 4 koşucu isteği
---|---:|---:
4096 × 512 | 1,727 | 1,727
8192 × 128 | 0,792 | 1,522
8192 × 512 | 3,353 | 1,591
16384 × 128 | 1,532 | 0,912
65536 × 512 | 29,423 | 9,271

İşçiler bir eşleme çağrısında tekrar tekrar iş alır. Her parçanın
indisi kendi dizisinin başındadır. İşçi boş kanalda bekler. Linux'ta
ilk işçinin alıma girişiyle başlayan 100 ms aralıkta işçinin CPU saati
0 ns ilerledi. Bitişte yalnız açılan işçilere ve ana göreve birer boş
dizi gider. Kanal kapasitesi bütün iletilere yeter. Açma reddedildiğinde
de sonuçlar toplanır. Gerçek panikte katılma garantisi yoktur.

LeakSanitizer ile işçinin ayırdığı, dönüşten sonra kalan bellek görüldü.
Geçici dizileri ana görevde ayırınca 262144 öğede tarama 2228776 → 168,
indirgeme 655656 → 168 bayt oldu. Aynı boyda dört koşuculu sıralama
1638888 → 168 bayt, 512 kare matris 589944 → 56 bayt oldu. Son eşikle
16777216 öğelik sıralamada bir işçi için 56 bayt kaldı. Dört koşuculu
basit eşlemede 1064 bayt kaldı. Geri çağrının kendi tahsisleri ayrıca
birikebilir. `python3 -B tests/paralel216/bellek.py` bu nedenle kırmızı.

## 4. Kıyas

`python3 -B tests/paralel216/kiyas.py` ile son ölçüm, ms.
Girdi kurulumu ve özet dışarıda, kopyalar, sonuç üretimi ve görevler
içeride. Her hücre yedi ayrı süreçteki en düşük duvar süresidir.
Her girdi için boy, sıraya duyarlı 64 bit özet ve toplam karşılaştırılır.
Ayrı doğruluk kapısında öğeler de karşılaştırılır.

İş | C tek | C OpenMP 4 | KEMGU tek | KEMGU pay 4
---|---:|---:|---:|---:
Mandelbrot 512 × 384 | 22,413 | 10,147 | 25,185 | 11,402
Matris 1024 × 1024 | 55,600 | 142,791 | 42,842 | 22,135
Sıralama 1048576 | 7,899 | 12,450 | 8,366 | 7,229
N-cisim 8192 | 116,147 | 40,679 | 124,219 | 53,783
Sözcük 131072 satır | 5,871 | 1,532 | 10,411 | 4,587
JSON 32768 satır | 1,327 | 1,475 | 13,143 | 7,295

Mandelbrot sabit noktalı. N-cisim bir adımın yumuşatılmış iki boyutlu
etkileşiminde x bileşenini hesaplar. İki metin işi aynı 16 satırlık
girdi kümesini döngüsel kullanır. JSON'da C yalnız tamsayı dizileri
için `strtol` kullanır, KEMGU genel ayrıştırıcıyla değer ağacı kurar.
Bu farkı salt dil maliyetine bağlamak mümkün değil. OpenMP matris
süresi tek çekirdekten belirgin uzun çıktı. Farklı yükte tekrarlanmalıdır.

Sıralamada 1048576 öğede eski görevli yol 10,61 ms, tek koşucu 8,15 ms.
4194304 öğede iki koşucunun kazancı %3'ten az kaldı. Önek kopyası
kaldırıldıktan sonra 16777216 öğede beş sürecin en iyisi tekte
144,15 ms, ikide 121,19 ms, dörtte 138,91 ms oldu. Eşik bu yüzden
koşucu başına 8388608 öğe. Tablodaki iki KEMGU sıralama hücresi de
sıralı yolu ölçer. Aralarındaki fark paralel kazanç değildir.

## 5. Dengesiz yük ve ek turlar

`python3 -B tests/paralel216/denge.py` dört koşucuda aynı 2²⁵ adımı
dört veya 32 parçayla dağıtır. İlk çeyrek ağırsa 26,34 → 11,09 ms.
Son öğe tüm işi yaparsa 26,77 → 26,62 ms. Son fark %3 altında.
Parça dağıtımı tek bir geri çağrıyı bölemez.

İlk turdaki KEMGU pay 4 / OpenMP oranı en yüksek üç iş JSON, sözcük
ve n-cisimdi. İki ek turda aynı kaynaklar sırayla çalıştırıldı.
Aşağıdaki süreler her sürümün dokuz koşusunun en düşüğü, ms.

İş | Başlangıç | Koşucu başına 2048 öğe | Tek geçişte çıktı
---|---:|---:|---:
JSON | 6,432 | 6,073 | 5,519
Sözcük | 3,213 | 3,112 | 3,210
N-cisim | 58,706 | 34,875 | 32,509

Tekrarda n-cisim 60,03 → 31,33 → 31,20 ms, JSON 5,53 → 6,03 → 5,16 ms.
Sözcük için tutarlı ek hızlanma bulunmadı. Yalnız o veriye özgü bir yol eklenmedi.

## 6. Kalanlar

[Örnekler ve düzeltme önerileri](codex216_yamalar/README.md) C216-001
panik, C216-002 dondurulmuş başvuru, C216-003 bölge ve kanal ömrü,
C216-004 kapsam dışındaki iki kâhin kaydını içerir. Sonuçlar konak
ölçümüdür. Tam takım, geniş takım ve dayanıklılık takımı entegrasyona kaldı.
