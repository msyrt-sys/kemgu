# 1.0'a ne kaldı?

Depo kökünde Python 3.11+, Git ve GNU make ile çalışır. Araç make'in
soru kipinden tarifleri okur. Kendisi test, ağ veya donanım işlemi başlatmaz.

```sh
python3 -B -X utf8 tools/kabul/durum.py
python3 -B -X utf8 tools/kabul/durum.py --json
python3 -B -X utf8 tools/kabul/durum.py --takim tools/kabul/takim.txt --md
python3 -B -X utf8 tools/kabul/durum.py --kayitli --md
```

[Ölçütler](olcut.tsv) tek kaynaktır. Her satırın kimliği, iddiası, eşiği,
kapısı, kanıt türü, haritaya ek dosya desenleri ve ilgili karar kaydı var.
Kısa kapı adlarının önüne otomatik ölçümlerde `calistir_` gelir. Çizgi,
kapının veya kararın bulunmadığını gösterir. Karar numarası kapanış kanıtı
sayılmaz. Aynı kapı farklı eşikleri ayrı sonuçlarla ölçebilir.

## Kanıt seçimi

- Açıkça verilen takım dosyası önceliklidir. Aksi halde varsa
  `build/zaman.tsv`, yoksa [depodaki ölçüm](takim.txt) kullanılır.
  Bir koşumun eksikleri başka koşumun yeşilleriyle doldurulmaz.
  `--kayitli` yerel build dizinini yok sayar. Hedef belgesinin iki
  kabul155 işareti arasını işaretler dahil bu kipin Markdown çıktısıyla
  yenile. Kapı izlenen dosyaya yazmaz.
- Zaman dosyası gerçek kabuğun dört sütununu okur. Sırasıyla hedef,
  başlangıç ve bitiş (Unix saniyesi), çıkış kodu gelir. Bölünmüş
  koşucunun beşinci sınıf sütunu da desteklenir. Aynı hedefin herhangi
  bir satırı hata verirse sonuç açık kalır. Günlüğü zaman dosyasına
  komşu `kapilar/calistir_AD.log`, `gunlukler/calistir_AD.log` veya
  `calistir_AD.log` olarak sakla. İlk satırda ölçülen temiz ağacın
  `commit=<git karması> tarih=YYYY-AA-GG` bilgisi, altında gerçek kapı
  çıktısı bulunur. Tarih ilk zaman satırının UTC günüyle eşleşmelidir.
  Zaman dosyası tek başına ölçülen commit'i ve atlamaları göstermez.
- `--takim` aynı başlığı taşıyan ham make günlüğünü de kabul eder.
  Bu durumda yanındaki zaman.tsv veya zaman.ham.tsv kodları verir.
  Ters yönde de zaman kaydı yanındaki make.log okunur. Kapıya ait ayrı günlük
  yoksa ortak günlük kullanılır. Ortak hatalar ve atlamalar ilgili
  kapılara ayrılamıyorsa olumlu sonuç verilmez. En taşınabilir biçim
  [örnekteki](takim.txt) tek dosyadır. Başlıktan sonra her kapı için
  `KAPI calistir_AD rc=0` satırı ve ardından o kapının birleştirilmiş
  standart çıktı ve hata günlüğü gelir. Kod gerçek make çıkışıdır.
  Aynı kapıyı iki kez yazma. Eksik, bozuk veya çelişen kaydı düzelt.
- Kırmızı üç işaretten okunur: sıfırdan farklı çıkış kodu, make'in
  `make: *** … Error` satırı ve raporların 🔴 işareti. Günlükte geçen
  "hata", "kırmızı", "atlandı" sözcükleri karar vermez, yeşil kapılar da
  bunları yazar. Atlamanın tek biçimi satır başında
  `ATLANDI (neden): ne ölçülmedi` bildirimidir
  ([atlama.py](../kapi/atlama.py)). Bir atlama olumlu sonucu engeller.
  Kaynaklardaki bütün bildirimler bu biçime karşı taranır.
