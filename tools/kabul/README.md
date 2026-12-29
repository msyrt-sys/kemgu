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

[dis.tsv](dis.tsv) makine kayıtlarının aktarım yeridir. Başlığı koru.
Sütunlar ölçüt, ISO tarihi, 40 haneli commit, kanal, kaynak ve sonuç
(`geçti` veya `kaldı`). Ölçüt içinde tarih sırasını koru. Kaynaklar
ağdan sorgulanmaz. Aynı commit ve kanal çifti tekil olmalıdır.

| Madde | Kanal | Kaynak ve kontrol |
|---|---|---|
| H1.11 | etiket | Yayın kaydındaki c-kahin-son adı ve hedef commit, yerel etiket ve arşiv tabanıyla eşleşir. |
| H1.14 | windows-tohum, linux-tohum | En son commit için iki ayrı sayısal koşu/iş kimliği gerekir. |
| H1.6 | G6-tam | Takımın commit’iyle eşleşen tam fiziksel kabul günlüğünün dosya:satır konumu. |
| H5.11 | main-otomatik-G6 | D-984 onay birleşmesi c7003b90 sonrasından yerel origin/main ucuna kadar ilk ebeveyn üzerindeki her birleşmenin otomatik G6 sonucuna ait ayrı dosya:satır konumu, eskiden yeniye. |

H8.3 için [fiziksel.tsv](fiziksel.tsv) içinde kaynak alanı dosya:satır,
ölçüm alanı `PXE=KABUK_HAZIR USB=KABUK_HAZIR` olmalıdır. İki yöntemi
aynı imajla, aynı kılavuzu izleyerek doğrulayan operatör aktarır.
Dış belgelerin içeriği operatörün sorumluluğundadır. Eksik kayıt
ölçülmüyor, geçersiz biçim okuma hatası, eksik çift veya başarısız
sonuç açık kalır. Yerel geçmiş yayın sunucusunun güncelliğini doğrulamaz.

## Birden fazla kaynağa dayanan ölçütler

- H0 ve H1.12 için derleme_olcum günlüğündeki `C-SON` satırı
  [C tabanının](../../test/olcum/c_son.json) kimliğini, makine
  türünü ve her kipte yedi CPU µs / RSS KiB çiftini taşır.
  [Yeniden üretim](../../docs/drivers/codex156_bulgular.md) yalnız yerel
  geçmişi kullanır. En küçük süre ve en büyük bellek karşılaştırılır.
  C kaldırılırken yazılan göreli sayılardan ham süre türetilmez.
  Tohum ölçümü ayrı kalır. Girdiyi içermeyen sığ kopyada ve farklı
  makinede bu karşılaştırma ölçülemez. H0.6 dört zorunlu eşik için
  `C-SON-SERT 4/4` de ister. Derleme kapısı başarısızsa kabul verilmez.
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
  sessiz yanlış kayıtlarını içerir. Açık kayıtlardan bağımsız olarak
  dil_tanimi, dilkural129, garanti, inceleme ve kabul155 sonuçları
  aynı commit'ten gelmelidir. H4.4 doğrudan Hız paragrafına bakar.
