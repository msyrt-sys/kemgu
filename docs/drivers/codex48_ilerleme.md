# Codex Dalga 48 ilerleme kaydı

## 1. HTTP kapanışı

`make -j6 --output-sync=target calistir_bm_x86_http` Spark'ta C ve self
derleyicileriyle geçti. Yüklü koşumda her kapı iki konak CPU'suna
`taskset` ile sabitlenir. İki yerel TCG konuğu aynı CPU'larda sürekli
hesap yükü oluşturur. Tur ve derleyici çıkış kodları ile CPU kullanımı
`build/dalga48/yuk/` altındaki TSV dosyalarında tutulur.

Kapanış zamanı dolduğunda QMP, konuğu durdurup alım ve gönderim
halkalarını, kesmeleri, TCP yuvalarını ve sıra numaralarını okur. Konak
pcap kaydı aynı portlarla eşleştirilir. Başarısızlık özgün 18 saniyelik
kâhinden döner. Yalnız deney imajında FIN isteği kaldırıldığında iki
derleyici de aynı kâhinde kırmızı verdi. Her iki ölçüm dört açık yuvayı
ve bunların konak kayıtlarını gösterdi. Taban ve mutasyon günlükleri
`build/dalga48/http-basta.log` ve `build/d48m/` altında.

Kesmesiz PS/2 kipinde kabuk, tuş beklerken ağ halkasını da işliyor.
`make -f tests/drivers/Makefile.drivers dalga48-http-ps2` iki
derleyicide gerçek QEMU ve yalnız yerel HTTP sunucusuyla geçti.
Konak pcap'inde her iki isteğin FIN'leri iki yönde görüldü ve konuk
TCP yuvalarını iade etti. Ağ yoklaması çıkarılınca iki derleyicide
dörder RX tanımlayıcısı ve ikişer TCP yuvası kaldı. Test kayıtları
`build/dalga48/http-ps2.log` ve `build/dalga48/http-ps2-mutasyon.log`
altında. USB klavyeli tarihsel kırmızının kökü açık.

Özgün çekirdek önbellek anahtarlarıyla tamamlanan 36 yüklü turda C ve
self kapıları geçti. Yük ölçümleri iki CPU'da %100 gösterdi. Son iki
aralıklı indirmeyi her derleyicide 20 kez tekrarlayan ayrı QEMU
deneyinde kapanış hatası ve E1000 `receiver_overrun` olayı görülmedi.
Bu deneyin çıktıları `build/d48r/` altında. Düzeltmeyi içeren iki
çekirdek sürümünün her iki derleyiciyle QEMU kapısına ulaşan 50 kabul
turunda hata görülmedi. Sonraki bölümün düzenlemesi diske alınırken
başlayan ayrı yedi deneme derlemede durdu. Bu denemelerde konuk açılmadı.

## 2. AC97 alarm kaydı

Üç yüklü taban turunun ikisinde eski kâhin iki tam alarmı reddetti.
QEMU ses zamanlayıcısını 2, 10 ve 20 ms ile değiştirerek yapılan ayrı
deney, DMA tamamlandığı halde WAV kaydının kısa kalabildiğini gösterdi.
AC97 tek seferlik oynatma tamponu, son tonu sıfırlama öncesi çıkışa
vermek için 1.024 sessiz çerçeveyle tamamlanıyor. Alarm kâhini HDA ve
AC97'de iki 45 ms tonun bütün çerçevelerini doğruluyor.

Sessiz çerçeveler kaldırıldığında 2 ms QEMU ses zamanlayıcısında gerçek
alarm testi `kemgu` ile 4.019 ve `codegen` ile 3.833 çerçevede kırmızı
verdi. Dalga 47'nin 3.786 çerçevelik WAV dosyası da reddedildi. Arada
sessizlik olan iki tam eski kayıt ile bitişik iki tam ton kabul edildi.
Dalga 29'un AC97 ton ve FAT32/ext2 WAV kapıları iki derleyicide geçti.
Mutasyon günlükleri `build/d48a/alarm-mut-*.log`, ses gerilemeleri
`build/dalga48/02-ses-regresyon.log` altında.

AC97 düzeltmesinden sonraki ilk 30 eşli yük turunda varsayılan HDA
zamanlayıcılı WAV kaydı beş turda kesildi. AC97'ye ulaşan 55 kapının
hepsi geçti. HDA veri aktarımını WAV arka ucunun geri çağrısı
ilerlettikten sonra aynı tam ton kâhini 30 eşli yük turunun tamamında
geçti. Sonuçlar `build/dalga48/alarm-kabul-*.log` altında.

