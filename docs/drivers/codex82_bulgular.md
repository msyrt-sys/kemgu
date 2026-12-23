# H1(e) ölçüm notları

## Öncelik ve açık farklar

`test/gomulu_korpus/acik.tsv` bilinen açıkların sahibidir. Miras tablosunda
aynı kaynağa giden yedi farkın her iki çıktısı da denetlenir. En önemlisi
`linear_9f8de32eb3.kem`. T87'de alan bir kez taşınır, kabuğun imhası
geçerlidir. C OK, KEMGU L002:5:30. Diğer altısında ikisi de reddeder.
Bu satırlar ortak altın sayılamaz. Düzeltmede açık kaydını kaldırıp miras
tablosunun son sütununu `-` yapın ve iki sürücüyle tekrar ölçün.

## Ölçümün sınırları

- `test/test_llvm.c`, `test/test_simd_llvm.c` ve `test/test_snapshot.c`
  çalıştırılabilir sürücüyü çağırır. C çekirdeği bağlı değildir. Bu
  sınamaları silmeyin. `llvm_dogrula` doğrudan C işlevine kusurlu IR verir.
- C'nin `ifade_tipi` yardımcısı ifadeyi geçici bir tam32 sabitine sarar,
  yalnız sağ yanı denetler. 46 örnekte gerçek parametre, işlev, yapı, modül
  ve beklenen tür kullanılmasının nedeni bu. Tanı satırları yeni kaynakla
  ölçüldü. LSP istekleri C oturumunun kendisinden, JSON cevapları her iki
  sunucudan alındı. Beş açılış belgesi aynı adlı .kem ile eşlenir.
- Ayrıştırıcının bozuk girdide `--ast` çıkış kodu C'de 1, KEMGU'da 0
  olabiliyor. Her iki sürücüde tanı dizisini `--checkdump` ile sınadım.
  parser:524 ve :577'de kurtarma düğümleri farklı. Bu iki C sınaması ağacın
  biçimini istemez, sonlanma ve hata sınırını ister. Diğer beşinde ağacı
  da karşılaştırıyorum.
- Metin sabiti IR'de statiktir. Kaçış zincirini görünür kılmak için aynı
  bağları açık Dizi türüyle kurdum. İşlev başına sıralı bölge operandı
  ölçülüyor. C'nin ara tablosu ile son IR ayrı aşamalardır. escape:299
  (skaler eleman dönüşü) ve :484 (yerel yapının alanı) için ara analizdeki
  muhafazakâr CAGIRAN işareti son IR'de yok. İki sürücü de yerel tahsis
  ediyor. Bu iki iç işaretin birebir korunacağı iddia edilmiyor.
- Sayısal WCET ve C bellek nesneleri CLI'dan okunamıyor. `rt_kahin`
  C sondası çevrimleri ölçer, KEMGU yolu yalnız tanıları ölçer.

## Kip bağımlılığı

Yüzey haritası üreticisi alt make'in ortamını kullanıyor. Taban dalda
`selfhost` için 186 (varsayılan) ve 220 (KEMGU_TEK=1) kapı ölçtüm.
İzlenen belge ikinci kiple uyumlu. Haritayı üretirken ve denetlerken
`KEMGU_TEK=1` kullanın. Üreticinin kip seçimini sabitlemek bu dalganın
kapsamı dışında.
