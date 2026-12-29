# Dalga 185 · ARM64 kitaplık ölçümleri

## 1. İşlemci ve dil sınırı

`make -f Makefile -f tests/drivers/mk/185-hiz.mk calistir_hiz185` hem
sayaçlı hem yalın programı çalıştırır. `llvm-objdump -d --disassemble-symbols=serit185`
yalın clang -O3 ikilisinde iki `ldr q`, `dup`, `mul`, `cmgt`, `and`, `add`,
`addv`, `sminv`, `smaxv` ve `str q` gösterdi. Seçim burada maskelenmiş
çarpıma dönüştü. Üç sınır dalı ve panik çağrısı kaldı. Bir görev kanaldan
sonucu aldı. Bir başlatma ve bir birleştirme sayıldı. Çıktı -17, 7, 2, -11, 3.

Aşağıdaki bağımsız gövdelere `işlev main() -> tam32 { ver 0; }` ekleyip
`build/kemgu --check build/deney.kem` ile sınadım. Her biri 1 döndü.
Bunlar hızlandırmada karşılaşılan mevcut kısıtlar.

**C185-001** · Şeritleri topluca işaret genişletme dönüşümü E002 verdi.

```kem
işlev gen(v: vektör<tam32, 4>) -> vektör<tam64, 4> { ver v olarak vektör<tam64, 4>; }
```

**C185-002** · Doğrudan şerit permütasyonu için denenen ad T002 verdi.

```kem
işlev kar(v: vektör<tam32, 4>) -> vektör<tam32, 4> { ver vektor_karistir(v, 1, 0, 3, 2); }
```

**C185-003** · Dizi salt okunsa da göreve taşınınca ikinci okuyucu L002 alıyor.

```kem
işlev oku(a: Dizi<tam32>) -> tam32 { ver a[0]; }
işlev hesap(a: Dizi<tam32>) -> tam32 {
    eşleş görev_başlat(|| oku(a)) {
        tamam(g) => { değişken b = oku(a); ver b + görev_birleştir(g); }
        hata(_) => { ver oku(a); }
    }
}
```

## 2. Matris ve görev sahipliği

`mat_carp` önce biçimleri doğrular. En az 8 × 32 × 16 boyda her iki
mutlak üst sınırı tam64'te hesaplar. Çarpımları en çok 2^62'dir.
Çarpım 2147483647 / n sınırını geçmezse hiçbir kısmi toplam taşamaz.
128 × 16 sağ panel 8 KiB tutar. Bir yüklemeyi dört satır paylaşır.
Kalan sütunlar tek tek hesaplanır. Geniş yolda ilk üç terimin tam64'ü
aştığı, sonra birbirini götürdüğü durum da doğrulandı.

`stdlib/paralel.kem.in` isteğe bağlı KEMGU kaynak modülüdür.
`tests/hiz185/kapi.py` geçici .kem kaynağına ekleyerek derler. Genel
imza kümesi değişmedi. Yeni .kem modülü için gereken test/stdlib,
tests/stdlib/kahin.py ve tools/belge/sozlesme.tsv kaydı kapsam dışında.
Bu yüzden yeni girişler kurulu stdlib ithalatına eklenmedi.

**C185-004** · Diziyi döndüren görevde bölge geri alınmıyor. Örnek

```kem
işlev main() -> tam32 {
    eşleş görev_başlat(|| [40, 2]) {
        tamam(g) => { değişken d: Dizi<tam32> = görev_birleştir(g); ver d[0] + d[1]; }
        hata(_) => { ver 1; }
    }
}
```

`build/kemgu --llvm` çıktısında başlatma bayrağının en düşük biti kapalı.
Çalışma zamanı kaçan dizinin ömrü için işçi bölgesini koruyor. Satır
bölüşümünü bu nedenle yalnız açık seçimle kullanın. Tekrarlı uzun ömürlü
süreçlerde bu yolun bellek maliyeti birikir. Her alt görev ilk matrisin
kendi satırlarına ve ikinci matrisin ayrı kopyasına sahip. Başlatılamazsa
aynı iş yerelde tamamlanır.

**C185-005** · Yalnız eski tohumda ithal edilen dizi modülünün `son`
adıyla aynı adı taşıyan parametre bu örnekte işlev gibi yorumlanıyor.

```kem
kullan stdlib::dizi::{ toplam_tam };
işlev bol(son: tam32) -> tam32 {
    değişken n = son;
    eğer n > 3 { n = 3; }
    ver n;
}
işlev main() -> tam32 { ver bol(5); }
```

`build/kurucu --check build/h185-mini/g.kem` 4. satırda G004 ile 1,
`build/kemgu --check build/h185-mini/g.kem` 0 döndürdü. Parametreyi
`bitis` yapınca her iki derleyici de HIZ185 kapısını geçti.

## 3. Sıralama

