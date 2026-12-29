# Dalga 185 · yerel ARM64

29 Aralık 2026, başlangıç 21.08 TSİ. Görev commit’i `372d8f525`, ebeveyni
`28067cf71`. En çok -j2. Her bölümde seçici önce çalıştırmasız denetlendi.
Tam, geniş ve dayanıklılık takımları paralel koşum eki gereği başlatılmadı.

1. 21.10 · Vektör, görev ve kanal. Beş sonuç ve ARM64 komut kapısı geçti.
   Aynı sonuçlu üç toplamla çarpımı kaldırınca sayaç 1 → 0, kapı kırmızı.
   C185-001–003 kaydedildi. Seçili koşum ilk denemede henüz git dizinine
   eklenmemiş harita girdilerini ölü saydı.
   Dosyalar eklenince kayıt geçti. `make -j2 test_secili TABAN=372d8f525`
   eski yüzey haritası ve `calistir_hedef131` nedeniyle 2 döndü. Henüz hiçbir
   kitaplık dosyası değişmemişken tests/hizos173/is.kem birleşik x86_64-none
   kaynağında T002 (1979, 1996, 2000, 2019). Bu dosya kapsam dışında.
   Üretilenler kapanışa bırakıldı.

2. 21.14 · Matris. 33.318 değer, taşma paniği. Paneli kapatma
   (527.126 → 0 vektör çarpımı), 128 → 64 satır (8.494 → 12.612 saklama),
   dördüncü satırı bozma (266. indis), işçi eşiğini artırma (1 → 0) kırmızı.
   Seçici tam takımı önerdi. Hız 185, 180, 175, stdlib_check ve
   `tests/stdlib/kahin.py matris` (2004 × düz ve ASan+tahliye) geçti.
   Hız 180 iş 15, görev tabanında da 2048 okumayla kırmızıydı. Döngü önü
   denetiminin doğrudan LLVM yüklerini saymıyor. Geniş yolda ilk çarpımla
   başlatıp bir tur kaldırınca 2064 okuma, yeşil. Test değişmedi.

3. 21.16 · Sıralama. Genel 4097 öğe, ayrıca 263.246 çıktı (81 üç
   değerli dörtlü, işaret uçları, 262145 öğede üç görev). Genel yolu tabana
   alma 59.406 → 130.148 okuma. Ağı kaldırma 243 → 0 seçim, tabanı
   kaldırma 3.153.694 → 4.003.358 yazma, görevi kapatma 3 → 0, işaret
   düzeltmesini kaldırma 588. indiste fark. Beşi de kırmızı. Seçici tam
   takım dedi. Hız 185, 175, stdlib_check, stdlib_ithal ve sirali kâhini
   (2004 × iki kip) geçti.

4. 21.18 · Eşlem ve küme. 19.076 çıktı, 9 kapasite, tam dolu tabloda
   1024 yok araması. Mezar yerine boş yazma (6382. indis), izleri eşit
   sayma (1920 → 86001 okuma), tam anahtarı atlama ve tablo_boyut vektörünü
   kaldırma kırmızı. Seçici tam takım dedi. Hız 185, 180, 175, stdlib_check
   ve eslem/tablo kâhinleri (her biri 2004 × iki kip) geçti.

5. 21.21 · Metin, JSON ve dizi. 4142 + 398 + 2136 sonuç ve taşma paniği.
   Arama, bölme, sayma, karşılaştırma, kod noktaları, sayı ve JSON
   dizgisinde vektörü ayrı ayrı devreden çıkarma, vekil kodu geçirme,
   toplamı ve süzmeyi skalere döndürme, min ve maks yönlerini değiştirme
   (12 bozma) kırmızı. Seçici tam takım dedi. Hız 185, 175, 180, stdlib_check,
   stdlib_ithal, std113 (10018 girdi, 10100 sayı) ve dizi/json/metin
   kâhinleri (her biri 2004 × iki kip) geçti.

6. 21.23 · Böl, eşle, indirge. 69.646 eşik altı sonuçta sıfır görev.
   81.939 sonuçlu koşumda sekiz başlatma ve sekiz katılma. 32 turluk
   denemede kopya maliyeti baskın çıktı, alt sınırı 128 tura çektim.
   Geri alma, uzunluğu bir artırma ve toplamı fark yapma kırmızı.
   Seçici tam takım dedi. Hız 185, gorev_rho, kanal_omru ve eszamanli_kosum
   geçti. Süre aracı yedi ayrı süreçte 128 başlatma ve katılma ölçüyor.

