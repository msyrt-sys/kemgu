# Dalga 151 · açık uygulamaların bellek ömrü

## A · Dosyalar

Önceki deneyin aynısında (`omur140/devir.py ... dosyalar --pencere`) 256 ısınma ve 1.000 yenilemede iki mimaride de canlı kullanıcı yığını 294.336 B arttı. Doğrusal eğim 258,5629 B/iş, en büyük mutlak artık 25.041,16 B. Etkin döngüde tahliye sayısı sıfırdı. ARM64'te kullanılan çerçevelerin eğimi 257,6756 B/iş, x86_64'te sıfırdı. İki çekirdek yığını da değişmedi.

Yeni kapı `kullanici_main` üzerinden pencereyi veya iki paneli açar. Geçici kaynakta olay beklemesinin yerinde gerçek FAT dizinini okur. Pencerede her seferinde glifleri de yeniler. Aynı 16 KiB çalışma alanına önce `/ev/veri`, sonra `/ev/bin` okunur. Tamponun ilk baytı değişmeli, ilk dizinin `a.txt` adı ve iki baytlık dosya etiketi korunmalı. Sonraki her turun başında eski adı ve etiketi yeniden doğrular. Her örnekte gerçek ekranı çizer ve QMP ekran dökümünde ikinci satırdaki seçim renginin değişmesini bekler. Piksellerin sol tarafına seri ölçüm çıktısı da yazılabildiğinden sağ şerit karşılaştırılır.

Kısa ARM64 deneyi önce 662,85 B/iş büyüdü. Ad kopyasını bölgeye almak ve pencereyi tahliyeli derlemek tek başına yetmedi. 512 KiB başlangıç eşiğiyle 512. turda hâlâ sıfır devir ve ısınma sonrasında +196.752 B ölçüldü. Dosyalar bu yüzden kendi eşiğini sıfıra ayarlar. Çalışma zamanı ve diğer süreçlerin eşiği değişmez. Panel zaten `iken doğru` kullanıyordu. LLVM'de pencere bir GeDurum, panel iki GeDurum kökü taşıyor. Pencere ayrıca GePencere, PencereMasa ve fontu taşıyor.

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

| Mimari | Canlı kullanıcı B | Çekirdek B | Kullanıcı / çerçeve / çekirdek B/iş | Devir | Isınma tepe µs | Sonraki tepe µs |
|---|---:|---:|---|---:|---:|---:|
| ARM64 | 278.928 | 2.651.664 | 0 / 0 / 0 | 6.000 | 33,312 | 195,968 |
| x86_64 | 278.928 | 3.364.384 | 0 / 0 / 0 | 6.000 | 4.435,572 | 4.859,720 |

İlk x86_64 koşusunda 256. turda görülen 10.940,063 µs tüm seri boyunca maksimum kaldı. Sonraki ölçümde ilk 256 devrin tepe süresini ayrı tuttum. 8 ms sınırı sonrasındaki **bütün** devirlere uygulanır. Ölçüm yeni bölgenin kuruluşundan sonraki eşiğin hesabına kadar sürer. ARM64 sanal sayaç frekansı ve x86_64 kalibre edilmiş TSC kullanılır. Bu süre tam kare çizim süresi değildir. Örnek ekranlarında takılan seçim görülmedi. Her karenin sunum zamanını veya fiziksel ekranı ölçmedim.

## B · Ortak oturum

`masaustu terminal 1` içinde gerçek pencere açma yordamı ile Dosyalar ve Tarayıcı da açılır. Bir sanal saniyede Terminal'e bir harf yazılıp silinir, Dosyalar FAT'tan listeyi okuyup konsoluna çizer, Tarayıcı iki ayrı HTML başlığını sırayla ayrıştırıp çizer. Her beş sanal dakikada üç pencere de açık olmalı ve masaüstü sunulmalı. Bu, 3.600 işlik hızlandırılmış bir saatlik yük modelidir. Ağ gecikmesi, işletim sistemi saatinin hızlandırılması ve bir saatlik duvar süresi bu modele dahil değildir. Masaüstünün yerleşik Dosyalar penceresi ve bağımsız dosyalar.elf ayrı kod yollarıdır.

ARM64'te beşinci dakikadan 60. dakikaya kadar önce canlı ELF +1.246.096 B ve çerçeveler +1.273.856 B büyüdü. Genel bölge 384,8005 B/tur arttı. Ayrı tarayıcı ölçümünde yalnız sayfa açılıyordu. Karma yükteki web_ciz, araç çubuğu, adres ve başlığı dosya_satir ile çiziyor, orada utf8_coz geçici diziler oluşturuyordu. Artık masa_gecici_ciz bu çağrıya özel bölgeyi bırakıyor. Kalıcı konsola kod değerleri yazılıyor. web_planla ve web_paket_ac tarafından ayrı ayrı yönetilen yerleşim ve sayfa bölgeleri korunuyor. Masaüstünün tamamına tahliye eklenmedi.

Aynı konukta onarımdan sonra 300–3.600 arası 12 örnekte kullanıcı 1.542.384 B, genel bölge 199.672 B, çekirdek 2.651.664 B, boş çerçeve 2.800. Bütün sütunların eğimi, sapması ve net farkı sıfır. Çerçeve baytları kullanıcı sayfalarını da içerdiğinden bu üç ölçüyü üst üste toplamadım.