## 3. ARM64 SMP

`python3 -B tests/qemu/dalga48_yuk.py arm --tur 50 --cpu 8 9`
Spark'ta gerçek KVM/GICv3 ile sekiz vCPU kullandı. Ham ölçümde
`kemgu` 43/50, `codegen` 45/50 geçti. 9/50 eşli tur kırmızıydı.
Konuk saat sınırı veya host 20 saniye sınırı dolduğunda paylaşılan
sayaçla vCPU yazımlarının toplamı eşleşti. Bilet devrinin yavaşladığı
`build/dalga48/yuk/arm-hxw1sr50/037.log` kaydında gözlendi. Sekiz
host CPU'sundaki karşılaştırma iki derleyicide toplam 10/10 geçti.
İki CPU'da ayrı yük konuğu olmadan yapılan üç yalıtılmış tekrar da
iki derleyicide geçti.

Her vCPU'ya 2.047 iş veren mutasyon iki derleyicide 16.376 kayıtla
kâhinden kırmızı döndü. Yük, karşılaştırma ve mutasyon kayıtları
`build/dalga48/03-arm-yuk-50.log`, `build/dalga48/03-arm-sekiz-host.log`
ve `build/d48s-mut/sonuc.log` altında.

## 4. Kabuk bölgesinin büyümesi

Dalga 46'nın QMP blok ölçümüyle iki derleyicide de kararlı durumda tur
başına 240 bayt artış ölçüldü. `/ram` indirme işleminin dosya
düğümleri, indirme ve temizlik süreçlerinin adları kalıcı kabuk
bölgesinde yeniden ayrılıyordu. Çerçeve dizisi silinen RAMFS düğümünde
yeniden kullanılıyor. Süreç tablosu ve iş geçmişi yakın zamanda çalışan
programların değişmez ad kopyalarını paylaşıyor.

`make -f tests/drivers/Makefile.drivers dalga48-dayanik-kisa` iki
derleyicide geçti. Dört turun sonunda kabuk iki blokta kaldı.
Isınmadan sonra `kemgu` ile 106.544, `codegen` ile 86.784 bayt
ölçüldü. RAMFS sınır, küçültme ve başarısız büyütme denetimleri iki
derleyicide geçti. Önceki çekirdeğin aynı kâhinle karşılaştırması
`build/d48b/{kemgu,codegen}/mutasyon.log` altında. Her iki sürüm
240 baytlık aralıkla kâhinde kırmızı verdi.

`dalga48-dayanik` iki derleyicide 86 turla yeşil kapandı. `kemgu`
7.200,007 saniyede, `codegen` 7.205,914 saniyede tamamladı. İlk
iki ısınma turunun ardından her iki kabuk da iki blokta kaldı.
Kabuk kullanımı sırasıyla 106.464 ve 87.088 baytta sabitti.
Kabuk, masaüstü ve çekirdek eğimlerinin her biri 0,0 B/saat.
Ham ölçümler `build/dalga47/dayanik.SlIZ8l/` altında.

## 5. Erken açılış günlüğü

Çekirdek girişindeki 256 baytlık halka BSS temizliğinden önce
başlıyor. Tanı ESP'si bağlanınca halkadaki baytlar, normal seri
günlüğün önünde `GUNLUK.TXT`'ye yazılıyor. Seri ve konsol günlüğü
mevcut biçimini koruyor.

`make -f tests/drivers/Makefile.drivers dalga48-erken` iki
derleyicide geçti. Normal kipte üçüncü erken aşamada yapay #UD
üretildi. QMP GOP görüntüsündeki altı satır referans fonttan
oluşturulan beklenen piksellerle eşleşti. O anda RAM halkasında
185 bayt vardı ve ESP bölümünün SHA-256 değeri değişmemişti.
Aynı VM'de QMP resetinden sonra güvenli kipte ESP'ye dört erken
aşama, güvenli kip ve temiz kapanış yazıldı. ESP'ye bağlanmadan
takılan önceki açılışın kaydı resetle kayboldu. RAM halkasını ESP
yazımından çıkaran mutasyon iki derleyicide de bu dosya kontrolünde
kırmızı verdi. Kayıtlar `build/dalga48/05-erken*.log` altında.

