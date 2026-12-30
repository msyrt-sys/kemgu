# Dalga 248 ilerlemesi

Başlangıç 17.40 TSİ. Görev commit'i `0567c4507`, ebeveyni `3043b446a`.
Tam, geniş ve dayanıklılık takımları kullanıcı eki uyarınca entegrasyona bırakıldı.
Seçiciyi her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 0567c4507`
ile önce denetliyorum. Tam takımı seçerse çalıştırmıyorum.

1. 17.49 · ARM çekirdeği ve PC önkoşulları geçti. Dalga 218 girişinde iki
   mimaride 7 pencere ölçüldü. Başlangıçta ikinci çeviri kancası ilkini
   ezince 14 işaret yerine 0 geldi ve ölçüm reddedildi. Ortak geri çağrıyla
   iki konukta sıra 0..14. Boşta ve altı ek pencereyle ARM 1211456 / 2064480,
   PC 1539136 / 2392160 bayt. Seçim `test_tumu`.

2. 17.50 · Taban üretim ELF 1352408 / 1551784 bayt. Esnek terminalde
   geçmişi ilk tuşa bırakınca boşta 1090048 / 1417728 bayt kaldı.
   121408 bayt geri kazanıldı. İki konukta da altı açılış geçti. Erken
   ayırmayı geri getiren taban ölçümü yeni bellek tavanını aşıyor.
   Seçim `test_tumu`. İlk tuş ve geçmiş denetimi kapanışta.

3. 17.52 · Ortak 64 satırlık sunum şeridi 32 satır oldu. Menü 26+6,
   çubuk 24, iz 8 satır. Altı açıkken ARM 1779232, PC 1943072 bayt.
   Izgarayı doğrudan son ölçüde açma denemesinde iki konukta da altı
   uygulama toplamı değişmedi. Açılış başına komut kazancı %3 altında
   kaldığı için çıkardım. Seçim `test_tumu`.

4. 17.56 · Tek yuvada 36 turda bölge iadesi uygulamaya göre değişiyordu.
   İlk kapanışta 1057424, ikinci kapanışta 991792 bayt. Oturum ve düzenleme
   bölgelerini çocuk çıktıktan sonra bırakınca ARM 1000 tur 991792 sabit.
   Altı pencereyi birlikte açıp kapatarak testi genişlettim. ARM ve PC
   yeniden 1000 tur geçti. Dolu / tepe 1188544 / 1844864 ve 1352384 /
   2008704 bayt. İlk altı tekrarın muafiyetini de kaldırdım. Seçim `test_tumu`.

5. 17.59 · `calistir_masa231 masa231_pc` 106 sn, rc 0. Her konukta
   12 RGB özeti, 12 tam çizim ve 36 eşik bozması. Son pikselin tek bit
   bozması (1279,799) noktasında reddedildi. ARM panelinde 10000 kare.
   Alan bozmaları 61 ve 63. Seçim `test_tumu`. Ek havuzdan sonra yeniden
   ölçülecek. Altın dosyalara yazılmadı.

6. 18.02 · İlk ARM kapısı 7 açılış, 1000 tekrar, 24 bozma geçti.
   Soğuk derlemeyle 60 sn (QEMU 37 sn) sınırda. Seçim `test_tumu`.
   Tekrarlar sırasında sayacı kapatmayı deniyorum.

Ek havuz 2. tur · Komut sayısında masa, izleyici, belge önce geldi.
PSF eşlemesini bir kez gezdim, boş grafik aralığını atladım, kırpılmamış
hizalı renkli hücrede sekiz pikseli dört yazımla doldurdum. İlk karede
%6,75 / %6,20 ve izleyicide %18,10 / %19,53 azalma. Üretim ELF
ARM 1352496 (+88), PC 1547744 (−4040). Seçim `test_tumu`.

Ek havuz 3. tur · Masa, belge, ayarlar için simge satırını toplu yazma,
hücre adresini ortak kullanma ve benzer tuş kollarını birleştirme
denendi. En iyi düşüş %0,4 altında kaldı. PC ELF aynı. Geri aldım,
`cmp` ikinci tur kaynağı ile eşit. Seçim `test_tumu`.

## Kapanış ölçümleri

- 18.05 · İlk `masa248_pc` 88 sn, 1000 aç-kapa ve 24 bozma geçti.
  60 sn sınırı ARM kısa kapısında. İkinci tur ürünü ile `calistir_masa231`
  38 sn, `masa231_pc` 34 sn, iki konukta altın ekranlar ve tam çizim
  yeniden eşit. Üretim ELF boyutları doğrulandı. `calistir_masa240`
  1 sn (7/7) ve `calistir_x86_masa100` 74 sn geçti.
- Önceki komut sayılarını masa, dosyalar, izleyici ve PC belge satırına
  geri koyunca yedi kırmızı. Geçmişi ve eski şeridi ayrı ekleyince dört
  kırmızı. Eksik giriş, yinelenen işaret ve ilerlemeyen saat bozmaları
  eklendi. Yığını 218'in sayacında örnekledim. Son ölçümden sonra QEMU
  eklentisini sıfırladım. Python derleme ve C uyarı denetimi geçti.

- 18.06 · `calistir_x86_akicilik89` 102 sn, varsayılan 4 örnekte
  belge p95 44,1844 ms. Boşta 52 örneğin 51'inde HLT. Giriş medyanı
  24,407 ms. `calistir_chatgpt_kopru` 60 sn, kart ve 323 test geçti.
- 18.08 · `calistir_masa139` 102 sn, 21 ARM64 adımı, çizim bütçesi,
  144 GOP karesi ve 68 tek piksel bozması geçti. 248 harita parçası
  commit edildikten sonra seçici 13 hedef verdi. İki sürücü şemsiyesini
  kapsayan `test_secili` yerine paralel koşum eki gereği kendi kapılarımı
  tek tek çalıştırdım. Ön denetimde 178, kayıt, kapsam ve taşınabilirlik
  geçti. Sabotaj envanteri bayat. Son yenilemeye bıraktım.

- 18.09 · `dalga43-kilit` 61 sn, 3128 konuk tiki, maskeli giriş,
  yanlış parola ve oturum dönüşü geçti.
- 18.10 · Son ölçüm sürümüyle CPU 15'e sabitlenmiş üçer eşli tekrar
  (12 konuk, 40 sn). Çekirdekten ilk kareye en kısa süre ARM64
  158,27 → 157,02 ms, x86_64 1168,00 → 1181,13 ms. İki fark da
  %3 altında. Eski kaynak `9541e8135` 12 turda ikinci kapanışta
  1451072 → 1385440 bayt ile beklendiği gibi reddedildi (rc 1).
  Ölçülmüş eski değerlerle 11 olumsuz denetim yeniden geçti.
- 18.11 · Son kodda ELF önbelleğiyle `calistir_masa248` 27 sn,
  `masa248_pc` 51 sn. Her birinde 7 ölçüm, 1000 tekrar ve 27 bozma.
  ARM64 `masa102.py terminal` 9 sn, geçmiş, pano, Ctrl+C ve üç betik
  geçti. `calistir_masa218` 33 sn, `masa218_pc` 36 sn, 50'şer olay
  tam çizimle eşit. Hazırlıkta beş küçük RAM kipinde [24] üst bellek
  atlandı. Beş [34] satırı veri sayacı. Görev kapılarında atlama yok.
- 18.12 · Ön denetimde yalnız yüzey haritası ve 158 envanteri bayattı.
  `python3 -B tools/sabotaj/denetle.py --yaz` ve
  `make -j1 uretilenler_yenile` birer kez çalıştı. Envanterde 1103 →
  1113 kayıt, 374 → 384 statik olarak çözülemeyen aday. Yeni on aday
  geçici ELF kaynağındaki dolaylı `olc.degis` çağrıları. Çalışırken
  her biri tek eşleşme gerektiriyor. Hata yok. Geniş takım ölçüm yaşı
  bilinmiyor. Yüzey haritasında kapı sayısı 473 → 474 oldu.
- Son denetimlerin hepsi rc 0. `calistir_sabotaj158` 3 sn,
  `calistir_kapi_kayit` 5 sn (1052 kapı), `calistir_kapi178` 3 sn,
  `calistir_kapi_kapsam` 1 sn (631/631), `calistir_uretilenler`
  5 sn (65/65), `calistir_belge_baglari` 1 sn,
  `calistir_tarif_tasinabilir` 1 sn (215 dosya), `lint` 8 sn.
  Sürücü kapılarında `make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1`
  kullanıldı. Günlükler yerelde `build/d248/` altında.
- 18.13 · Hazır çekirdekle `KEMGU_ELF_ONBELLEK=0 calistir_masa248`
  derleme dahil 46 sn, 60 sn sınırında geçti. Son seçim yine 13 hedef.
  `git diff --check 0567c4507` temiz. 14 yolun tümü kapsamda.
  `3043b446a` ile karşılaştırmada yalnız ilk commit'teki görev dosyası
  ekleniyor. Dosya aynı. İki üretilen tablo en son ayrı commit'te.
  Dal değişmedi, birleştirme, push ve PR yok.
