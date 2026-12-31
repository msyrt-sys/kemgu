# Okuyucu T5

## Sayfa düzeni

Kutu dıştan içe kenar boşluğu, kenarlık, iç boşluk ve içerikten oluşur.
`margin`, `padding` ve `border-width` tek değer veya üst, sağ, alt,
sol sırasıyla dört değer alabilir. `border: 2px dashed blue` ile rengi
ve çizgi biçimini birlikte belirtin. `border-color` ve `border-style`
ayrı da yazılabilir. Her birinin özgüllüğü ve `!important` önceliği
ayrıdır. `solid` kesintisizdir. `dashed` için çizgi ve boşluk uzunluğu
kenar kalınlığının üç katıdır. `none` yer ayırmaz.

`background-color` kutuyu, `color` yazıyı ve varsayılan kenarlığı boyar.
`font-size` yerleşimde T4'ün tamsayı ölçeğini kullanır. Örneğin 32 px
yazıda 8 × 16 glif, 16 × 32 piksel olur. `text-align: center` ve
`text-align: right` içerik alanına göre hizalar.

![İki farklı kutu](../docs/drivers/dalga56_ekranlar/46_kutu.png)

## Sekmeler

Ctrl+T boş sekme açar. Ctrl+Tab sonraki açık yuvaya geçer.
Ctrl+W kapatır. Son sekme kapanınca bir boş sekme kalır.
Sekmeler pencere içindeki oturum çerezlerini ve önbelleği paylaşır.
Form girişleri ve seçili metin sekme değiştirildiğinde bırakılır.
Ağ isteği bitmeden başka sekmeye geçilmez.

Sekme başına 80 bayt durum, 16 geçmiş adresi, son yanıt adresi
(her adres sonlandırıcıyla en çok 2049 bayt) ve 65536 bayt yanıt
ayrılır. Sekiz bayta hizalanmış yuva 100456 bayt, sekiz yuva
803648 bayttır. DOM ve çizim planı yalnız etkin sekmede tutulur.
Dönüşte paket yeniden yorumlanır. Ağ isteği, Set-Cookie ve ziyaret
kaydı tekrarlanmaz. Kaydırma ve yakınlaştırma geri yüklenir.

![Kaydırmayı koruyan sekme](../docs/drivers/dalga56_ekranlar/47_sekme.png)

## HTTP önbelleği

İki yuva birer adres, ETag, zamanlar ve gövde içerir. 67752 baytlık
iki yuvaya ek olarak geçici etiket için 136 bayt ayrılır. Yeni bir
adres geldiğinde önce boş yuva, ikisi doluysa en uzun süredir
kullanılmayan yuva seçilir. Anahtar şema, sunucu, port ve sorgu
dahil istek adresidir. Sayfa içi hedef anahtara girmez.

`max-age` süresinden `Age` çıkarılır. Süresi dolmuş ETag için
`If-None-Match` gönderilir. 304 yanıtı kayıtlı gövdeyi kullanır.
`no-cache` yeniden doğrulama ister. `no-store`, Vary, Set-Cookie,
çerezli istek, POST, yönlendirme ve dış kaynaklı sayfalarda yeni
kayıt yaratılmaz. Önbellek ve sekme paketleri RAM'de yaşar.
HTTPS gövdesi önbellek için diske yazılmaz. T4 adres geçmişi ve
kullanıcının onayladığı dosya kayıtları ayrı işlemlerdir.

![Yerel sunucudan sayfa](../docs/drivers/dalga56_ekranlar/48_onbellek.png)

## Dosya ekleri

`Content-Disposition: attachment` geldiğinde durum satırı alınan bayt
sayısını gösterir. Desteklenen üst sınır 65536 bayt, içerik kodlaması
kimliktir. Enter, tamamlanan dosyayı /ev içinde yeni adla oluşturur.
Esc aktarımı veya kayıt onayını iptal eder. T4 yaprak adı denetiminden
sonra yalnız ASCII harf, rakam, nokta, alt çizgi ve tire kabul edilir.
Baştaki veya sondaki nokta, çift nokta, yol bileşenleri ve 128 baytı
aşan adlar `indirme.bin` ile değiştirilir. Var olan dosya ezilmez.

![Aktarım sürerken iptal](../docs/drivers/dalga56_ekranlar/49_indir.png)

## Ses bağlantıları

Okuyucu ses çalmaz. `<audio src>` veya kaynak belirtilmediyse doğrudan
altındaki ilk dolu `<source src>` için **Ses indir** bağlantısı gösterir.
Adres çözümlenemezse yedek metin kalır. `autoplay` indirme başlatmaz.
Bağlantıyı seçince sunucunun `audio/*` yanıtı da dosya eki gibi işlenir.
Sunucu bir ek adı vermezse dosya adı `ses.bin` olur. Aynı 64 KiB sınırı,
kayıt onayı ve iptal kuralları geçerlidir.

![Ses indir bağlantısı](../docs/drivers/dalga56_ekranlar/51_ses.png)

## Hatalar

DNS, TCP, TLS ve HTTP hatalarında iç sayfada bir açıklama ve
kontrol önerisi görünür. F5 aynı adrese GET gönderir. Form gövdesini
yeniden göndermez. Ctrl+L yeni adres açar.

![Yerel TLS hatası](../docs/drivers/dalga56_ekranlar/50_hata.png)

## Doğrulama

`make -f tests/drivers/Makefile.drivers dalga63-konak dalga63-okuyucu`
konak ve QEMU deneylerini çalıştırır. Python beklenen hücreleri depodaki PSF ile çizer.
QMP ekranı, yerel sunucunun istek dizisi ve konakta okunan FAT içeriği
bağımsız olarak denetlenir. Yukarıdaki PNG dosyaları yalnız örnektir.