[Üçüncü erken aşamanın GOP görüntüsü](dalga48_ekranlar/05_erken_acilis.png)

## Ara tam takım 1

Spark'ta beşinci bölümün ardından
`make -k -j10 --output-sync=target test_tumu_olcum` 22 dk 02 sn'de
265 kapıyla ve çıkış kodu 0 ile tamamlandı. HTTP, ARM SMP, seri günlük
ve RAM disk kapıları geçti. Başta ve sonda geçici dizin sayısı sıfırdı.
Süre raporu bazı hedeflerde bütçe uyarısı verdi.
Ham çıktı `build/dalga48/ara-1.log`, süre raporu
`build/dalga48/ara-1-rapor.txt`, satır ölçümleri
`build/dalga48/ara-1-zaman.tsv` altında.

## 6. Sürücü başlatma bekçisi

HDA codec keşfi, Intel ağ kartı ve NVMe başlatması ortak bitiş zamanı
denetimini kullanıyor. Süre dolunca sürücü kancası DMA ve kesmeleri
kapatıyor. PCI veri yolu erişimi de kapatılıyor ve sürücü o açılış
için kara listeye alınıyor. Sözleşme
[Sürücü başlatma bekçisi](../../belgeler/KEMGU_OS_Donanim_Baslatma_Bekcisi.md)
belgesinde.

`make -f tests/drivers/Makefile.drivers dalga48-bekci` iki derleyicide
hem üç aygıt sağlıklıyken hem de üçü yanıtsızken geçti. QMP sürücü
yazmaçlarını ve PCI erişimini, FAT okuyucusu üç süre aşımı ile temiz
kapanış kaydını doğruladı. Kara listenin önceki bitlerini düşüren
mutasyon iki derleyicide 266 yerine 8 değeriyle reddedildi.
Kayıtlar `build/dalga48/06-bekci-{guncel,mutasyon}.log` altında.

## 7. Otomatik güvenli kip

ESP günlüğündeki son iki geçerli, ardışık kayıt aynı sürücüyü
beklerken kapanmamışsa üçüncü açılış yalnız o sürücüyü kapatıyor.
Masaüstü otomatik güvenli kip bildirimini gösteriyor. USB üzerindeki
tanı ESP'si bağlandığında NVMe başlatılmadan önce bekleyen sürücü
kaydediliyor. NVMe'nin kendisi açılış taşıyıcısı olduğunda bu erken
NVMe adımı için ESP kaydı daha sonra kullanılabilir.

`make -f tests/drivers/Makefile.drivers dalga48-guvenli` her
derleyicide HDA, E1000 ve NVMe için iki takılma, bir otomatik kurtarma
ve temiz kapanıştan sonra yeniden olağan başlatmayı doğruladı.
Farklı sürücü, eksik kayıt ve temiz kapanış birim denetimleri geçti.
Otomatik karar çıkarılınca üçüncü HDA açılışı iki derleyicide de
takıldı. Dalga 46 EFI menüsü, Dalga 47 açılış raporu, NVMe ve
E1000 gerileme kapıları geçti. Ham kayıtlar
`build/dalga48/07-guvenli*.log` ve `build/dalga48/07-eski-kapilar.log` altında.

[Otomatik güvenli kip bildirimi](dalga48_ekranlar/07_otomatik_guvenli.png)

## 8. Web istemcisi

Görüntüleyici HTTP ve HTTPS adreslerini açıyor. Aynı kökendeki
yönlendirmede yanıt gövdesi tüketiliyor ve bağlantı yeniden
kullanılıyor. Yerel sunucu her beşli zincirin bir TCP bağlantısında
ilerlediğini doğruladı. Beş yönlendirme kabul ediliyor. Altıncıyı
izleten mutasyonda sunucu fazladan isteği gördü ve her iki kâhin
kırmızı verdi.

`make -f tests/drivers/Makefile.drivers dalga43-tarayici` iki
derleyicide geçti. İçerik uzunluğu, parçalı gzip, geçersiz aktarım,
404, sertifika ve yanıt zaman aşımı yerel sunucuyla sınandı.
Kayıtlar `build/dalga48/08-web-son.log` ve
`build/dalga48/08-web-mutasyon-guncel.log` altında.

[Sunucu yanıtı zaman aşımı](dalga48_ekranlar/08_http_zaman_asimi.png)

## 9. HTML görünümü