- [Fiziksel kayıtlar](fiziksel.tsv) ayrıca okunur. Yeni ölçüm aynı
  kimlik için daha ileri bir tarihle eklenir. `geçti` veya `kaldı`
  yalnız imaj commit'i, kaynak ve ölçüm özetiyle yazılır. Bu bir
  operatör beyanıdır. `iz` eski belgenin tarih ve commit'ini gösterir,
  hiçbir zaman donanım kabulü vermez. G6 ve kart adları fiziksel
  deneyin adıdır. QEMU kapıları fiziksel satırları kapatmaz.

## Sonuç

Her madde için `--json` tam günlük, kaynak, tarih, commit, takım üyeliği
ve gerekçeyi verir. Kapısı olmayan iddia ölçülmüyor. Kanıtı eksik, kırmızı,
atlanan veya eşiği aşan madde açık. Kullanıcı kararı hiçbir günlükle
kapanmaz. Git geçmişinde bulunmayan veya HEAD'in atası olmayan commit
bayat sayılır. Kapı haritasındaki ilk desen, ek + desenleri, açıkça bütün
takımı seçen desenler ve ölçütün ek yolları taranır. Aradaki commit'ler,
geri alınmış değişiklikler, çalışma ağacı ve yeni dosyalar dahildir.
Haritada karşılığı olmayan dosya için ek desen gerekebilir. Tam geçmiş
olmadan eski kanıtın güncelliği doğrulanamaz.

Rapor çıkış kodu okumanın başarılı olduğunu bildirir. Kabul için bütün
satırlar karşılanmalıdır. Tabloyu ve sabotajları denetlemek için
`make -j2 -f tests/drivers/Makefile.drivers calistir_kabul155` çalıştır.

## Dış kanıtlar

[Üç kayıt komutu](../../belgeler/Kabul_Kaydi.md) çevrimdışı çalışır.
Sorumlu kişi ham dosyaları saklar. Araç dosyanın özgün baytlarından
SHA-256 üretir. Karma arşivdeki dosyayı bulmaya ve karşılaştırmaya yarar.
Kaynağın gerçekliğini ve ağdaki son durumu operatör doğrular.

| Madde | Üreten ve zorunlu kanıt | Hangi durumda yeniden ölçülür |
|---|---|---|
| H1.6 | Entegrasyon sorumlusu G6-tam özetini ve aynı commit için bütün kapıları içeren `--takim` günlüğünü saklar. | Derleyici, çalışma zamanı, sürücü, testler, G6 araçları veya yapım tarifi değişince. |
| H1.11 | Yayın sorumlusu yayımlanan kopyadan `git show-ref --tags` alır. c-kahin-son nesnesi yereldekiyle aynı olmalı ve son C commit’ine açılmalı. | Etiket silinince, taşınınca veya C arşiv tabanı değişince. |
| H1.14 | CI sorumlusu KEMGU CI koşusunu ve aynı koşunun Windows ile Linux işlerini kaydeder. | İş akışı, tohum, derleyici, çalışma zamanı veya Makefile değişince. |
| H5.11 | Otomatik G6 koşucusu her main birleşmesinin imajı ve KABUK_HAZIR satırı için ayrı günlük sağlar. | Yeni birleşme veya G6 aracı değişikliği. |
| H8.3 | Donanım sorumlusu kılavuzu izleyerek aynı imajı PXE ve USB ile açar, iki seri günlüğü saklar. | G6 veya kurulum kılavuzu ya da G6 araçları değişince. |

[dis.tsv](dis.tsv) sütunları sırasıyla ölçüt, ISO gün, tam commit,
kanal, kaynak, sonuç (`geçti` veya `kaldı`), tekil koşu kimliği ve
günlük karmasıdır. CI kaynağı koşu/iş, kimliği koşu-iş, karma iki işi
içeren JSON dosyasınındır. G6 kaynağı dosya ve satır numarasıdır.
Kılavuz [fiziksel.tsv](fiziksel.tsv) düzenini korur. Kaynağı
`koşu@karma:satır`, ölçümü `PXE=KABUK_HAZIR USB=KABUK_HAZIR` olur.
Karma PXE ve USB dosyalarının SHA-256 özetlerinin bu sırayla
birleştirilmiş 64 baytının SHA-256 değeridir. Satır PXE kabuğunu gösterir.