Genel birleştirmede iki dizinin başları karşılaştırılır. Yalnız tüketilen
baş yenilenir. Sağ kesin küçükse sağ, eşitlikte ve sırasız çiftte sol
alınır. 175'in imzalı sıfır ve 64 bit örnekleri değişmedi.

Kaynak modülünde `sirala_tam` aynı diziye yazar. Dört tam32 için üç
katmanlı ağ, diğer küçük boylarda genel yol, 256 öğeden itibaren dört
kararlı bayt geçişi çalışır. En anlamlı baytta 128 ile XOR işareti
düzeltir. `sirala_paralel` 131072 öğede bölmeye başlar. Alt ağaçlar
bağımsız birleştirir ve kendi girdilerine yazar. Başlatma başarısızsa
aynı girdiyi tek çekirdekte sıralar. Bu makinede ek kopyalar ve son
birleştirme yüzünden 262145 öğede tek çekirdek daha hızlıydı.

## 4. Eşlem ve küme

`stdlib/gruplu.kem.in` içindeki `Gruplu` tablosu tam32 anahtar ve değerler
için sabit kapasitelidir. Her 16 baytta parmak izi, boş, mezar ve son
grup dolgusu ayrı işaretlenir. İlk mezar hatırlanır. Aynı gruptaki tüm
adaylar tam anahtarla doğrulanır. Boş yuva ya da tam bir tur aramayı
sonlandırır. `grup_koy` yeni öğede 1, güncellemede 0, dolu tabloda -1
verir. `grup_bul` yoksa hiç, `grup_sil` yoksa yanlış verir. `grup_var`
ve `grup_benzersiz` küme işlemleridir. Sonuncusu ilk görülme sırasını korur.
Genel eşlemde metin dahil yalnız eşitlik isteyen imzalar, klasik tabloda
1+3K yerleşimi korundu. Klasik `tablo_boyut` işaretleri 16'lı sayar.

## 5. Bayt ve sayı yolları

Tek baytlı indeks, bölme, sayma ve sözlük karşılaştırması tam gruplarda
16 şerit kullanır. Eşitlik ve tam önekler karşılaştırmada kopyayı önler.
Birden çok baytlı arama KMP yolunda kaldı. Kod noktalarında işaretli
baytların en küçüğü negatifse skaler UTF-8 kuralları uygulanır.
JSON dizgisinin ASCII önekinde tırnak, kaçış ve denetim baytları da
ayrılır. JSON sayı taraması 16 basamaklık grupları sınar. 16–18 basamaklı
tamsayılar doğrudan tam64 içinde kurulur. Daha uzun sayıda aynı sınır
denetimi, ondalıkta aynı dönüşüm ve yuvarlama geçerli.

Dizide toplamdan önce 16 şerit ayrı ayrı tam64'e genişler. Clang çıktısında
`saddw` ve `saddw2` ölçüldü. Min ve maks boş dizide yine hiç verir.
`suz_buyuk` sıralı sonuç verir. Genel yan etkili yüklemler özgün sırayla
çağrılmalıdır, bu nedenle eşik süzmesi ayrı ad taşır. Sonuç için en başta
n öğelik yer ayırır. Dönen öğe azsa fazladan bellek kullanır.

## 6. İş paylaşımı

`paralel_bol` kırpılmış yarı açık aralığın bağımsız kopyasını üretir.
`paralel_esle(a, c, tur)` her öğeye tur kez x²+c uygular. Çarpma ve
toplama dildeki tam32 sarma kuralına uyar. `paralel_indirge` aynı işlemin
sonuçlarını ara dizi olmadan tam64'te toplar. Sıfır tur doğrudan toplamdır.
Bir kapanış değişebilir veriyi yakalayabildiğinden genel geri çağrıyı
işçiler arasında paylaşmadım. Genel sürüm için kapanışın yakaladığı
değerlerin güvenle paylaşılabildiği ve indirgeme işleminin birleşmeli
olduğu bilinmeli. Kesirli toplamada özgün sıra korunmadan bu yapı kullanılamaz.

İşçi sayısı ana işçi dahil en çok sekizdir. 4096 öğe, 256 tur veya
2097152 öğe × tur eşiğinden birinin altında görev kurulmaz. 4095 × 513,
16384 × 128 ve 8191 × 256 koşumları bu üç koşulu ayrı ayrı sınar.
İlk ölçümde 4096 × 512 için iki işçide eşleme 1,67 ms'den 0,97 ms'ye
indi. 16384 × 128 için 1,45 ms'den 2,02 ms'ye çıktı. İkinci ölçümde de
128 tur daha yavaştı (1,46 → 1,61 ms, yük 23,02 / 22,30 / 22,89).
Bu yüzden alt sınır 256 tura çıktı. Son ölçümde 8192 × 256 için eşleme
1,56 → 1,01 ms, eşle ve indirge 1,55 → 1,58 ms oldu. Yük başlangıçta
22,80 / 22,28 / 22,88, bitişte 23,30 / 22,40 / 22,91. Tümü yedi sürecin
en iyisi. Eşik her yükte hızlanma garantisi vermiyor.