Görüntüleyici `title`, `h1`–`h3`, `p`, `br`, `a`,
`ul`/`ol`/`li`, `pre`/`code` ve `b`/`i` öğelerini
işliyor. Başlıklar ve vurgular farklı renklerle çiziliyor.
Bağlantılar metin içinde tıklanabiliyor. Normal metin sözcük
sınırında kayıyor ve ön biçimli bloklar boşluklarını koruyor.
Kaydırma çubuğu pencerenin sağında görünüyor.

İki derleyicide `dalga43-tarayici` kapısı Python PSF kâhiniyle
başlıkları, biçimleri, satır sonlarını, kaydırmayı ve çubuğu
doğruladı. Bozuk kapanış ve bilinmeyen etiket içeren belge açıldı.
Eğik metin rengini kaldıran mutasyon iki derleyicide de
`eğik` hücrelerinde reddedildi. Ham kayıtlar
`build/dalga48/09-html-{son,mutasyon}.log` altında.

[HTML görünümü ve kaydırma çubuğu](dalga48_ekranlar/09_html.png)

## 10. Web görüntüleyici penceresi

Adres çubuğu, geri/ileri ve bağlantı tıklamaları önceki gezinmeyi
sürdürüyor. Ctrl+F eşleşeni vurguluyor. Ctrl+S, belirtilen dosya
adıyla yüklenen HTML'yi `/ev` altına kaydediyor. Aynı addaki dosya
korunuyor. Kısayollar pencere, kılavuz ve yerleşik yardımda yer alıyor.

`dalga43-tarayici` iki derleyicide yalnız yerel sunucularla adres,
gezinme, arama ve kaydı doğruladı. FAT imajından okunan
`sayfa.html` sunucu içeriğiyle bayt bayt eşleşti. Geçersiz dosya
adı ve yinelenen kayıt reddedildi. Vurguyu bir hücre kaydıran
mutasyon iki derleyicide de piksel karşılaştırmasında kırmızı verdi.
Kayıtlar `build/dalga48/10-pencere*.log` altında.

[Sayfa içi arama](dalga48_ekranlar/10_web_arama.png)

## Ara tam takım 2

Spark'ta onuncu bölümün ardından
`make -k -j10 --output-sync=target test_tumu_olcum` 21 dk 50 sn
sürdü. 264 başarılı kapının ardından tek kırmızı
`calistir_mmio_volatile` oldu. Çıkış kodu 2. Ham çıktı ve rapor
`build/dalga48/ara-2.log` ve `build/dalga48/ara-2-kirmizi-rapor.txt`
altında.

`calistir_mmio_volatile`, ses başlatma bekçisi eklendikten sonra
`bd_sur` sarmalayıcısında yük okumaya çalışıyordu. Denetim, asıl
bekleme döngüsünün taşındığı `bd_sur_sinirli` işlevine bağlandı.
Tekil kapı iki derleyicide yeşil. Her derleyicinin geçerli LLVM
IR çıktısı kabul edildi, MMIO okumasından `volatile` kaldırılan
kopyası reddedildi. Kayıtlar `build/dalga48/ara-2-mmio-tekrar.log`
ve `build/dalga48/ara-2-mmio-mutasyon-iki.log` altında.

Geçici dizinler ve `__pycache__` yeniden temizlendikten sonra
Spark tekrarı 21 dk 02 sn sürdü ve 264 kapıyla yeşil bitti.
MMIO, HTTP ve ARM64 SMP geçti. Çıkış kodu 0, yeni geçici dizin
sayısı 0. Çıktı, zaman çizelgesi ve rapor
`build/dalga48/ara-2-tekrar{.log,-zaman.tsv,-rapor.txt}` altında.

## 11. Düzenleyicide arama ve değişiklik geçmişi

Masaüstü Düzenle penceresi Ctrl+F ile arıyor, Ctrl+H ile bir veya
tüm eşleşmeleri değiştiriyor. Ctrl+I duyarlılığı, Ctrl+L satır
numaralarını değiştiriyor ve Ctrl+G satıra gidiyor. Ortak geçmiş
128 adım tutuyor. Seçim üzerine yazma, yapıştırma ve toplu
değiştirme tek adımda geri alınabiliyor.

