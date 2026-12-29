# Dalga 151 · açık uygulamaların bellek ömrü

## A · Dosyalar

Önceki deneyin aynısında (`omur140/devir.py ... dosyalar --pencere`) 256 ısınma ve 1.000 yenilemede iki mimaride de canlı kullanıcı yığını 294.336 B arttı. Doğrusal eğim 258,5629 B/iş, en büyük mutlak artık 25.041,16 B. Etkin döngüde tahliye sayısı sıfırdı. ARM64'te kullanılan çerçevelerin eğimi 257,6756 B/iş, x86_64'te sıfırdı. İki çekirdek yığını da değişmedi.

Yeni kapı `kullanici_main` üzerinden pencereyi veya iki paneli açar. Geçici kaynakta olay beklemesinin yerinde gerçek FAT dizinini okur. Pencerede her seferinde glifleri de yeniler. Aynı 16 KiB çalışma alanına önce `/ev/veri`, sonra `/ev/bin` okunur. Tamponun ilk baytı değişmeli, ilk dizinin `a.txt` adı ve iki baytlık dosya etiketi korunmalı. Sonraki her turun başında eski adı ve etiketi yeniden doğrular. Her örnekte gerçek ekranı çizer ve QMP ekran dökümünde ikinci satırdaki seçim renginin değişmesini bekler. Piksellerin sol tarafına seri ölçüm çıktısı da yazılabildiğinden sağ şerit karşılaştırılır.

Kısa ARM64 deneyi önce 662,85 B/iş büyüdü. Ad kopyasını bölgeye almak ve pencereyi tahliyeli derlemek tek başına yetmedi. 512 KiB başlangıç eşiğiyle 512. turda hâlâ sıfır devir ve ısınma sonrasında +196.752 B ölçüldü. Dosyalar bu yüzden kendi eşiğini sıfıra ayarlar. Çalışma zamanı ve diğer süreçlerin eşiği değişmez. Panel zaten `iken doğru` kullanıyordu. LLVM'de pencere bir GeDurum, panel iki GeDurum kökü taşıyor. Pencere ayrıca GePencere, PencereMasa ve fontu taşıyor.

Eski üç argümanlı `ge_kes` kaldırıldı. Dalga 99 panel sınaması kaynakta yapıların sonunu bu işlev adıyla buluyor. Aynı adı taşıyan yeni iki argümanlı yordam yalnız dizin kaydının sınırını koyup `metin_kes` döndürüyor. Yol, üst dizin ve çalışma dizini kopyaları doğrudan `metin_kes` kullanıyor. İlk kaydın altıncı baytı da denetleniyor.

### Adres ömrü

| Konum | Adres ve son kullanımı |
|---|---|
| `kullanici_main` | `malloc(16384)` sonucu p, süreç boyunca yeri değişmeyen çalışma alanıdır. Döngü bölgesinden gelmez. Çalışma dizini için `sis_dize(p)` yalnız uzunluk ve kopya alınana kadar kullanılır. argv ve içindeki ilk argümanlar ELF giriş alanındadır. |
| `ge_liste` | `p+bas` dizin kaydı görünümüdür. Satır sonu veya dizin eğik çizgisi sıfırlanır. Böylece `metin_kes` uzunluğu hesaplarken geçerli kaydın dışını okumaz. Liste yalnız bölge kopyasını tutar. `p+4096` bilgi alanıdır. |
| `ge_ac` | a, b ve c sırasıyla p, p+8 ve p+16'daki yuvalardır. Düzenleyiciye yol ve sıfır, görüntüleyiciye gerekiyorsa sabit `--pencere`, yol ve sıfır yazılır. Yolun ham adresi yalnız eşzamanlı `sis_onplan_baslat` çağrısına kadar geçerlidir. Çocuk argümanlarının kopyalanmasından hemen sonra, hata kontrolünden ve beklemeden önce iki veri yuvası temizlenir. c daima sonlandırıcı olarak yazılır. |
| `ge_pencere_yenile` | v'nin adresinden alınan bağlam, tek yenilemenin sınırlı satır döngüsünde eşzamanlı `pnc_satir` çağrılarına verilir. Duruma saklanmaz. Çizim satırı p+12288'deki sabit alandır. |
| `ge_pencere_satiri` | Bağlamı GePencere işaretçisi olarak açar ve değeri aynı çağrıda okur. Satır yordamı dönünce adresin kullanımı biter. Sonraki olayda bağlam yeniden alınır. |

