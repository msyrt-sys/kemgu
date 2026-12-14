# Dalga 43 ilerlemesi

## 1 — Kare profili

- Spark üzerinde x86_64 QEMU/TCG, 1280×800 çözünürlük, sekiz terminal ve 12 sürükleme karesi kullanıldı. TSC örnekleri girdi çözme, pencere düzeni, arka tampon çizimi ve GOP sunumunu ölçüyor. Girdi bekleme süresi örneğe dahil değil. QMP, grafiğin sahibi olan süreçteki son tamamlanmış karenin tablosunu fiziksel bellekten okuyor. [QEMU örneği](dalga43_ekranlar/01_profil.png)
- Profil, kâhinin ürettiği ölçüm ELF'inde etkin. Normal ELF'te profil sembolleri ve `rdtsc` yok. Profil öncesi ve profil kapalı ELF'lerin `.text` bölümleri her iki derleyicide de bayt düzeyinde aynı.
- `make -f tests/drivers/Makefile.drivers dalga43-profil` bağımsız piksel kâhinini ve açık profilde dört aşamanın da pozitif olmasını denetler. Sunum ölçümünü sıfıra sabitleyen mutasyon C ve öz derleyicide ilk karede yakalandı. Günlükler `build/dalga43/profil-*.log` altında.
- Üç koşumda kapalı/açık medyanları C için sırasıyla 72,6 ve 65,3 ms, öz derleyici için 189,9 ve 193,6 ms. Bunlar QMP ekran dökümü dahil konak süreleri. Son karede iki derleyicinin 1280×776 çalışma alanları eşit. Tam ekran örneklerinde görev çubuğu saatinin son rakamı farklı.
- ChatGPT köprüsünün 228 testi, sürücü lint hedefi ve kapı-yüzey haritası geçti.
- `make bootstrap` bu revizyonda tanımlı değil. `make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o` başarılı.

## 2 — Çizim yolu

- Satır bileştirici, pencere sırasına göre yalnız görünür aralıkları çiziyor. Aralıklar kırpılarak dolduruluyor. PSF satır baytları masaüstü açılırken önbelleğe alınıyor. GOP BGRX satır aktarımı bir sözcükte iki pikseli kopyalıyor ve tek piksel kaldığında 32 bit yazıyor. RGBX renk dönüşümü korunuyor. [QEMU örneği](dalga43_ekranlar/02_cizim.png)
- Spark üzerinde aynı 12 karelik iş yükünün üçer koşumu yapıldı. Tabloda koşum medyanlarının medyanı ve her gruptaki en uzun tek kare var. Kâhin iki derleyicide de her karede 45.440 piksel sunulduğunu doğruladı.

| Derleyici | Önce medyan | Önce en uzun | Sonra medyan | Sonra en uzun |
| --- | ---: | ---: | ---: | ---: |
| C | 66,6 ms | 87,2 ms | 24,7 ms | 25,7 ms |
| Öz | 218,1 ms | 375,1 ms | 25,0 ms | 59,6 ms |

- C medyanı %62,9 düştü. Ham çıktılar `build/dalga43/cizim-taban*.log` ve `build/dalga43/cizim-son-*.log` altında.
- Pencere işlemleri, erişilebilirlik, PNG/JPEG ve bozuk duvar kâğıdı, PNG ekran görüntüsü, lint ve kapı-yüzey denetimleri geçti. Tek kalan dolgu pikselini atlayan mutasyon iki derleyicide ELF üretti. Sağ kenar büyütmesinde kâhin `(510, 128)` pikselinde `72839a` yerine `101e30` okudu. Günlükler `build/dalga43/cizim-kapilar.log` ve `build/dalga43/cizim-mut.log` altında.

## 3 — Derleyici farkı

- Her derleyici ve kaynak durumu için üç koşumdan 36 kare örneği alındı. Tabloda değerler milyon TSC birimi cinsinden medyan / en uzun. Çizim medyanındaki öz/C oranı 3,52'den 2,32'ye düştü. [QEMU örneği](dalga43_ekranlar/03_asamalar.png)

| Aşama | C önce | Öz önce | C sonra | Öz sonra |
| --- | ---: | ---: | ---: | ---: |
| Girdi | 0,0023 / 0,0026 | 0,0018 / 0,0030 | 0,0036 / 0,0041 | 0,0025 / 0,0032 |
| Düzen | 0,095 / 0,435 | 0,127 / 0,698 | 0,179 / 0,369 | 0,245 / 0,793 |
| Çizim | 50,71 / 61,57 | 178,58 / 213,18 | 9,62 / 13,58 | 22,27 / 23,47 |
| Sunum | 0,95 / 5,86 | 0,99 / 5,10 | 0,52 / 1,12 | 0,55 / 1,49 |