7. 21.32 · Yedişer süreçte 23 iş satırı, düz ve elle C, taban, tek ve
   uygulanabilen görevli yol. [Ölçümler ve sınırlar](../../docs/drivers/codex185_bulgular.md).
   İlk ölçümde görülen masraflar için toplam 4 → 16 şeride çıktı, tam
   önek kopyası kalktı, 16–18 basamakta metin dönüşümü kalktı, süzmede
   sonuç kapasitesi ayrıldı. Görevli birleştirme doğrudan girdiye yazıyor.
   Matris işçi sınırı satıra bağlandı. Sayı tabanını bozma, rakam taramasını,
   karşılaştırmayı, eşitlik yolunu, doğrudan sayı yolunu ve süzme sığasını
   kaldırma kırmızı. Son dizi ve JSON kâhinleri 2142 ve 400 sonuç.
   Seçici tam takım dedi. Hız 185, 180, 175, std113, stdlib_check, stdlib_ithal,
   429 bildirimli sözleşme ve dört modülün 2004 × iki kip kâhinleri geçti.

8. Ek doğrulama · Hız 172 (22 iş × 3 ikili), iki kaynak modülünün
   ithalatı, dört başarılı ve dört reddedilen görev başlatması geçti.
   Matrisin yerel dönüşünü boş diziyle değiştirince yalnız ret deneyinde
   32768 yerine 0 geldi ve kapı kırmızı oldu. İthalat örneği tahliye ve
   ASan ile 1, 32768, 4096, 4096 verdi (sızıntı denetimi kapalı). Hız 185
   eski tohumda C185-005 ile durdu, parametre adı değişince geçti.
   Seçici tam takım dedi.

9. Eşik doğrulaması · 128 turda ikinci ölçümde de eşleme yavaşladı.
   256 tura çıkardım. Her alt sınır ayrı ayrı gevşetilince 94225 sonuçta
   0 yerine 2 görev, 256 tur dışlanınca 114712 sonuçta 10 yerine 8 görev.
   Dört bozma kırmızı. Hız 185 iki derleyicide, stdlib_check ve stdlib_ithal
   geçti. Seçici tam takım dedi.

## Seçili koşumun tanısı

İlk bölümdeki Hedef131 hatası ayrıca aynı ELF hazırlayıcısıyla, yalnız
geçici kopyada doğrulandı. `tools/kapi/hedef131.py` içindeki `konuklar`
doğrudan `tests/hizos173/is.kem` veriyor. `build/kemgu --llvm --mimari
x86_64-none` bu birleşimde iki mt_ayir ve iki mt_iade için T002 verdi.
`tools/hizos/hazirla.py` içindeki `program` gibi başına
`runtime/kullanici/ortak/kem_metin_arac.kem` eklenince aynı komut 0
döndü. Kapsam dışı hazırlayıcı ve konukta değişiklik yok.

## Kapanış · 21.39 TSİ, yaklaşık 31 dakika

- Yedi bölüm ve iki ek doğrulama. HIZ185 içinde dokuz deney, 13 sayaçlı
  koşumda toplam 535372 çıktı değeri, ayrıca iki taşma paniği ve yalın
  makine kodu sınaması. Aynı girdilerin farklı kiplerdeki çıktıları
  toplama dahil. Bölüm notlarında 40 derlenebilir bozma denemesi var.
  Son kapı `timeout 60 make -j2 -f Makefile -f tests/drivers/mk/185-hiz.mk calistir_hiz185`
  ile süre sınırında geçti.
- Geçenler — `calistir_hiz185`, `calistir_hiz180`, `calistir_hiz175`,
  `calistir_hiz172`, `calistir_ct_bariyer`, `calistir_sabotaj158`,
  `calistir_kapi_kayit`, `calistir_kapi178`, `calistir_kapi_kapsam`,
  `calistir_kapi_butcesi`, `calistir_uretilenler`, `calistir_belge_baglari`,
  `calistir_belge154`, `calistir_tarif_tasinabilir`, `calistir_chatgpt_kopru`
  (kart + 322 test) ve `make -j2 -f Makefile -f tests/drivers/Makefile.drivers lint`.
- Bütçe kapısında 58 koşucu testinden biri shellcheck bulunmadığı için
  atlandı. Geniş koşum kaydı olmadığı için yerleşim ve kayıt yaşı
  doğrulanamadı. Sabotaj158, 843 kayıttan 119'unu statik olarak çözemedi.
  Bunlardan biri bizim geçici IR değişimi. Kapı değişimden önce dört
  çağrı arıyor ve koşumda dört ret ile sıfır katılmayı doğruluyor.
- İlk belge koşumundaki yinelenen dizi kaydını kaldırdım. Kitaplık
  belgesi zaten Dalga 85 envanterinde olduğundan 185 envanterinde yalnız
  başlık var. Çift uzantılı örnekler için dizin bağlantıları kullanıldı.
  Yüzey haritası ve Sabotaj158 envanteri kendi araçlarıyla yenilendi.
- C185-001–005 ve çok çekirdekli yolların bellek sınırı bulgular
  belgesinde. Genel kapanış paylaşımı ve yeni modüllerin kurulu
  ithalat listesine alınması yapılmadı. Tam takımlar entegrasyona kaldı.