### Kabul ölçümü

QMP duruşlarında kullanıcı ve çekirdek yığınlarından serbest bloklar düşülür. Çerçeve sütunu eksi boş çerçeve sayısının 4096 ile çarpımıdır. Doğrusal eğim, en büyük mutlak artık ve uçlar farkı için izin verilen sapma **0 B**. Genel bölge, etkin bölge ve yığın tepesi de aynı sınırda. Isınmadan sonra 300 iş arayla iki uç dahil 21 örnek.

Aşağıdaki değerler son kodun aynı uzun koşusundandır. Her satırda 6.000 devir ve kullanıcı, çerçeve, çekirdek için 0 B/iş ölçüldü. Isınma sonrası bütün sütunlarda en büyük mutlak artık ve net fark da sıfırdı.

| Yol | Mimari | Canlı kullanıcı B | Boş çerçeve | Çekirdek B | Isınma tepe µs | Sonraki tepe µs |
|---|---|---:|---:|---:|---:|---:|
| Pencere | ARM64 | 278.928 | 3.281 | 2.651.664 | 16,608 | 4.112,352 |
| Pencere | x86_64 | 278.928 | 43.788 | 3.364.384 | 2.493,121 | 4.585,303 |
| Çift panel | ARM64 | 213.296 | 3.290 | 2.651.664 | 31,120 | 43,648 |
| Çift panel | x86_64 | 213.296 | 43.788 | 3.364.384 | 13.026,583 | 4.825,535 |

İlk x86_64 koşusunda 256. turda görülen 10.940,063 µs tüm seri boyunca maksimum kaldı. Sonraki ölçümde ilk 256 devrin tepe süresini ayrı tuttum. 8 ms sınırı ısınma sonrasındaki **bütün** devirlere uygulanır. Önceki uzun kapı x86_64 pencerede ısınmadan sonra 13.794,338 µs ölçtü ve bu yüzden başarısız oldu. Son koşudaki panel ısınmasında da 8 ms aşıldı. Paylaşımlı konakta her çalıştırma için bu sınırı garanti edemiyorum. Ölçüm yeni bölgenin kuruluşundan sonraki eşiğin hesabına kadar sürer. ARM64 sanal sayaç frekansı ve x86_64 kalibre edilmiş TSC kullanılır. Bu süre tam kare çizim süresi değildir. Örnek ekranlarında takılan seçim görülmedi. Her karenin sunum zamanını veya fiziksel ekranı ölçmedim.

## B · Ortak oturum

`masaustu terminal 1` içinde gerçek pencere açma yordamı ile Dosyalar ve Tarayıcı da açılır. Bir sanal saniyede Terminal'e bir harf yazılıp silinir, Dosyalar FAT'tan listeyi okuyup konsoluna çizer, Tarayıcı iki ayrı HTML başlığını sırayla ayrıştırıp çizer. Her beş sanal dakikada üç pencere de açık olmalı ve masaüstü sunulmalı. Bu, 3.600 işlik hızlandırılmış bir saatlik yük modelidir. Ağ gecikmesi, işletim sistemi saatinin hızlandırılması ve bir saatlik duvar süresi bu modele dahil değildir. Masaüstünün yerleşik Dosyalar penceresi ve bağımsız dosyalar.elf ayrı kod yollarıdır.

ARM64'te beşinci dakikadan 60. dakikaya kadar önce canlı ELF +1.246.096 B ve çerçeveler +1.273.856 B büyüdü. Genel bölge 384,8005 B/tur arttı. Ayrı tarayıcı ölçümünde yalnız sayfa açılıyordu. Karma yükteki web_ciz, araç çubuğu, adres ve başlığı dosya_satir ile çiziyor, orada utf8_coz geçici diziler oluşturuyordu. Artık masa_gecici_ciz bu çağrıya özel bölgeyi bırakıyor. Kalıcı konsola kod değerleri yazılıyor. web_planla ve web_paket_ac tarafından ayrı ayrı yönetilen yerleşim ve sayfa bölgeleri korunuyor. Masaüstünün tamamına tahliye eklenmedi.