- Piksel yazma ve kırpma sınırı güncelleme işlevlerinden gereksiz geçici bölge çağrıları kaldırıldı. Öz derleyicinin kalan bölge çağrıları için en küçük örnek ve iki IR kesiti [C43-001 kaydında](codex43_bulgular.md#c43-001--öz-derleyici-piksel-yazarken-geçici-bölge-açıyor).
- QMP tablosu ve bağımsız piksel kâhini iki derleyicide üçer kez geçti. Piksel yazma işlevine bölge çağrısını döndüren mutasyon öz ELF'te yakalandı. Glif bitini tersleyen mutasyon iki derleyicide ilk masaüstü karesinde `(72, 68)` pikselinde yakalandı. Ham günlükler `build/dalga43/asamalar-*.log` altında.

## 4 — Karışık masaüstü yükü

- Tohum 43 ile her turda terminal, SSH, HTTPS indirme, grafik dosya kopyalama, düzenleyici ve Alt+Tab ile pencere geçişi uygulanıyor. Ağ eşleri 127.0.0.1 üzerinde ve QEMU ağı yalnız bu eşlere yönlendiriliyor. Ölçüm aralığı 300 saniye, iş yükü adımları arasında 30 saniye bekleniyor. [QEMU örneği](dalga43_ekranlar/04_karma_yuk.png)
- Hızlı deneme iki derleyicide çekirdek yığını büyümesini gösterdi. Ham ELF verisini tutan geçici bölge artık aktarım sonrasında bırakılıyor. Bölgeyi bırakmayan mutasyon iki derleyicide de bellek kapısında yakalandı. [C43-002](codex43_bulgular.md#c43-002--büyük-elf-okumaları-sonrasında-çekirdek-yığını-büyüyordu)
- Canlı masaüstü yığınındaki büyümeye karşı çizim arka tamponu artık en fazla 256 satır tutuyor. 1280×800 masaüstünün açılışında iki derleyicide 2.662.400 bayt daha az canlı yığın ölçüldü. Pencere, duvar kâğıdı ve kare profili kapıları geçti. İkinci şeridi yanlış hedefe sunan mutasyonu iki derleyicide de bağımsız piksel kâhini yakaladı.
- Şeritli arka tamponla üç çizim koşumunda C medyanı 24,3 ms ve en uzun kare 26,1 ms. Öz derleyicide medyan 31,9 ms ve en uzun kare 59,6 ms. Günlükler `build/dalga43/yuk-serit-perf-*.log` altında.
- Yoğun koşumda QMP yığın okuyucusunun sayfa sınırı varsayımı kırıldı. Okuyucu 4 KiB ve 2 MiB eşlemelerde iki parçayı ayrı ayrı çeviriyor. [C43-004](codex43_bulgular.md#c43-004--qmp-okuyucusu-sayfa-sınırında-duruyordu)
- Düzeltilen okuyucu ve şeritli arka tamponla yoğun koşum 18 dakikayı geçti. C derleyicisi 833, öz derleyici 552 iş yükü adımı tamamladı. Derleyici başına 37 örneğin tamamında boş fiziksel çerçeve sayısı değişmedi ve örnek anında bir süreç vardı. Kısa çekirdek, UEFI, çoklu süreç, boru ve program regresyonları, kapı-yüzey ve lint denetimleri geçti.
- Dördüncü bölümün ek `make -k -j10 --output-sync=target test_tumu_olcum` koşumu Spark'ta 37 dk 29 sn sürdü. Zaman raporunda 263 kapı, çıkış 0, üst düzey geçici dizin sayısı 0 → 0. Açılış süresi kapısının ilk konak medyanı 789,4 ms idi. Çekişmeli yeniden ölçümde konak 518,1 ms ve konuk 401,3 ms ile mevcut eşiğin altında kaldı. Günlük ve raporlar `build/dalga43/bolum4-tam.*` altında.
- Düzeltilen okuyucuyla dört saatlik Spark koşumu çıkış 0 verdi. C derleyicisi 14.400,000 saniyede 464, öz derleyici 14.402,749 saniyede 454 iş yükü adımı tamamladı. Derleyici başına 49 örnek alındı. En uzun ölçüm aralığı C için 300,596, öz derleyici için 302,749 saniye oldu. Ham örnekler `build/dalga43/yuk-kemgu.DXFgkg.csv` ve `build/dalga43/yuk-codegen.XAu6dI.csv` altında. Önceki iki koşumdan sırasıyla 35 ve 10 dakikalık karşılaştırma verisi alındı.

| Derleyici | Masaüstü canlı yığın, bayt | Çekirdek canlı yığın, bayt | `kem_heap_kullanimi`, bayt | Boş çerçeve | Süreç |
| --- | ---: | ---: | ---: | ---: | ---: |
| C | 1.524.112 → 3.885.152 | 1.843.312 → 8.238.128 | 2.351.792 → 8.647.856 | 41.550 → 41.550 | 1 → 1 |
| Öz | 1.589.728 → 4.606.608 | 2.181.248 → 9.166.272 | 3.597.456 → 10.549.360 | 41.354 → 41.354 | 1 → 1 |

- İlk 10 dakikanın ardından alınan 47 örnekte canlı masaüstü yığınının doğrusal eğimi C için +551.118, öz derleyici için +716.370 bayt/saat. Çekirdek canlı yığın eğimi C için +1.571.559, öz derleyici için +1.711.317 bayt/saat. [C43-003](codex43_bulgular.md#c43-003--uygulama-oturumunda-canlı-masaüstü-yığını-artıyor)

## 5 — Bellek baskısı

- 256 MiB x86_64 QEMU konuğunda masaüstü açıldı. Test, konuğun fiziksel ayırıcısı üzerinden geçici olarak 40.430 çerçeve ayırdı. Uygulama 3.594 çerçeve isterken C koşumunda 3.508, öz derleyici koşumunda 3.312 boş çerçeve kaldı. [QEMU örneği](dalga43_ekranlar/05_bellek_baskisi.png)
- Uygulama başlatılamadığında masaüstü “Bellek yetersiz” bildirimini gösterdi. Başarısız başlatmada PID sayacı değişmedi ve çekirdek kabuğu çalışmaya devam etti. Test çerçeveleri bıraktıktan sonra aynı uygulama başarıyla açıldı, çıktı üretti ve tüm süreç çerçeveleri geri döndü. Bulunamayan uygulama genel açılış hatasını gösterdi.
- `make -f tests/drivers/Makefile.drivers dalga43-baski` iki derleyicide geçti. Bildirim bitini kaldıran mutasyon iki derleyicide ELF üretti ve PSF bildirim kâhininde yakalandı. Sürücü lint hedefi geçti. Günlükler `build/dalga43/baski-son.log` ve `build/dalga43/baski-mut.log` altında.

## Ara tam takım 5

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` 22 dk 19 sn sürdü. Zaman raporunda 262 kapı ve çıkış 0. Üst düzey geçici dizin sayısı başlangıçta ve bitişte sıfır. Derleme belleği mevcut tavanlarla geçti. ARM SMP stres ve MCS ilerleme kapıları geçmiş sürelerine göre uyarı üretti ve başarıyla tamamlandı. Günlük ve ham raporlar `build/dalga43/ara5.*` altında.

## 6 — Çökme ve yeniden başlatma

- QEMU'da test uygulaması ikinci terminalde açılır ve kullanıcı süreci hatasıyla çıkar. PSF kâhini ilk terminalin yeniden odaklandığını ve ikinci pencerenin altındaki zeminin açığa çıktığını denetler. Her döngü tam bir yeni PID, tek kalan süreç ve boş çerçeve sayısının başlangıca dönüşünü doğrular. On ısınma turu sonrasında 100 döngü ölçülür. [QEMU örneği](dalga43_ekranlar/06_cokme.png)
- Yeniden açılan terminalin geçici başlatma verisi, uygulama çöktüğünde veya yuva yeniden kullanılmadan önce bırakılıyor. Pencere yanlış kimlikle kapatıldığında iki derleyicinin piksel kapısı başarısız oldu. Bölgeyi bırakmayan mutasyon iki derleyicide ilk ölçülen döngüde +65.616 bayt canlı masaüstü yığını üretti ve bellek kapısında yakalandı. [C43-005](codex43_bulgular.md#c43-005--yeniden-açılan-terminalin-başlatma-verisi-eski-bölgesinde-kalıyordu)
- Süreç başlatıcısı geçici argüman dizisini bırakıyor. Terminal çekirdekteki çalışma dizinini yalnız pencerenin dizininden farklı olduğunda değiştiriyor. [C43-006](codex43_bulgular.md#c43-006--c-derleyicisi-iç-içe-dizi-işaretçisi-dönüşümünde-yanlış-yükleme-türü-üretiyor), [C43-007](codex43_bulgular.md#c43-007--aynı-çalışma-dizinine-tekrar-geçiş-çekirdek-bölgesini-büyütüyordu)
- `make -f tests/drivers/Makefile.drivers dalga43-cokme` iki derleyicide geçti. C koşumunda her örnekte 43.938 boş çerçeve, 1.524.112 bayt canlı masaüstü yığını ve 1.974.512 bayt canlı çekirdek yığını ölçüldü. Öz derleyicide sırasıyla 43.742 çerçeve, 1.589.728 ve 2.181.280 bayt ölçüldü. Menü, belgeler, 256 MiB bellek baskısı ve lint regresyonları geçti. Günlükler `build/dalga43/cokme-100-sonrasi.log`, `cokme-mut-son.log`, `cokme-bolge-mut.log` ve `cokme-son-regresyon.log` altında.

## 7 — Grafik Ayarlar

- Tema, yazı ölçeği ve duvar kâğıdı grafik oturumda önizlenir. Önceki duvar kâğıdının bölgesi yeni resim devreye girince bırakılır. Kurulu sistem görünümü `/ayarlar/erisim` içinde saklar. Klavye, UTC farkı ve DHCP veya sabit IPv4 yapılandırması, mevcut sistem doğrulayıcısından geçerek `/ayarlar/sistem.cfg` içine kaydedilir ve uygulanır. [QEMU örneği](dalga43_ekranlar/07_ayarlar.png)
- `dalga43-ayarlar` PSF piksellerinden açık, koyu ve karşıt temayı, düz zemin ve PNG seçimini, yazı ölçeğini ve klavye girdisini doğruladı. Bozuk IPv4, geçersiz UTC farkı ve eksik görsel için hata satırları ölçüldü. FAT kâhini iki kalıcı dosyayı okudu ve ikinci QEMU açılışında ayarlar tekrar sınandı. Yalnız kısıtlı QEMU kullanıcı ağı kullanıldı.
- Görünüm dosyasının yazımını atlayan mutasyon iki derleyicide canlı piksel denetimlerinden geçti ve bağımsız FAT kâhininde yakalandı. Dalga 42 erişim ve duvar kâğıdı kapıları ile Dalga 41 kalıcı ayar kapısı iki derleyicide geçti. Grafik yardım ve kullanıcı kılavuzu aynı değişiklikte güncellendi. Günlükler `build/dalga43/ayar-*.log` altında.
- Fare hareketi, önceki ağ ayarı kaydı tamamlanmadan gönderildiğinde öz derleyici koşumunda zaman aşımına uğradı. Kâhin artık sonraki tıklamadan önce yeni ağ satırını bekliyor. Spark üzerinde kapı tek başına üç kez çalıştırıldı ve üç koşumda da iki derleyici geçti. Kılavuz dizini yeniden üretildikten sonra lint uyarısız tamamlandı.

## 8 — Oturum geri yükleme

- Kurulu masaüstü Kapat, Esc ve sistem kapanışında açık pencerelerin türünü, sırasını, odağını, boyutunu, konumunu ve terminal dizinlerini `/ayarlar/masa.dat` içine kaydediyor. Açılış, sürüm ve CRC32 doğrulamasından sonra pencereleri kuruyor. Kayıt bozuksa varsayılan terminal açılıyor. [QEMU örneği](dalga43_ekranlar/08_oturum.png)
- `dalga43-oturum` C ve öz derleyicide geçti. Dosyalar penceresi `(338, 250)` konumunda `344×208` boyutuyla geri açıldı. Kâhin odak, pencere kenarları, `/ev/ikinci` terminal dizini ve dosyanın CRC32 değerini QMP pikselleri ve bağımsız FAT okuyucusuyla denetledi.
- Diske yazılmış bir pencere koordinatı değiştirildiğinde kayıt reddedildi. CRC32 karşılaştırması çıkarılan mutasyon iki derleyicide bozuk oturumu açtı ve varsayılan terminal piksel denetiminde yakalandı. Ayarlar regresyonu ve lint geçti. Günlükler `build/dalga43/oturum-son.log`, `oturum-mut.log` ve `oturum-regresyon.log` altında.

## 9 — Çöp kutusu

- Dosyalar, onaylanan silme işleminde dosya veya dizin ağacını `/ev/.cop` altında özgün konumuyla saklıyor. Kopya diske eşitlendikten sonra kaynak kaldırılıyor. Geri alma, eski yolda aynı adlı bir öğe varsa onu koruyor. Boşaltma ayrıca onay istiyor. [QEMU örneği](dalga43_ekranlar/09_cop.png)
- `dalga43-cop` iki derleyicide geçti. QMP kâhini dosya ve dolu dizinin geri alındığını, boşaltmanın iptal edilebildiğini ve onayla tamamlandığını doğruladı. FAT kâhini geri alınan dosyaların içeriğini ve çöp dizininin boşluğunu okudu. Gerçekten sıfır boş kümeli test bölümünde “Disk dolu” uyarısı çıktı ve kaynak baytları korundu.
- Kaynağı bırakıp kopyayı çöpe alan mutasyon, iki derleyicide geri almanın piksel denetiminde yakalandı. Dosyalar, oturum ve lint regresyonları geçti. Günlükler `build/dalga43/cop-gecerli.log`, `cop-mut.log` ve `cop-regresyon.log` altında. [C43-008](codex43_bulgular.md#c43-008--öz-derleyici-seçimlik-diziye-doğrudan-döngü-kuramıyor)

## 10 — Ekran çözünürlüğü

- Ayarlar firmware'in GOP tablosundan `1024×768`, `1280×800` ve `1920×1080` kiplerini sunuyor. QEMU BGA üzerinden geçiş sırasında görev çubuğu yeni kenara çiziliyor, pencereler yeni sınırlar içinde kalıyor. UEFI köprüsü kurulu diskteki seçimi bir sonraki açılışta GOP üzerinden uyguluyor. [QEMU örneği](dalga43_ekranlar/10_cozunurluk.png)
- `dalga43-gop` iki derleyicide üç kipte QMP ekran boyutunu, görev çubuğunu ve pencere konumunu doğruladı. Saat dilimi değişikliği ardından çözünürlük kayıtta korundu. Yeniden açılış seri EFI kaydı ve 1920×1080 pikselleriyle doğrulandı. Geçersiz kip dosyasında firmware'in varsayılan boyutu açıldı.
- Masaüstü boyutlandırmasını kaldıran mutasyon iki derleyicide doğru QMP ekran boyutuna ulaştı ve yeni görev çubuğunun piksel denetiminde yakalandı. Dalga 25 ekran kipi, Dalga 42 erişim, Dalga 43 ayarlar, oturum ve lint geçti. Günlükler `build/dalga43/gop-son.log`, `gop-mut.log` ve `gop-regresyon.log` altında.

## Ara tam takım 10

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` ilk koşumda 22 dk 13 sn sürdü ve çıkış 2 verdi. Beş kapı 105 ve 106 numaralı x86_64 çağrılarının ABI tablosunu, belge kapısı yeni kılavuz sözcüklerinin kök araması beklentisini doğrulayamadı. Çağrılar kullanıcı ABI dosyasına ve tablosuna eklendi, bağımsız kılavuz kâhini güncellendi. ABI denetimi 70 x86_64 ve 25 ARM64 sarmalayıcısını doğruladı. Ana dalın D-954 değişikliği mevcut dala birleştirildi. İlk koşumun saklanan tanıları `build/dalga43/ara10-ilk-tani/` altında.

Aynı komut Spark'ta yeniden çalıştı ve 24 dk 28 sn içinde 262 kapıda çıkış 0 verdi. Derleme mevcut bellek tavanlarıyla tamamlandı. Üst düzey geçici dizin sayısı 0 → 0. Bazı kapılar geçmiş sürelerine göre uyarı üretti ve başarıyla tamamlandı. Ham kayıtlar `build/dalga43/ara10.*` ve `build/dalga43/ara10-tekrar*` altında.

## 11 — Metin tarayıcı

- Metin tarayıcı HTTPS adresini ayrı bir kullanıcı sürecinde açıyor. Süreç, doğrulanmış son adresi ve en fazla 64 KiB belgeyi boruyla masaüstüne aktarır. Göreli bağlantılar yönlendirme sonrasındaki adrese göre çözülür. Geri ve İleri 16 adreslik oturum geçmişini kullanır. [QEMU örneği](dalga43_ekranlar/11_tarayici.png)
- `dalga43-tarayici` C ve öz derleyicide geçti. Her ağ isteği kısıtlı QEMU ağı üzerinden 127.0.0.1 sunucusuna ulaştı. Kâhin HTML metnini, bağlantı rengini ve tıklamasını, yönlendirme ve gzip yanıtını, geçmişi, hatalı sertifika uyarısını, HTTP adresinin reddini ve boyut sınırını doğruladı. İki derleyicinin 1280×776 çalışma alanı piksel düzeyinde aynı çıktı.
- Geçmiş konumunu sabitleyen mutasyon iki derleyicide ELF üretti. Geri tıklamasından sonra kâhin bağlantı satırını bulamadı. Dalga 42 HTTPS bildirim regresyonu iki derleyicide geçti. Kılavuz, grafik yardım ve lint güncellendi. Günlükler `build/dalga43/tarayici-son*.log` ve `tarayici-mut.log` altında.

## 12 — Resim galerisi

- Galeri PNG ve JPEG dosyalarını en fazla dört küçük resimlik bir şeritte gösteriyor. Ok tuşları ve tıklama seçimi değiştiriyor. Önizleme en-boy oranını koruyor ve merkezden dört kata kadar yakınlaşıyor. Ctrl+L başka bir dizin açıyor. Kılavuz ile pencere içi yardım güncellendi. [QEMU örneği](dalga43_ekranlar/12_galeri.png)
- `dalga43-galeri` iki derleyicide kurulu NVMe imajında geçti. Bağımsız kâhin küçük resimleri, seçili kenarı, PNG ve JPEG önizlemelerini, iki kat yakınlaştırmayı, bozuk PNG uyarısını ve boş dizini doğruladı. 1280×776 çalışma alanları eşit. Dosya listesi döngüsünde öz derleyici için açık `Dizi` türü kullanıldı. [C43-008](codex43_bulgular.md#c43-008--öz-derleyici-seçimlik-diziye-doğrudan-döngü-kuramıyor)
- Yakınlaştırmanın genişlik çarpanını kaldıran mutasyon iki derleyicide `(88, 228)` pikselinde `203e58` yerine `17283b` üretti. Dalga 42 PNG/JPEG duvar kâhini, HTTPS tarayıcısı ve lint geçti. Günlükler `build/dalga43/galeri-dene.log`, `galeri-mut.log` ve `galeri-regresyon.log` altında.

## 13 — Görev yöneticisi

- Sistem izleyici, Görev yöneticisi adıyla süreç seçimi ve onaylı sonlandırma sunuyor. x86_64 sinyal çağrısı grafik sahibini ve hedefin kullanıcı kimliğini denetliyor. Masaüstü kendisini sonlandıramıyor. Kullanıcı kılavuzu ve kabuk yardımı güncellendi. [QEMU örneği](dalga43_ekranlar/13_gorev.png)
- Gerçek konuk yükü iki derleyicide 60 saniyelik CPU ve bellek grafiklerini doldurdu. Kâhin bellek sütunlarının yüksekliğini fiziksel ayırıcıdan aldı ve her örneğin PSF etiketleriyle birlikte yerini ve rengini doğruladı. Zamanlayıcının örnek alamadığı saniyeler iki grafikte de boş kaldı. Yük ve boş örnekler aynı kurallarla çizildi. Boş örneklerin yerleri koşuma göre değişti.
- `dalga43-gorev` sonlandırma iptalini, onayı ve belleğin geri dönmesini doğruladı. C koşumunda boş çerçeveler 43.934 → 40.340 → 43.934, öz derleyicide 43.739 → 40.145 → 43.739 oldu.
- CPU grafiğinde bellek serisini kullanan mutasyon iki derleyicide `(355, 352)` pikselinde `62d3f2` yerine `101d2d` üretti. Dalga 42 uygulamalar, x86_64 süreç ABI ve lint geçti. Ham günlükler `build/dalga43/gorev-onay.log`, `gorev-mut2.log`, `gorev-regresyon.log` ve `gorev-abi.log` altında.

## 14 — Dosya arama

- Dosya arama seçilen dizin ve alt dizinlerinde ad parçasını veya içerik dizisini arıyor. Ad aramasında Türkçe harfler eşleniyor. İçerik araması UTF-8 baytlarını blok sınırını aşarak eşliyor. Sonuçlar Enter veya tıklamayla ilgili uygulamada açılıyor. Arama en fazla 128 sonuç ve 512 girdi topluyor. İçerik taraması dosya başına 1 MiB ve toplam 8 MiB ile sınırlı. [QEMU örneği](dalga43_ekranlar/14_arama.png)
- `dalga43-arama` iki derleyicide büyük harfli ad sorgusunu, 1024 baytlık okuma sınırından geçen içeriği, iki açma yolunu, sıfır sonucu ve geçersiz dizini doğruladı. 1280×776 çalışma alanları birebir eşleşti. Ortak uygulama bölgesi çağrısını kullanan HTTPS tarayıcısı da iki derleyicide geçti.
- İçerik deseninin durumunu her okuma bloğunda sıfırlayan mutasyon iki derleyicide ELF üretti ve sınırı aşan tek sonucu kaybetti. Kılavuz ve pencere içi yardım güncellendi. Lint ve kapı-yüzey haritası geçti. Günlükler `build/dalga43/arama-dene.log`, `arama-mut.log`, `arama-regresyon.log` ve `arama-yuzey.log` altında.

## 15 — Mutasyon envanteri

- İlk 15 bölümün mutasyonları, gözlemleri ve günlük adları envantere alındı. Denetleyici bölüm sırasını, Make hedeflerini, PNG örneklerini ve ana dala göre dosya kapsamını doğruluyor. Özgün Claude görev dosyası kendi commit'indeki baytlarla karşılaştırılıyor. 14. satır silindiğinde denetim eksik bölümü yakaladı. [Mutasyon envanteri](codex43_mutasyon.md)
- Dalga 43 x86_64 kapıları sürücü test zincirine eklendi. Dört saatlik ölçüm ayrı `dalga43-yuk` hedefinde. Yeniden çalıştırılan çizim profili iki derleyicide her birinde 45.440 piksel sunulan 12 kareyi, açık ve kapalı ölçüm kipinde doğruladı. [QEMU örneği](dalga43_ekranlar/15_envanter.png)
- Lint, envanter ve kapı-yüzey denetimi geçti. Günlükler `build/dalga43/envanter-son.log`, `envanter-mut.log`, `envanter-profil.log` ve `envanter-yuzey.log` altında.

## Ara tam takım 15

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` 23 dk 14 sn sürdü. Zaman raporunda 262 kapı ve çıkış 0. Üst düzey geçici dizin sayısı 0 → 0. Derleme belleği mevcut tavanlarla geçti. Kılavuz, çekirdek önbelleği ve üç şemsiye kapı süre bütçesi uyarısı üretti ve başarıyla tamamlandı. Ham günlük, kapı ve zaman kayıtları `build/dalga43/ara15*` altında.

## 16 — ARM64 RAMFB paritesi

- Çizim ortak kırpılmış pencere bileştiricisini, sekiz baytlık dolguyu ve önbellekli PSF gliflerini kullanıyor. Ölçeklenen duvar kâğıdında aynı kaynak pikseli kullanan aralık birlikte dolduruluyor. Açık profilde CNTVCT dört aşamayı, kare sayısını ve sayaç frekansını QMP için yayımlıyor. Kapalı ARM ELF'inde profil sembolü ve `arf_masa_ciz` gövdesinde sayaç okuması yok.
- Virtio tablet ve klavye ile üç tema, 1×/2× yazı, PNG duvar kâğıdı, TR-Q/US, UTC farkı ve DHCP/statik IPv4 ayarları kullanılabiliyor. RAMFB 640×400, 1024×768, 1280×800 ve 1920×1080 kiplerine geçiyor. Ayarlar ve oturum FAT verisinden, kapatılıp tekrar açılan QEMU'da doğrulandı. Terminal dizini ve taşınmış pencere geri yüklendi. Dosyalar'da çöpe taşıma ve geri alma bağımsız PSF pikselleri ve FAT içeriğiyle doğrulandı.
- D-955 ve D-956 ana daldan normal birleştirmeyle alındı. İki derleyiciyle Dalga 42 ARM ve Dalga 43 ARM geçti. Yeni testin sabit sahnesindeki tam PPM çıktıları bayt düzeyinde eşit. C ve öz turlarındaki örnek çizim 4,21 ve 3,98 ms. CRC denetimi çıkarıldığında iki derleyici de bozuk oturum testinde (72, 92) pikselinde reddedildi. Günlükler `arm-eski-son.log`, `arm-d957.log`, `arm-mut-guncel.log` ve `arm-yuzey.log` altında. [QEMU örneği](dalga43_ekranlar/16_arm_ramfb.png)

## 17 — Kullanıcı kılavuzu

- Ayarlar, oturum, çöp kutusu, yerel HTTPS tarayıcı, galeri, görev yöneticisi, arama ve ARM64 başlatma örnekleri güncellendi. `dalga43-kilavuz` örnekleri kendi QEMU kapılarında çalıştırır. Konuk kılavuzunda dört yeni veya güncellenen konu Markdown kaynağıyla karşılaştırıldı. İlk ayarlar konusu PSF piksel kâhininde iki derleyicide aynı kareyi verdi. [QEMU örneği](dalga43_ekranlar/17_kilavuz.png)
- Kılavuz denetimi 93 konu, 192 örnek, 504 komut satırı ve 155 kâhin saydı. Bilinmeyen konu test edildi. Konukta 1024×768 değerinin 1024×760 yapılması iki derleyicide aynı kılavuz komutuna düşen metin farkıyla yakalandı. Ham günlükler `kilavuz-son2.log`, `kilavuz-belge.log` ve `kilavuz-mut2.log` altında.

## 18 — Ardışık tam takımlar

- Spark'ta `8d6c1a83` üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` iki kez art arda çalıştı. Her koşum 263 kapı ve çıkış kodu 0 verdi. Derleme belleği mevcut tavanlarla geçti. Geçici dizin sayısı iki koşumda da 0 → 0 kaldı.

| Koşum | Duvar saati | Ham kayıt |
| --- | --- | --- |
| 1 | 21 dk 52 sn | `build/dalga43/son1*` |
| 2 | 20 dk 45 sn | `build/dalga43/son2*` |

- İlk koşumun geçmiş süre karşılaştırmasında blok, ekran ve WCET kapılarında uyarı kaydedildi. İkinci koşumda bu karşılaştırma uyarıları görülmedi.
- Teslim çizim kapısı her derleyicide 12 kareyi ve kare başına 45.440 piksel sunulduğunu doğruladı. Profil kapalı ELF'lerinde sayaç okuması ve tablo bulunmadı. Önceki pencere alanı çizimden çıkarıldığında iki derleyicide (176, 120) pikselindeki eski kenar yakalandı. Günlükler `teslim-profil.log` ve `teslim-mut.log` altında. [QEMU örneği](dalga43_ekranlar/18_tam_takim.png)
- D-956 sonrası ARM64 duvar kâğıtlı sürükleme deneyinde önce ve sonra üçer koşum alındı. C çizim medyanı 2,679 ms → 1,735 ms ve en uzun örnek 6,789 ms → 3,795 ms. Öz derleyicide medyan 3,621 ms → 4,196 ms ve en uzun örnek 4,225 ms → 4,739 ms. Ham sayaçlar `arm-olcum.log` ve `arm-olcum-oz.log` altında.

## Ek 1 — Pencere gölgesi ve açılış animasyonu

- Ayarlar'da F4, kırpılmış gölgeyi ve yeni pencerenin iki adımlı kenar animasyonunu birlikte açar veya kapatır. Kurulu imajda seçim korunur. İki derleyicide açık ve kapalı çizim, yeniden başlatma ve animasyon sonu doğrulandı. Gölgeyi çizimde kaldıran mutasyon (642, 160) pikselinde yakalandı. ARM64 ayar okuyucusu mevcut tema değerini ve x86_64 ayar bitini birlikte koruyor. [QEMU örneği](dalga43_ekranlar/ek01_etkiler.png)
- Spark üzerinde QEMU/TCG'de sekiz pencereyle 12 karelik iş yükü, her derleyici ve her kip için üç kez koştu. C koşum medyanlarının medyanı 22,344 ms → 25,539 ms, tüm turlardaki en uzun kare 27,264 ms → 27,861 ms. Öz derleyicide 26,128 ms → 24,209 ms ve 30,108 ms → 26,570 ms ölçüldü. C medyanı 2. bölümdeki 66,6 ms tabanına göre %40 düşüş sınırının altında kaldı. Gölge açıkken kare başına 48.140 piksel sunuldu. Günlükler `etkiler-son.log`, `etkiler-mut.log` ve `etki-olcum-son.log` altında.

## Ek 2 — Klavye kısayolu düzenleyicisi

- Alt+F2 ile Terminal, Dosyalar ve Ayarlar kısayolları düzenlenir. İki derleyiciyle varsayılan, Ctrl+Alt+Y ataması, yinelenen Alt+D, ayrılmış Alt+F1, eski kısayolun etkisizleşmesi ve varsayılana dönüş doğrulandı. Kayıt FAT'tan denetlendi ve yeniden açılan QEMU'da okundu.
- ABI 105'in kısayol kayıt türü grafik sahibi yöneticinin yedi baytlık sürümlü yapılandırmayı kaydetmesini sağlıyor. Çakışma denetimi çıkarıldığında iki kapı da uyarının piksel alanında hatayı yakaladı. Günlükler `kisayol-son2.log` ve `kisayol-mut2.log` altında. [QEMU örneği](dalga43_ekranlar/ek02_kisayol.png)

## Ek 3 — Bildirim geçmişi

- Alt+F3 bu oturumda gösterilen son 16 bildirimi saat ve dakika bilgisiyle en yeniden başlayarak açar. Oklar listeyi kaydırır. İki derleyicide boş panel, gerçek yerel HTTPS indirmesi ve QEMU USB takma bildirimi doğrulandı. Bildirimler ekrandan kalktıktan sonra geçmişte doğru sırada kaldı.
- Geçmişe ekleme kaldırıldığında USB satırı iki derleyicide de (32, 48) piksel alanında eksik kaldı. Kısayol paneli aynı çizim yordamıyla tekrar sınandı. Günlükler `bildirim-son2.log` ve `bildirim-mut.log` altında. [QEMU örneği](dalga43_ekranlar/ek03_bildirim.png)

## Ek 4 — Masaüstü kilit ekranı

- Ctrl+Alt+L çalışma alanını gizler ve masaüstü girdisini parola ekranına yönlendirir. Çekirdek yalnız grafik sahibinin Dalga 41 kullanıcı kaydını doğrular. Parola maskelenir, denemeden sonra giriş tamponu temizlenir. Beş başarısız deneme 30 saniyelik bekleme başlatır.
- İki derleyicide kayıt bulunmaması, Esc ve menü girdisinin kilitliyken etkisiz kalması, yanlış parola, bekleme ve test parolasıyla eski terminal içeriğinin geri gelmesi gözlendi. Başarılı doğrulama sonrası dönüş kaldırılınca iki kâhin de (72, 108) piksel alanında hatayı yakaladı. ABI denetimi x86_64'te 72 ve ARM64'te 25 çağrıyı doğruladı. Günlükler `kilit-son3.log`, `kilit-mut2.log`, `kilit-abi.log` ve `kilit-yuzey.log` altında. [QEMU örneği](dalga43_ekranlar/ek04_kilit.png)

## Son doğrulama

- Ekler tamamlandıktan sonra D-957 ana daldan normal birleştirmeyle alındı. `make -k -j6 --output-sync=target -f tests/drivers/Makefile.drivers lint test-drivers` 4 dk 27 sn içinde çıkış 0 verdi. İki derleyiciyle dört ekin QEMU kapıları, ARM64 RAMFB kapısı ve 22 mutasyon/ekran kaydı denetlendi.
- Spark'ta `addcb76c` üzerinde son `make -k -j10 --output-sync=target test_tumu_olcum` 21 dk 50 sn sürdü. 263 kapı geçti ve çıkış 0 oldu. Geçici dizin sayısı 0 → 0. Geçmiş süre karşılaştırmasında x86 blok ve ekran kapıları uyarı verdi. Ham kayıtlar `build/dalga43/son-suruculer*` ve `build/dalga43/teslim-tam1*` altında.
