# Dalga 204 döngü ölçümleri

## Taban ve engeller

Clang 18.1.3, ARM64 Linux. [Üreteç](../../tests/dongu204/bicimler.py)
51 ayrı işlev ve C karşılığını veriyor. C'de de aynı dizi başlığı,
yerel boy okuması ve açılmayan işlev çağrısı var. C ve KEMGU için ayrı
tamponlar kullanılıyor. Her turun sonunda üç tampon ve dönüşlerin toplamı
karşılaştırılıyor. Bir ısınma ve dokuz dönüşümlü tur, iki tarafta da
`1 + 524288 / öğe` çağrı. İş parçacığı CPU süresinin ortancası alınıyor.
Küçük girdilerde bir nanosaniyenin kesirleri bile sıralamayı değiştiriyor.

Tabanda üç ana boyun 130/153 satırında C süresi / KEMGU süresi ≥ 0,90.
İki büyük boyda 48 ve 49, 64 öğede 33 biçim geçti. Engellerin sıklığına
göre -O3 IR bulguları aşağıda.

* Küçük boyda başlık yükünden önce `icmp eq ptr` ve `select ... @kdl.bos`
  var. Birden çok dizide her başlık için tekrarlanıyor. Sonra genişlik,
  aralık ve yazan döngüde LLVM'in `diff.check` ayrıklık sınaması var.
  Tek ve çok alanlı yapıda ARM64'te üç sınır da vektör yükü üretti.
  Görevdeki örnek bu tabanda aynı sonucu vermedi.
* `iki_adim` hızlı yolunda `add i32 ..., 2`, `sext i32`, `icmp slt`
  kaldı. Kapıda `icmp sle i64 ..., 2147483647` var. LLVM son adımın
  sarmadığını döngüde kullanamadı. C tarafında sekizli yük ve
  `shufflevector` var.
* `ic_ice` içinde satır erişiminden sonra ayrı panik kenarı, göze
  genişliği ve `kdl.al_genel` yolu kaldı. İç yük skaler.
* `ters_yaz` iki vektör yükü ve iki vektör yazması içeriyor. Başlık
  seçimleri, ilk indis hesabı ve `diff.check` de kalıyor. 8192 öğedeki
  sürenin tamamı bu sabit giderlerle açıklanamıyor.

Geçici IR deneyinde ilk genişlik sorusundan önce boş başlığı yavaş
kola ayırmak ve yalnız kanıtlı ikinci adımı işaretlemek 64 öğede 41,
8192'de 49, 1048576'da 50 geçiş verdi. 1/8/16 öğede taban süresinin
deney süresine oranının ortancası 1,17 / 1,06 / 1,05 oldu.

## Sonuç

Yapılan iki değişiklik: ilk dizi başlığı boşsa doğrudan yavaş kopyaya dallanma (yalnız konak hedefi, eklemesiz sayılı döngü) ve
birden büyük sabit adımlı sayacın son artışında `nsw` (kapı `son + adım <= 2147483647` koşulunu zaten soruyor). Denetim kaldırılmadı.
`calistir_dongu204`: 51 biçim, 100000 rastgele eşlik, 12 sınır aşımı, bozmaların hepsi yakalandı.

* **C204-001 (açık):** `ic_ice` iç yükü skaler: satır erişiminden sonraki panik kenarı ve `kdl.al_genel` yolu kalıyor.
* **C204-002 (açık):** 64 öğede kapının sabit gideri (genişlik, aralık, `diff.check`) kimi biçimde C'nin gerisinde bırakıyor.