Onarımdan sonra 300–3.600 arası 12 örnekte iki mimaride de kullanıcı 1.542.384 B, genel bölge 199.672 B ve yığın tepesi 1.739.280 B kaldı. ARM64'te çekirdek 2.651.664 B ve boş çerçeve 2.800, x86_64'te çekirdek 3.429.968 B ve boş çerçeve 43.788 idi. Bütün sütunların eğimi, sapması ve net farkı sıfır. Çerçeve baytları kullanıcı sayfalarını da içerdiğinden bu üç ölçüyü üst üste toplamadım.

### Olay ve ömür envanteri

Başlangıçtan sonra süresiz girdi, süre veya bağlantı bekleyebilen son kullanıcı uygulamaları tarandı. Sınırlı iş tamamlanınca çıkan komutlar, bir defalık tanı programları ve yük üreteçleri dahil değil. Burada süre, programın açık kalabildiği dönem ve ölçülen iş sayısıdır. Girdi bekleme aralığı testte hızlandırılır. İlk 256 iş ısınmadır. Bir satırdaki sıfır yalnız sınanan olay için geçerlidir.

| Program veya pencere | Olay ve bitiş | İş | Önceki eğim B/iş | Karar |
|---|---|---:|---|---|
| Dosyalar ELF | Dizin değişimi, pencere veya panel kapanana dek | 6.000 | İlk deneyde canlı +258,56 | Bölge kopyası ve her olayda tahliye |
| Terminal | Harf ekle ve sil, pencere kapanana dek | 1.000 | 0 | Düzenleme bölgesi yeterli |
| Tarayıcı | Aynı pencerede HTML aç, kapatana dek | 1.000 | 0 | Sayfa bırakılıyor. Çizim için yukarıdaki karma yük de gerekli |
| Masaüstü | Fare hareketinde hasar hesabı, oturum kapanana dek | 1.000 | 0 | Kayıtlar yeniden kullanılıyor |
| İzleyici | Görev satırları, pencere kapanana dek | 1.000 | 0 | Geçici çizim bölgesi var |
| Düzenleyici | Yaz ve geri sil, çıkana dek | 1.000 | 0 | Aynı belge ve geçmişle sabit |
| nc | Bağlantı bitene dek tuşu gönderim tamponuna çevir | 1.000 | 0 | Sabit tampon |
| ssh | Kanal kapanana dek tek bayt ilet | 1.000 | 0 | Paket bölgesi geri sarılıyor. Bu test yerel kanal döngüsüdür |
| sunucu | Durdurulana dek HTTP GET | 1.000 | Canlı +77,5084, net −65.584 B | Zaten tahliyeli. Testere dişini gidermek için her olayda tahliye |
| Saat | Her saniye RTC metni, tuşa kadar | 256 | Bölge +176,04 ARM64, +192,04 x86_64 | Her saniye geçici metinleri bırak |
| Kelime Avı | Sağa ve sola hareket, Esc'ye kadar | 256 | Bölge +32 | Her harekette iki hücre metnini bırak |
| Yılan | Süre sonu, çarpınca yeniden başlat, çıkana kadar | 256 | Bölge +278,925 | Kare metinlerini ve eski oyun dizisini bırak |
| daha | İleri ve geri gezinme, q'ya kadar | 256 | Bölge +64 | Sayfa numaralarını tur sonunda bırak |
| ciz | Fare hareketinde artı işaretini çiz, çıkana dek | 256 | 0 | Yüzey ve tampon sabit |
| goster | Metin penceresini aşağı ve yukarı kaydır, kapatana dek | 256 | 0 | Glifler açılışta hazırlanıyor |
| tablo | Grafik açıkken çıkış dışı tuş, Esc veya q'ya dek | 256 | 0 | Tablo yalnız başlangıçta çiziliyor |

Yedi ek uygulamanın her birinde son koşuda iki mimaride de altı sütunun eğimi, sapması ve uç farkı sıfırdı. İlk dört ek uygulamada düzeltme öncesi genel bölge artışı ARM64'te sırasıyla 45.064, 8.192, 71.400 ve 16.384 B. Küçük artışlar 65.584 B'lık yeni bir yığın bloğu gerektirmediğinde de bölge sayacı bunları yakalıyor. Saatin geçici metin boyu saat, dakika ve saniyedeki baştaki sıfırlara bağlı. Sunucunun ilk eğimi yedi tahliye arasındaki değişimden kaynaklanıyordu. Uçlar farkı negatif olduğu halde aynı işte sabit bellek ölçütünü sağlamıyordu.