H5.11, D-984 onayından sonraki ilk ebeveyn birleşmelerini yerel
`origin/main` üzerinden okur. Bu başvuru yoksa yerel `main` kullanılır.
Güncel geçmişe göre eksikler terminalde ve JSON'da tek tek gösterilir.
Kullanıcı son kaç birleşmenin yeterli olduğuna karar verirse
`olcut.tsv` içindeki eşik metninin sonuna ` · son N birleşme` eklenir.
Sayı yokken eksiksiz kayıt dahi kullanıcı kararı bekler.

## Birden fazla kaynağa dayanan ölçütler

- H0 ve H1.12 için derleme_olcum günlüğündeki `C-SON` satırı
  [C tabanının](../../test/olcum/c_son.json) kimliğini, makine
  türünü ve her kipte yedi CPU µs / RSS KiB çiftini taşır.
  [Yeniden üretim](../../docs/drivers/codex156_bulgular.md) yalnız yerel
  geçmişi kullanır. En küçük süre ve en büyük bellek karşılaştırılır.
  C kaldırılırken yazılan göreli sayılardan ham süre türetilmez.
  Tohum ölçümü ayrı kalır. Girdiyi ve son C kaynağını içermeyen sığ
  kopyada bu karşılaştırma ölçülemez. H0.6 dört zorunlu eşik için
  `C-SON-SERT 4/4` de ister. Derleme kapısı başarısızsa kabul verilmez.
  Spark'ın tabanı kayıtlıdır. Başka makinede (HP, CI) son C derleyicisi git
  arşivinden orada kurulur, iki derleyici aynı çekirdekte dönüşümlü ölçülür.
  Aşım ancak beş tur biterse hatadır. H0.3 yalnız Spark ölçümüyle
  karşılanır. C kurulamazsa her madde için
  `ÖLÇÜLMEDİ (neden): C-SON H0.n` yazılır. Kapı yeşil kalır, madde
  "ölçülmüyor" olur, durum.py ve koşucu bu satırları sayar.
- H1.6 için `KAPI dalgaNN-AD rc=0` biçimi de desteklenir. Üç takımın
  make grafında tarifi olan bütün kapıların tekil sonuçları, dolu
  günlükleri ve aynı commit için fiziksel G6-tam kaydı gerekir.
  Kabul155 kapısı iki konak ikilisi de mevcut ve özdeşse ortak SHA-256
  değerini yazar. Eşlik satırı, tohum ve sabit nokta imzaları zorunludur.
  [Sentetik takım](../../tests/kabul156/kapi.py) okuma yolunu sınar.
- H2.2 için derleyici listesini eski 41 sözcüklük sayımla karşılaştır.
  Eşiği değiştirme yetkisi dil sahibindedir. H2.3 ve H3 için JSON
  çıktısında `dil.baglar` cümle, olumlu örnek, ihlal, inceleme ve
  bozma bağlarını gösterir. `dil.acik` yanlış kabul, veri yarışı ve
  sessiz yanlış kayıtlarını içerir. Kaynağı LOOP.md görevlerinin sınıf
  etiketidir: SESSİZ YANLIŞ, varsayılan veya kayıp, YANLIŞ KABUL, VERİ
  YARIŞI, GÜVENLİK. Kitaplık (`stdlib/`, `kütüphane/`) bulguları da bu
  etiketle yazılır, araç kitaplığı kendisi sınamaz. Yalnız "sessizce"
  diyen karar soruları etiket almadıkça sayılmaz. Aynı kimlik hem kapalı
  hem açık yazılıysa çelişki açık bulgu sayılır. Açık kayıtlardan bağımsız olarak
  dil_tanimi, dilkural129, garanti, inceleme ve kabul155 sonuçları
  aynı commit'ten gelmelidir. H3.2 bunlara kural156'yı ekler: dokuz
  taahhüdün kuralı derleyicinin build/ altındaki kopyasında kapatılır,
  bağlı program artık yakalanmamalıdır. H4.4 doğrudan Hız paragrafına bakar.