`dalga48-duzenle` iki derleyicide 128 geri alma ve yineleme adımını,
yeni düzenlemeyle ileri geçmişin temizlenmesini ve Türkçe eşlemeyi
doğruladı. QMP kâhini `ÇĞIİÖŞÜ` ile `çğıiöşü` eşleşmelerini iki
duyarlılık kipinde, bulunamayan terimi ve satırı, iki toplu değişikliği
ve geri alma/yinelemeyi sınadı. Harf katlaması kapatılan uygulama iki
derleyicide büyük harfli eşleşmenin piksellerinde kırmızı verdi.
Seçim ve yerleşik yardım gerileme kapıları da yeşil. Ham kayıtlar
`build/dalga48/11-*.log` altında.

[Düzenleyicide Türkçe eşleşme ve satır numaraları](dalga48_ekranlar/11_duzenle_arama.png)

## 12. Büyük metin dosyaları

Düzenleyici 2 MiB'a kadar metin açıyor. Satır başlangıçları
bayt konumuna göre dizinleniyor. Düzenlemede değişen aralık
dizine uygulanıyor ve pencere görünümü doğrudan doğru satırdan
başlıyor. Büyük dosya kaydı VFS yazma akışında tamamlanıyor.

`dalga48-duzenle-buyuk` her derleyicide 16.384 satırlık 1 MiB
metni açtı, Page Down ile kaydırdı, son satıra gitti ve son
satırda değişiklik kaydetti. Konakta FAT okunarak bütün belge
karşılaştırıldı. 2 MiB + 1 baytlık dosya reddedildi ve imajdaki
baytları değişmedi. Akışın yayımlama adımını çıkaran mutasyon,
iki derleyicide de FAT içerik denetiminde kırmızı verdi.

| Derleyici | 1 MiB açma | Sayfa kaydırma | Son satıra gitme | Kaydetme |
| --- | ---: | ---: | ---: | ---: |
| `kemgu` | 194,6 ms | 34,3 ms | 192,6 ms | 227,0 ms |
| `codegen` | 182,9 ms | 33,1 ms | 196,5 ms | 247,7 ms |

Spark'ta aynı CPU kümesinde 14 tane PgUp/PgDn klavye karesi
ölçüldü. Önceki sürüm 1 MiB belgeyi reddettiği için kareler
64 KiB ortak girdide karşılaştırıldı. `kemgu` medyanı 17,45
milyondan 7,36 milyon konuk TSC birimine (%57,8 azalma),
`codegen` medyanı 17,97 milyondan 7,59 milyona (%57,7 azalma)
indi. Yeni sürümde 1 MiB medyanları 7,32 ve 7,58 milyon.
Süreler QMP girişinden beklenen piksellere kadar konak saatinde,
kareler ise klavye olayının işlenmesinden sunumun bitişine kadar
konuk TSC'sinde ölçüldü. Kayıtlar `build/dalga48/12-*.log` altında.

[1 MiB belgenin son satırı](dalga48_ekranlar/12_buyuk_belge.png)

## 13. Kaydedilmemiş belgeyle kapatma

Başlıktaki X ve Alt+F4, düzenleyicide kaydedilmemiş değişiklik
varsa onay istiyor. H veya Esc belgeye dönüyor. E pencereyi
kapatıyor. Güç düğmesinin mevcut onay paneli, açık masaüstlerinden
birinde kaydedilmemiş belge varsa bunu belirtiyor.

`dalga48-duzenle-kapanis` iki derleyicide X ve Alt+F4 yollarını,
iptalden sonra metnin ekranda kalmasını ve ACPI düğmesinde H/E
kararlarını doğruladı. Konakta FAT'tan okunan dosyada yalnız
son kaydedilen içerik vardı. Alt+F4 onayını atlayan mutasyon,
iki derleyicide de beklenen onay piksellerinde kırmızı verdi.
Dalga 45 pencere geçişi ve Dalga 47 temiz kapanış kapıları da
geçti. Kayıtlar `build/dalga48/13-*.log` altında.

[Güç düğmesinde kaydedilmemiş belge uyarısı](dalga48_ekranlar/13_duzenle_guc.png)

## 14. ARM64 erken günlük ve bekçi

ARM64 başlangıç kodunda 128 baytlık halka `main` öncesindeki
giriş, bellek, MMU ve heap aşamalarını kaydediyor. Bu 86 bayt,
tanı ESP'si bağlanınca normal açılış günlüğünün başına yazılıyor.
Tanı işareti olmayan ve salt okunur ESP'ler değişmedi. `main`
öncesinde bekletilen konukta QMP dört aşamayı halkada gördü.
O anda seri çıktı boş ve ESP baytları değişmemişti.