Saat'in p alanı, Yılan'ın olay ve çizim alanı, Kelime Avı'nın olay tamponu ve daha'nın dosya ile arama tamponları sabit tahsislerdir. Yılan'da rekor metninin adresi yalnız sis_yaz çağrısında kullanılır. Dizi ve metinler türleriyle döngüye girer. HTTP yanıt başlığı için Dalga 140'ın adres denetimi korunur. Yeni tahliye ayarı yalnız ilgili kullanıcı sürecine aittir.

`olay.py` ile karma deneyde süre sayacı eklenmez. Bu günlüklerde görünen sıfır devir ve süre alanları ölçülmemiştir. HTTP deneyinde ise aynı yerel bağlantıdan 256+1.000 GET sonunda ARM64'te 2.010 ve x86_64'te 2.288 devir ölçüldü. İki mimaride de altı bellek sütunu ısınmadan sonra değişmedi. Isınmayı içeren en uzun HTTP devri ARM64'te 37,392 µs ve x86_64'te 11.687,533 µs idi. 8 ms kabul sınırı Dosyalar için tanımlandı.

## C · Tekrarlama ve karşı deneyler

Kökten, aynı anda tek QEMU ile çalıştırılır. Kısa hedef Dalga 140 üzerinden ARM takımına, uzun hedef `dalga41-uzun` üzerinden dayanıklılık takımına bağlıdır. Geri alma deneyi bağımsızdır.

```sh
make -j1 -f tests/drivers/Makefile.drivers calistir_omur151
make -j1 -f tests/drivers/Makefile.drivers calistir_omur151_uzun
make -j1 -f tests/drivers/Makefile.drivers omur151_boz
```

Kısa hedef 256 ısınma ve 256 ölçüm turu, uzun hedef Dosyalar'da 256 ısınma ve 6.000 ölçüm turu kullanır. Örnek aralıkları sırasıyla 64 ve 300 turdur. Dosyalar'da her ölçüm turu bir tahliye gerektirir. IR denetimi, zamanlayıcı eklenmeden önce pencere ve panel gövdelerinde birer tahliye başlangıcı ve eşik hesabı arar. Zamanlayıcının ilk 256 devri ayrı sayılır. Her yürütmede iki döngünün de IR'si ve o çalıştırmada seçilen döngünün gerçek devir sayısı kontrol edilir.

`omur151_boz` çalışma ağacına dokunmadan her girişimi temiz kullanıcı kaynağından kurar. Derleme hatası, konukta zaman aşımı veya beklenmeyen bir çıkış başarı sayılmaz. Bayrak deneyinde eşik yordamının tanımı geçici kaynakta kalır ki bağlama tamamlanabilsin. Panelin koşullu döngüye çevrilmesi, tabanda zaten güvenli olan ikinci döngüyü de kâhinin izlediğini sınar. Değişen dört uygulamanın tahliye bayrağını ve eşik ayarını birlikte geri alan ilk ayrı denemede Saat ve Yılan yığını 65.584'er B, Kelime Avı ve daha çerçeve kullanımı 8.192 ve 16.384 B arttı.

| ARM64 geçici kopyasında değişen tek koşul | Gözlenen hata |
|---|---|
| Kayıt başına ayrı tahsis | Canlı +15.040 B |
| Tampondan ödünç ad | İkinci dizin ilk adı bozdu, KOPYA151 |
| Sonlandırıcı yok | Altıncı bayt sıfır değildi, SON151 |
| Argüman yuvaları silinmiyor | Başlatma hatasından sonra ADRES151 |
| Dosyalar eski eşikte | Canlı +196.752 B |
| Pencere dış koşullu | Canlı +131.168 B |
| Panel dış koşullu | Canlı +65.584 B |
| Dosyalar tahliyesiz | Canlı +131.168 B |
| Saat eski eşikte | Canlı +65.584 B |
| Kelime Avı eski eşikte | Çerçeveler +8.192 B |
| Yılan eski eşikte | Canlı +65.584 B |
| daha eski eşikte | Çerçeveler +16.384 B |
| sunucu eski eşikte | Canlı eğim +77,5084 B/iş |
| web_ciz kendi geçici bölgesini kullanmıyor | Canlı +1.246.096 B |
