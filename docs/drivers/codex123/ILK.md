# İlk denemelerin 39 satırı

Dalga 122'nin ilk deneme TSV'sinden tek tek alınan satırlar
[test/tani_korpus123](../../../test/tani_korpus123/ilk.tsv) içinde.
Otuz programdan sekizinde hata vardı. Altı dosyada yalnız ayrıştırma için gereken
bağlam, çizim ve halka örneklerinde iki gerçek dosya ve içe aktarma yolu korunur.
Kaynak metni ve kodu satır satır denetledim. Satır numarası sütunu ilk yazımı,
tanının içindeki konum ise küçültülmüş dosyayı gösterir. Aynı satır ve kodun
ilk iletisini aldım. Sonradan denenen P220 bu sayıya girmiyor.

## İlk tanıyı nasıl saydım

Bir satırda önce görülen ileti, yapılacak düzeltmeyi ya da incelenecek dosyayı
doğrudan gösteriyorsa o satırı saydım. Sadece başka bir hatanın ardından
yeniden denetlenecek adları sıralayan satırı saymadım. Bu elle yapılan bir
okunabilirlik değerlendirmesidir. Kullanıcı başarısı ölçülmedi.

- 12 P319 boşluğu, beş L013 karakteri, iki P046 ayrılmış adı gösteriyor.
- Birer P051 ve P010 asıl sözdizimi kuralını, iki T040 dosya ve satırı söylüyor.
- Kalan 16 satır çizim ve halka dosyalarındaki ikincil belirtiler. Adları
  yüklenmeyen modüle kesin olarak bağlamak için yeterli bilgi yok.

Bu ölçütle yeni metin **23/39** satırda doğrudan neden veriyor. Önceki metin
aynı dar ölçütle iki P046'da bunu yapıyordu. Dosya başından okunduğunda sekiz
programın sekizinde ilk tanı doğru düzeltmeyi gösteriyor. Dalga 122'de
anlaşılmaz sayılan 18 satırın ikisi artık dosyayı ve satırı gösteriyor,
16'sı iki toplu satırda. Tabloda bu satırların her adını ayrı gösterdim.

| İlk konum | Kod | Önce | Sonra |
|---|---|---|---|
| ini:18 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| ini:53 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sar:18 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sar:37 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sar:70 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sayac:71 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sayac:76 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| sayac:77 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| takvim:10 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| takvim:39 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| takvim:76 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| takvim:82 | P319 | `generic tip argumanlari '>' ile kapanmali` | `'>=' tek işleçtir. Tipi kapatan '>' ile '=' arasına boşluk koyun.` |
| defter:17 | P046 | `ayrılmış sözcük ad olarak kullanılamaz: uygula` | `Bu sözcük ayrılmıştır. Başka bir ad seçin: uygula` |
| defter:83 | P046 | `ayrılmış sözcük ad olarak kullanılamaz: uygula` | `Bu sözcük ayrılmıştır. Başka bir ad seçin: uygula` |
| stok:52 | L013 | `beklenmeyen karakter` | `Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: â` |
| stok:53 | L013 | `beklenmeyen karakter` | `Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: â` |
| stok:68 | L013 | `beklenmeyen karakter` | `Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: â` |
| stok:88 | L013 | `beklenmeyen karakter` | `Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: â` |
| stok:92 | L013 | `beklenmeyen karakter` | `Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: â` |
| ciz/model:3 | P051 | `'genel' sonrasi tanim bekleniyor` | `Özellik bildiriminin önüne 'genel' yazılamaz. 'genel' sözcüğünü kaldırın.` |
| ciz:3 | T040 | `kullan: modul yuklenemedi` | `Modül yüklenemedi: test/tani_korpus123/test/ornekler/gunluk122/ciz/model.kem ayrıştırılamadı. Önce şu satırı düzeltin: 1` |
| ciz:6 | T007 | `alan erisimi yapi tipi gerek` | `Modülü düzelttikten sonra bu adları denetleyin: T007 boy 6:60` |
| ciz:17 | T007 | `alan erisimi yapi tipi gerek` | `Modülü düzelttikten sonra bu adları denetleyin: T007 boy 12:18` |
| ciz:20 | T007 | `alan erisimi yapi tipi gerek` | `Modülü düzelttikten sonra bu adları denetleyin: T007 en 15:22` |
| ciz:21 | T007 | `alan erisimi yapi tipi gerek` | `Modülü düzelttikten sonra bu adları denetleyin: T007 içinde 16:55` |
| ciz:38 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 Kare 26:18` |
| ciz:41 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 Üçgen 29:18` |
| ciz:45 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 Dikdörtgen 31:14` |
| ciz:5 | T031 | `bilinmeyen ozellik (bound olarak)` | `Modülü düzelttikten sonra bu adları denetleyin: T031 Çizilebilir 5:16` |
| kap/model:10 | P010 | `ifade bekleniyor` | `Halka<T> bir tip yazımıdır. Değeri Halka { … } ile kurun.` |
| kap:3 | T040 | `kullan: modul yuklenemedi` | `Modül yüklenemedi: test/tani_korpus123/test/ornekler/gunluk122/kap/model.kem ayrıştırılamadı. Önce şu satırı düzeltin: 3` |
| kap:13 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 kur 8:20` |
| kap:14 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 kur 9:20` |
| kap:21 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 ekle 10:5` |
| kap:22 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 ekle 11:5` |
| kap:28 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 al 13:13` |
| kap:33 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 al 16:21` |
| kap:38 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 t 19:45` |
| kap:41 | T002 | `tanimsiz sembol` | `Modülü düzelttikten sonra bu adları denetleyin: T002 t 22:39` |