VirtIO-MMIO blok başlatması ARM genel sayacıyla sınırlandı.
Yanıtsız yazmaç deneyinde 1,099 ve 1,111 saniye içinde seri
tanıya dönüldü. QMP iki derleyicide de kara liste bitini 1,
aygıt durumunu, kuyruk hazır bitini ve bekleyen kesmeyi 0 okudu.
Durdurma kancası çıkarılınca kara liste 0, durum 15 ve kuyruk
hazır biti 1 kaldı. `dalga46-arm-tani` iki derleyicide geçti.
Kayıtlar `build/dalga48/14-arm-tani.log` altında.

## 15. Kullanıcı ve M900 kılavuzları

Kullanıcı kılavuzu, klavye tablosu ve M900 Tiny ilk açılış kılavuzu
tarayıcıyı, düzenleyiciyi ve otomatik güvenli kipi açıklıyor. M900
kılavuzu erken GOP iletilerinin ve kalıcı ESP günlüğünün ne zaman
erişilebilir olduğunu belirtiyor. Kabuk indeksi ve yerleşik yardım
metni kaynak kılavuzdan yeniden üretildi.

`lint` ve `dalga45-masa-yardim` geçti. QMP, web kısayolu, düzenleyici
kısayolu ve otomatik güvenli kip satırını iki derleyicide de üretilen
PSF pikselleriyle doğruladı. Güvenli kip satırı değiştirildiğinde
iki kâhin de kırmızı verdi. Kayıtlar `build/dalga48/15-kilavuz*.log`
altında.

## Ara tam takım 3

Spark'ta on beşinci bölümün ardından geçici dizinler temizlendi ve
`make -k -j10 --output-sync=target test_tumu_olcum` çalıştırıldı.
İlk koşu 21 dk 31 sn sürdü ve çıkış kodu 2 oldu. Üç kapı kırmızıydı.
Yeni düzenleyici bağımlılığıyla kapı yüzeyi ve seçici tabloları
yenilendi. Araç 16 kâhini güncel 128 adımlık geçmişin sarma sınırını
sınayacak biçimde düzeltildi. Kapı yüzeyi, seçici, kayıt denetimi
ve araç kapısı tekil tekrarda yeşil. Kayıtlar
`build/dalga48/ara-3{-kirmizi-rapor.txt,-harita-tekrar.log,-arac16-tekrar.log,.log}` altında.

Temizlikten sonraki Spark tekrarı 20 dk 57 sn sürdü ve 264 kapıyla
yeşil bitti. Çıkış kodu 0. Kapı yüzeyi, seçici ve Araç 16 bu koşuda
geçti. Yeni geçici dizin sayısı 0. Ham çıktı, zaman çizelgesi ve
rapor `build/dalga48/ara-3-tekrar{.log,-zaman.tsv,-rapor.txt}` altında.

## 16. Erken günlük ve bekçinin açılış süresi

Ölçüm `ed54ee7e` ile `cf7fb9d8` sürümlerini eşledi. İlki erken
günlükten önceki çekirdek, ikincisi erken günlük ve üç aygıt bekçisi
olan çekirdek. Her revizyonun erken C ve assembly nesnesi kendi
kaynağından derlendi. Aynı Spark CPU'ları (8 ve 9), Q35 topolojisi,
OVMF, yazılabilir tanı ESP'si, E1000, HDA ve NVMe ile her derleyicide
11 dönüşümlü çift koşuldu. Süre, QEMU başlangıcından seri
`KABUK_HAZIR` satırına kadar ölçüldü. Sonrasında QMP üç aygıtın
PCI bus mastering bitini, konak FAT okuyucusu erken aşamaları doğruladı.

| Derleyici | Temel medyan | Bekçili medyan | Çift içi medyan etki |
| --- | ---: | ---: | ---: |
| `kemgu` | 3.546,659 ms | 3.547,298 ms | −%0,027 |
| `codegen` | 3.615,161 ms | 3.624,284 ms | +%0,252 |

İki sonuç da %3 sınırının altında. Çekirdeğe 400 ms ekleyen
mutasyon üçer çiftte +%11,662 ve +%11,139 ile reddedildi.
Komut `bash tests/drivers/fs/dalga47_acilis_olcum.sh ed54ee7e cf7fb9d8 --erken --cift 11`.
Ham kayıtlar ve çift tabloları `build/dalga48/16-acilis*` altında.