Görev açma ve katılma birlikte 11,77 µs ölçüldü (128 çiftin ortalaması,
yedi bağımsız sürecin en iyisi). Matris için 512 satıra iki, 1024 satıra
dört, 2048 ve üstüne sekiz koşucu sınırı var. 8388608 çarpımdan veya
64 satırdan az iş kalan dal yeni görev açmaz.

## 7. Karşılaştırma

`python3 -B tests/hiz185/sure.py` komutuyla ARM64 Linux, clang 18 -O3,
aynı hız sınıfında CPU 5–9 ve 15–19. Başlangıç yükü 21,54 / 22,40 / 23,21,
bitiş 21,87 / 22,40 / 23,19. Her hücre yedi ayrı sürecin en düşük
duvar süresidir, birim **mikrosaniye**. Süre yalnız iki işaret arasındadır.
Kurulum ve özet dışarıda, sonuç dizisi üretimi ve işçi kopyaları içeridedir.
Özetler sürümler arasında karşılaştırıldı. Ayrı doğruluk kapısı doğrudan
öğeleri karşılaştırır. Eski sürüm 372d8f525 altındaki kaynakları geçici
bir ithalat kökünde aynı derleyiciyle derler. Çizgi, o işte ek görev yolu
olmadığını gösterir.

İş | Düz C | Eski KEMGU | Yeni tek | Yeni çok | Elle C
---|---:|---:|---:|---:|---:
Matris 16 | 1.168 | 2.016 | 1.984 | — | 0.592
Matris 64 | 56.113 | 85.713 | 26.096 | — | 16.256
Matris 512 | 79660.986 | 44521.522 | 5790.209 | 7070.703 | 7774.231
Matris 1024 | 1257910.680 | 494245.225 | 41797.734 | 41219.967 | 59823.248
Karşılaştırmalı sıralama | 3355.493 | 4174.575 | 3842.299 | — | 1713.044
Tamsayı sıralama | 3457.783 | 4353.665 | 2663.918 | 3404.662 | 1779.220
Ekleme | 8481.375 | 6248.598 | 23.696 | — | 95.281
Arama | 8434.430 | 5946.067 | 23.360 | — | 93.409
Silme | 8202.476 | 4383.538 | 20.129 | — | 92.321
Tekilleştirme | 4726.053 | 4735.509 | 85.585 | — | 7.984
İndeks | 18.112 | 65.969 | 31.921 | — | 1.392
Sayma | 3.360 | 35.088 | 33.056 | — | 3.392
Karşılaştırma | 18.273 | 55.856 | 4.401 | — | 3.456
Bölme | 26.672 | 76.305 | 46.401 | — | 28.177
Kod noktaları | 36.560 | 245.123 | 193.842 | — | 37.665
JSON UTF-8 | 45.280 | 261.299 | 50.401 | — | 14.944
JSON tamsayı | 67.521 | 541.526 | 240.435 | — | 23.985
Toplam | 70.353 | 79.265 | 60.401 | — | 77.281
En küçük | 68.529 | 73.072 | 46.352 | — | 74.721
En büyük | 71.409 | 76.944 | 44.849 | — | 71.793
Süzme | 903.962 | 2468.780 | 1671.443 | — | 862.362
Eşleme | 13296.422 | 13340.550 | 13363.590 | 7570.021 | 14713.494
Eşle ve indirge | 13263.317 | 13479.815 | 13259.557 | 6493.993 | 16646.171

Matrisler kare tam32, girdiler (i×j) mod 7 ve (i+j) mod 5.
Sıralamalar 262145 öğe, eşlem 8192 yuvada 4096 klasik tablo çakışması,
küme 8192 öğede iki tekrar, metin 65536 ASCII harf ve sonda bir virgül,
JSON dizgisi 65535 harf, sayı 4096 kez 18 basamak, dizi 1048576 öğe,
eşleme ve indirgeme 32768 öğede 512 tur. Eşlemdeki hız farkı özellikle
kötü kova dağılımını da içerir. Genel bir hız oranı olarak yorumlanmamalı.

C karşılıkları yalnız ölçülen girdileri işler. Elle düzenlenen sütun
bloklu matris, bayt sıralaması, karıştırılmış kova, dar aralıkta doğrudan
küme dizini, libc araması, ASCII dizgi ve sabit uzunluklu sayıyı kullanır.
Bazı döngülerde iki C sürümü aynı kaynaktan derlenir. Bu sütun makinenin
mutlak üst sınırını kanıtlamaz. C dizgi yolu tam JSON ayrıştırıcısı
değildir. Tek çekirdek sonuçları 16 karede birbirine yakındır. 1024
karede 494,25 → 41,80 ms, dört koşucuyla 41,22 ms ölçüldü. 512 karede
tek çekirdek daha hızlı. Her iki durumda da ölçüm yolu açık seçilir.