## 17. Teslim doğrulaması

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` iki
kez ardışık yeşil bitti. Her koşudan önce geçici dizinler ve
`__pycache__` temizlendi. Her iki koşunun çıkış kodu 0, yeni
geçici dizin sayısı 0.

| Koşu | Başlangıç | Süre | Kapı |
| --- | --- | ---: | ---: |
| 1 | 16 Aralık 06.32 | 20 dk 58 sn | 264 |
| 2 | 16 Aralık 06.53 | 21 dk 00 sn | 264 |

Ham çıktı ve zaman raporları `build/dalga48/son-{1,2}*` altında.
`lint` ve kapsam denetimi geçti. Ek havuz bundan sonra açıldı.

## Ek 1. Yer imleri ve ziyaret geçmişi

Ctrl+D açık sayfayı yer imlerine ekliyor. Ctrl+B yer imlerini,
Ctrl+H başarılı ziyaretleri açıyor. Listeler en yeni kayıtla
başlıyor ve her biri 16 adres tutuyor. Kayıtlar `/ev/.web/`
altındaki `yer-imleri.txt` ve `gecmis.txt` dosyalarında saklanıyor.

`dalga43-tarayici` iki derleyicide boş listeyi, yinelenen yer
imini, klavyeyle seçmeyi ve pencere yeniden açıldığında kaydı
gösterdi. Konak FAT okuyucusu iki dosyanın adreslerini doğruladı.
HTTP hatası ziyaret geçmişine eklenmedi. Yer imi yazımını
atlayan mutasyon, iki derleyicide de yinelenen yer imi denetiminde
kırmızı verdi. Kayıtlar `build/dalga48/18-web*.log` altında.

[Yer imi paneli](dalga48_ekranlar/18_yer_imleri.png)

## Ek 2. KEMGU sözdizimi renkleri

Masaüstü düzenleyicisi `.kem` belgelerinde terminal düzenleyicisiyle
aynı çözümleyiciyi kullanıyor. Anahtar sözcükler, sayılar, dizgiler
ve yorumlar ayrı renklerle çiziliyor. Görünüm başındaki yorum ve
ham dizgi durumu korunuyor. Düzenleme ve geri alma bu durumu yeniliyor.

`dalga48-duzenle-renk` iki derleyicide `.kem` anahtar sözcüğünün,
sayının ve çok satırlı yorumun renklerini PSF pikselleriyle doğruladı.
Yorum başlangıcını silip geri alma ve eş metinli `.txt` gösterimi
de geçti. Renkleri kapatan mutasyon iki derleyicide `işlev`
hücrelerinde kırmızı verdi. Kayıtlar `build/dalga48/19-renk*.log`
altında.

[KEMGU sözdizimi renkleri](dalga48_ekranlar/19_kem_renkleri.png)

## Ek 3. Bildirim geçmişi paneli

Alt+F3 ile açılan panelde PgUp/PgDn sayfa, Home/End listenin başı
ve sonu için çalışıyor. Oklar satır kaydırıyor. Yeni bildirim
gelirse eski satırlara bakılan konum korunuyor.

`dalga48-bildirim-paneli` iki derleyicide boş paneli ve sekiz
gerçek masaüstü bildirimini PSF pikselleriyle doğruladı. Sıra,
RTC saati, sayfa hareketi, sınırlar ve Esc ile kapatma sınandı.
Görüntü kaydı bildirimlerinin karşılığı olan üç PNG, konak FAT
okuyucusunda bulundu. PgDn hareketini kaldıran mutasyon iki
derleyicide ilk görünür kayıtta kırmızı verdi. Kayıtlar
`build/dalga48/20-bildirim*.log` altında.

[Bildirim geçmişi paneli](dalga48_ekranlar/20_bildirim_gecmisi.png)

## Ek havuz sonrası tam takım

Eklerin tamamı sonrası Spark'ta aynı tam takım 21 dk 30 sn sürdü
ve 264 kapıyla yeşil bitti. Çıkış kodu 0, yeni geçici dizin sayısı 0.
Son ağaçta düzenleyici, büyük belge, kapanış ve yerleşik yardım
kapıları da iki derleyicide yeniden geçti. Kayıtlar
`build/dalga48/son-ekler*` ve `build/dalga48/ek-gerileme.log` altında.
