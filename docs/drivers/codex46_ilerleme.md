# Dalga 46 ilerleme kaydı

## Ö1 — HP x360 ürün düzeltmelerinin denetimi

`72949f3f` (D-879) Dalga 46'nın tabanında bulunuyor ve istenen dokuz ürün düzeltmesini içeriyor. Bu düzeltmeler için yeniden taşıma gerekmedi. `donanim/tani` dalındaki yerel tanı commit’leri alınmadı.

GPT yedeğinin fiziksel imaj sonundan önce kalması, sıfır paketli eşzamanlı uç, bağlantı beklemesi, bileşik aygıtta uç halkaları ve başka yuvadan gelen olay mevcut birim kapılarında iki derleyicide geçti. `0x21` için hatalı HID tanımlayıcısının CCID arayüzünde atlanıp HID arayüzünde reddedilmesini ve aynı yuvanın `Stopped` (26) olayının komut tamamlanmasından önce tüketilmesini ekledim. Her değişiklik, ilgili koşul kaldırıldığında iki derleyicide de kırmızı verdi. Ham sonuçlar `build/dalga46/o1-*.log` altında.

QEMU xHCI, HP'deki USBLEGSUP üretici yazılımı sahipliğini modellemiyor. Gerçek sahiplik devri bu koşumda ölçülmedi.

`make -j3 --output-sync=target calistir_x86_usb_matris calistir_kem_os_pc_matris` 24 USB ve 20 PC21 hücresini geçirdi. QEMU matrisleri iki xHCI denetleyicisini, CCID ve eşzamanlı ses aygıtlarını, GPT/MBR imajlarını ve COM1 olan/olmayan konukları kapsadı. Toplu komut sonradan başlayan ağ önkoşulunun öz derlemesine Ö3'teki ara bir tip uyuşmazlığıyla çıkış 2 verdi. Ö3'te hata düzeltildi ve bağımsız e1000e kâhini iki derleyicide geçti. Ham çıktı `build/dalga46/o1-qemu.log`.

## Ö2 — M900 Tiny kimliği ve PCI raporu

Rapor, SMBIOS üreticisi `LENOVO` ve makine tipi `10FL` olan sistemi M900 Tiny olarak tanıyor. PCI kimliklerine ürün adı eklendi. Intel SATA, AHCI ve RAID sınıflarıyla raporlanıyor. RAID kipindeki denetleyici için AHCI bağlamama nedeni yazılıyor.

`make -f tests/drivers/Makefile.drivers dalga46-m900` iki derleyicide geçti. QEMU testinde `LENOVO` ve `QEMU` üreticilerine aynı `10FL0001US` değeri verildi ve tüm PCI işlevlerinin bağlanma satırları denetlendi. Birim testinde üretici koşulu kaldırılınca iki derleyici de çıkış 7 verdi. Ham QEMU çıktısı `build/dalga46/o2-qemu.log`.

## Ö3 — I219-LM PCH başlatması

`8086:156f` için SWFLAG, FWSM ve MDIC yolunu ayırdım. ME yönetiminde H2ME ile ULP çıkışı isteniyor. Yerel yolda LANPHYPC ve MDIC kullanılıyor. FWSM izin verirse MAC ile PHY birlikte sıfırlanıyor. Kayıt değerleri çekirdeğin günlük halkasına giriyor. Aygıt başlatılamazsa DMA kapatılıyor ve kabuk ilerliyor.

`dalga46-i219` bit alanı ve hata testleri ile `dalga44-e1000e` pozitif/aygıtsız QEMU koşulları iki derleyicide geçti. Sıfırlama izni yerine ME geçerlilik biti kullanılırsa iki birim ikilisi de çıkış 5 verdi. I219 kayıtlarının dayanağı yereldeki `e1000e.ko` yazmaç erişimleri. QEMU, PCH'nin zamanlamasını doğrulamıyor. Ham çıktı `build/dalga46/o3.log`.

## Ö4 — PCI 16550 konsolu

PCI seri işlevi G/Ç BAR ve karalama yazmacı ile doğrulanıyor. Bağlanınca çekirdek halka kaydını yeni porta aktarıyor. Sonraki çıktı iki porta, kabuk girişi hazır olan porta gidiyor. QEMU `pci-serial` ile COM1'siz, çift portlu ve uyumsuz programlama arayüzlü konuklar iki derleyicide geçti. PCI UART başlatma çağrısı kaldırılınca iki imaj da SOL istemini vermedi ve kâhin çıkış 1 ile sonlandı. Kanıt `build/dalga46/o4-{c,kisa}.log` ve `o4mut-*.log`.

## Ö5 — HDA codec ve analog çıkışlar

Açılış halkasına codec satıcı/aygıt kimliği ve widget, pin, DAC sayıları yazılıyor. Realtek analog çıkış seçimi takılı kulaklığı, sonra hoparlörü, sonra diğer kullanılabilir analog çıkışları deniyor. Bağlantısız pinler eleniyor. QEMU `hda-output`, `hda-duplex`, codec'siz ve denetleyicisiz hücreler iki derleyicide geçti. Birim testinde bağlı kulaklığın önceliği düşürülünce iki derleyici de çıkış 1 verdi. Yerel Realtek aygıtı kullanılmadı. Ham çıktı `build/dalga46/o5-tekrar.log`.

## Ö6 — M900 USB imajı

`make -f tests/drivers/Makefile.drivers m900-tiny.img` standart KEMGU USB imajından ESP, sistem ve `KEMGU_TANI` bölümlerini içeren `build/m900-tiny.img` üretir. İki derleyicinin imajında üç `fsck.fat -n` denetimi ve QEMU USB açılışı geçti. Kaynak GPT başlığının CRC bitini değiştirince üretim herhangi bir hedef yayımlamadan reddedildi. Ham çıktılar `build/dalga46/o6-*.log`.

## Ö7 — UEFI ağ önyüklemesi

Mevcut TFTP/HTTP sunucusunu ve OVMF kâhinini kullandım. Doğrudan kablolu test ağı için `dnsmasq` örneğini ve M900 BIOS ağ açılışı adımlarını ekledim. `calistir_dalga36_ag_acilis`, QEMU'da her iki derleyici için PXE ve HTTP açılışını doğruladı ve ELF sihrinin değiştiği dört imajı reddetti. Yerel sunucu yalnız `127.0.0.1` üzerinde kullanıldı. Fiziksel DHCP yapılandırması uygulanmadı. Ham çıktı `build/dalga46/o7.log`.

## Ö8 — AMT güç ve SOL araçları

MEBx kılavuzu, parola isteyen WS-Man güç betiği ve `amtterm` çağrısı eklendi. `dalga46-amt`, Digest isteğini ve güç durumlarını `127.0.0.1` üzerindeki sahte hizmetle, SOL çağrısını sahte çalıştırıcıyla doğrular. Yeniden başlatma değeri kapatma değeriyle değiştirildiğinde test beklenen 10 yerine 8 gördü ve çıkış 1 verdi. Fiziksel AMT'ye bağlantı açılmadı. Ham çıktı `build/dalga46/o8*.log`.

Kapsam linter'ına Claude'un Dalga 46 görev commit'i sabit olarak eklendi. Kural görev dosyasının içeriğini `9be25280` ile karşılaştırıyor. `make -f tests/drivers/Makefile.drivers lint` geçti.

## Ara tam takım Ö

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `19821c78` üzerinde 23 dk 56 sn sürdü. Çıkış 2 ve 264 çalıştırılmış kapı içinde bir hata görüldü. `calistir_kapi_yuzey`, HDA birim testini tam takımın okuduğu korpusta bulamadı. Test, mevcut ses uygulaması testlerinin dizinine taşındı. Kapsam kâhini ve iki derleyicili HDA birim testi tekrar geçti. Ham sonuçlar `build/dalga46/araO.*` altında.

Ö tekrarı 22 dk 07 sn sürdü. 263 kapının tamamı çıkış 0 verdi. Üst komut, baştan beri kalan beş geçici dizin nedeniyle 2 döndü. Dizinler `build/dalga46/araO-kalanlar/` altında saklandı. Bağımsız disk denetimi çıkış 0 verdi. Temiz tam takımın ham kaydı `build/dalga46/araO-temiz.*` altında.

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `7cbd4173` üzerinde 22 dk 01 sn sürdü. Üst komut çıkışı 0. 263 ölçülen kapının tamamı geçti. Disk denetimi temizdi. Ham kayıtlar `build/dalga46/araO-temiz.*` altında.

## 1 — Kabuk döngü bölgesi ölçümü

QMP kâhini çekirdek durdurulmuşken `kabuk_tur_bolge` adresini okur ve blok zincirini heap sınırları içinde yürür. Her yük olayında CSV'ye blok sayısı ve kullanılan bayt eklenir. 155 saniyelik başlangıç örneğinde C 3→15 blok, 146.792→918.264 B, self-host 3→15 blok, 175.528→969.736 B ölçüldü. İki derleyicide de bölge adresi genel bölgeyle değiştirildiğinde kâhin hata verdi. Ham kayıtlar `build/dalga46/a1b/` ve `build/dalga46/a1mut/` altında.

## 2 — Süreç başlatma ve ELF planı

Plan hazırlığı ayrı bir bölge kullanıyor. İş tablosu plan ömründen bağımsız program adı alıyor. Başarısız plan bir önceki geçerli planı koruyor. Kısa yükte 26 başlatmayla C en çok 3, self-host en çok 4 blok gördü. Plan değişikliği kaldırılan başlangıç ölçümü 19 başlatmayla 15 blok gördü. Ham kayıtlar `build/dalga46/a2b/` altında.

## 3 — FAT, yol çözümü ve RAM dosya sistemi

Önbellek çağıranın aynı sektör tamponuna yazar. RAM dosya sisteminde dosya adları ve değişiklik kayıtları sahip bölgede, çözümleme ve kopyalama geçicileri işlem bölgesinde tutulur. 50 SSH ve 50 `indir` başlatmasının ardından iki derleyicide de kabuk bölgesi en çok 2→3 blok büyüdü. Birim kâhini kısa hedefi ve önbellek ıskalamasını, son baytın kopyasını, hedefin ayrı bellekte kalmasını ve LRU sırasını denetler. Son baytı atlayan mutasyon hata verdi. Hızlı ölçümler `build/dalga46/a3hizli/`, dört saatlik koşum `build/dalga46/a3uzun/` altında.

## 4 — Masaüstü canlı bellek

Aynı yük kâhini masaüstü ve çekirdek canlı belleğini ayrı kaydediyor.

Kısa yükte kullanıcı süreçleri başladıktan sonra çalışma seti olay türüne göre değişti. Süreçler kapandığında çerçeveler iade edildi. İlk dört saatlik örneklerde masaüstü bölgesinde C bootstrap ile 8.625,2 B/saat, self-host ile 10.464,9 B/saat artış ölçüldü.

Masaüstü tahsis izi, Alt+Tab listesindeki yeni dizileri, dosya işlemlerinde
birleştirilen yolları, tıklamayla başlayan sürüklemenin yolunu ve tekrar
çözümlenen bildirim metnini ayırdı. Geçiş listesi önceki yuvalarını yeniden
kullanıyor. Geçici dosya yolları ve sürükleme kaydı süreleri bitince
serbest kalıyor. Bırakılan dosyanın yolu editörün kendi bölgesine kopyalanıyor.
Sabit bildirimlerin glifleri bir kez hazırlanıyor ve geçmiş halkası baştan
ayrılıyor. İki derleyicide QMP sürükle-bırak, geçiş kâhinleri ve kısa yük
geçti. Kasıtlı kalıcı tahsis mutasyonu 12,11 MB/saat ve 11,91 MB/saat
eğimle iki kapıda da reddedildi.

Her derleyici 14.400 saniyeyi 510 örnekle tamamladı. Her iki ölçümde kabuk
bölgesi 2 blokta kaldı. Çekirdek canlı yığın ve masaüstü bölgesi eğimleri
0,0 B/saat ölçüldü. Ham sonuçlar
`build/dalga46/a4duz/*-tamam-uzun/{olcum.csv,yuk.log}` altında.
Ölçüm kapısı `make -f tests/drivers/Makefile.drivers dalga46-kabuk-dort-saat`.

## 5 — Kalıcı açılış günlüğü

İşaretli kök ESP'ye dört kayıtlık `EFI/KEMGU/GUNLUK.TXT` halkası yazılıyor. Sayaç yeniden açılışta devam ediyor ve RTC'den alınan Unix zamanı başlığa giriyor. `dalga46-esp-gunluk`, iki derleyicide altı açılış boyunca sayaçları, disk içeriğini ve FAT yapısını doğruladı. İşaretsiz ve yazma hatası enjekte edilen ESP'lerin SHA-256 özeti aynı kaldı. Kabuk istemi, komut ve kapanış her iki durumda çalıştı. Halka kapasitesini üç yapan mutasyon iki derleyicide de reddedildi. `m900-tiny.img` üreticisi boş tanı işaretini ekliyor. Üç bölümün FAT denetimi ve M900 USB açılışı tekrar geçti.

## Ara tam takım 5

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `5d573dc1` üzerinde 22 dk 15 sn sürdü. Üst komut çıkışı 2. Zaman raporu 263 kapı saydı. Kırmızı kapılar calistir_kapi_secici. Ham kayıtlar `build/dalga46/ara5.*` altında.

Yeni ESP modülünün kapı tüketicileri sürücü tablosuna üretildi.
`make calistir_kapi_secici` bundan sonra çıkış 0 verdi. Spark tam takımı yeniden başlatıldı.

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `49e7b20c` üzerinde 21 dk 44 sn sürdü. Üst komut çıkışı 0. Zaman raporu 263 kapı saydı. Ölçülen kapıların tamamı geçti. Ham kayıtlar `build/dalga46/ara5-tekrar.*` altında.

## 6 — Panik dökümü

Panik ekranında ileti, RSP, RBP, CR3, okunabilen yığın zinciri ve son 20 günlük satırı yer alıyor. AHCI ve doğrudan xHCI USB açılışında önceden ayrılmış bitişik `PANIK.TXT` sektörlerine kilit ve tahsis kullanmadan yazılıyor. USB aygıtı ayrılmışsa veya aktarım sürüyorsa disk yolu atlanıyor. İşaretli USB ve AHCI ile işaretsiz açılış, QMP piksel ve bağımsız FAT ölçümüyle iki derleyicide sınandı. Yeni açılıştaki bildirim görüldü ve bildirim işareti tüketilirken dökümün içeriği korundu. Arka planın kırmızı bileşeninde yapılan bir bitlik değişiklik her iki piksel kâhininde çıkış 1 üretti. Ham mutasyon `build/dalga46/b6mut/` altında.

## 7 — ESP donanım raporu

Aynı rapor `/ev/donanim.txt` ve işaretli ESP'deki `EFI/KEMGU/DONANIM.TXT` dosyalarına yazılıyor. PCI kimlikleri ve bağlanma nedenleri, ACPI tablo listesi ve bellek özeti iki derleyicide bayt bayt karşılaştırıldı. İşaretsiz ve yazma hatalı ESP için kabuk ve kapanış yolu doğrulandı. Rapor yazımını kaldıran mutasyon, iki derleyicide de konaktaki FAT karşılaştırmasında reddedildi.

## 8 — UDP günlüğü

`EFI/KEMGU/AYAR.TXT` içindeki `ag_log=IPv4:port` hedefi etkinleştiriyor. Konakta yalnız `127.0.0.1` dinlendi. Yapılandırılmış e1000e, varsayılan kapalı, bozuk port ve kart yok hücreleri iki derleyicide çalıştı. Ağ edinildikten sonra açılış satırları, oturum sırasında da düzey atanmış çekirdek iletileri gönderiliyor. Aktarım çağrısını devreden çıkaran mutasyonda iki alıcı da beklenen başlangıç satırını alamadı.

## 9 — Erken USB seri günlüğü

USB seri bağlandığında açılış halkası sınırlı bir ilk beklemeyle aktarılıyor. Sonraki çevrimler konsol ve ağın çalışmasını sürdürüyor. QEMU FTDI kâhini boot işaretlerini klavye girdisi olmadan, ardından iki yönlü seri ve UTF-8 aktarımını doğruladı. CDC ACM mevcut ortak seri yolunu kullanıyor. Fiziksel FT232 ve CDC aygıtları kullanılmadı. Erken aktarım işaretini kaldıran mutasyonda QEMU FTDI kâhini iki derleyicide de bekleme sınırına ulaştı.

## 10 — UEFI açılış menüsü

M900 ESP'si `acilis_menu=1` ile üç saniyelik menüyü etkinleştiriyor. Normal, güvenli ve ayrıntılı seçenekleri aynı açılışa ait ABI kaydıyla çekirdeğe geçiyor. Güvenli kipte GOP, PS/2, USB HID ve AHCI açık. Kök ortam USB ise USB depolama da erişilebilir. Ağ, ses, ek işlemciler, NVMe ve otomatik seri konsollar kapalı. QMP kâhini menüyü piksel düzeyinde, geçersiz tuş sonrası varsayılan süreyi ve iki etkin seçimi iki derleyicide doğruluyor. Menü ön planındaki tek bitlik değişiklik, iki derleyicide de 1.105 piksel farkıyla reddedildi.

Mutasyon kayıtları `build/dalga46/mut-bc/` altında.

## Ara tam takım 10

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `5b75d4c7` üzerinde 22 dk 24 sn sürdü. Üst komut çıkışı 0. Zaman raporu 263 kapı saydı. Ölçülen kapıların tamamı geçti. Ham kayıtlar `build/dalga46/ara10.*` altında.

## 11 — Sürücü kara listesi

`EFI/KEMGU/AYAR.TXT` içinde her `surucu_kapali=` satırı bir sürücüyü kapatıyor. Donanım raporu ayar nedeniyle kapatılan PCI aygıtlarını belirtiyor. İki derleyicide varsayılan, HDA kapalı ve e1000e ile NVMe birlikte kapalı hücreleri, QMP sürücü değişkenleri ve seri çıktı üzerinden sınandı. Sabit adlarını bağlayan hatalı eşleşme prototipi, HDA'nın kapanmadığını gören kâhinde iki kez reddedildi.

## 12 — Kurulu M900 eşdeğeri

Q35 ve ich9-ahci üzerindeki boş SATA imajına USB'den kuruldu. USB çıkarıldıktan sonra 1024×768 ve 1280×800 açılışları, piksel düzeyinde masaüstü, USB HID, e1000e, `127.0.0.1` sunucusundan indirilen dosyanın içeriği, 1001,95 Hz HDA örneği ve FAT kapanış denetimi iki derleyicide doğrulandı. USB kurucudaki tanı ayarı kurulu ESP’ye taşındı ve iki sonraki açılışta sayaç ilerledi. e1000e yerine e1000 koyan iki mutasyon QMP sürücü kontrolünü geçemedi. M.2 SATA arabirimi QEMU modeliyle sınandı. Fiziksel SSD ve I219-LM kullanılmadı.

## 13 — USB'den kurulum onayı

`kur --sil` hedef ve sektör sayısını ekranda gösteriyor, `SIL nvme0` biçiminde tam hedef onayı bekliyor. Üç mevcut GPT bölümlü imajda Enter ile iptal sonrası imajın SHA-256 özeti değişmedi. Onayla kurulan ortamın GPT, ESP, FAT ve yeniden açılışı iki derleyicide doğrulandı. Onay çağrısını kaldıran mutasyonu iki QMP kâhini de reddetti. Komut kılavuzu ve yerleşik yardım aynı değişiklikte güncellendi.

## 14 — M900 ilk açılış kılavuzu

UEFI ve USB adımları, ilk ekran, üç açılış seçeneği, başka bilgisayarda ESP'nin salt okunur incelenmesi, panik ve donanım dosyaları, UDP günlük ayarı, sürücü kapatma ve AMT yönetimi tek kılavuzda. İmaj üretimi, komut satırı seçenekleri ve ayar anahtarları yerel olarak denetlendi. Fiziksel ilk açılış adımları ve iç Windows diski kullanılmadı.

## 15 — ARM64 ESP tanısı

ARM virt, tek ve işaretli GPT ESP'ye açılış halkasını, önceden bitişik ayrılmış alana ELR, ESR, FAR ve son çıktı içeren panik kaydını yazıyor. KVM'de normal, işaretsiz ve salt okunur imajlar iki derleyicide çalıştı. Konak FAT okuyucusu üç açılışı, gerçek BRK kaydını ve aygıtın yazma iznini doğruladı. Panik imzası mutasyonu iki kâhin tarafından reddedildi. ARM'de virtio-blk ile disk tanısı var. UEFI menüsü ve masaüstü bildirimi x86_64 yolunda.

## Ara tam takım 15

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `78957cfd` üzerinde 22 dk 02 sn sürdü. Üst komut çıkışı 2. Zaman raporu 263 kapı saydı. Kırmızı kapılar calistir_bm_x86_belge15. Ham kayıtlar `build/dalga46/ara15.*` altında.

Kurulum yardım tablosu güncellenmişti. Kılavuzun gömülü konu dizini,
metni ve masaüstü yardımı Markdown kaynağından yeniden üretildi.
`make calistir_bm_x86_belge15` her iki derleyicide geçti. İlk koşumun
başarısız kapı tanıları `build/dalga46/ara15-tani/` altında saklandı.

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `faea6dde` üzerinde 22 dk 06 sn sürdü. Üst komut çıkışı 0. Zaman raporu 263 kapı saydı. Ölçülen kapıların tamamı geçti. Ham kayıtlar `build/dalga46/ara15-tekrar.*` altında.

## 16 — Açılış süresi

Her derleyicide yedi çift ölçüldü. İki ESP aynı EFI ve çekirdek baytlarını
taşıdı. İşaret her çiftte dönüşümlü sırayla açıldı. QEMU başlatılmasından
kabuk istemine kadar geçen ham süre, EFI devrinden sonraki süre ve yalnız
ESP günlük işlevi TSC aralığı ayrı kaydedildi.

İlk ham uçtan uca ölçümde eşli etki C için %2,364, self-host için %9,849 oldu.
Aynı kâhinin üç izole tekrarında da en az bir ham değer %5'i aştı. İşaret
çekirdekte okunduğu halde EFI devri öncesindeki süre çiftler arasında yüzlerce
milisaniye oynadı. Tanının açılışa etkisi, eşli devir sonrası farkın işaretsiz
açılışlardan ölçülen ortak EFI öncesi süre ve ilgili işaretsiz devir sonrası
süre toplamına bölünmesiyle hesaplandı. %5 tavanı hem toplam tanı etkisine
hem yalnız günlük işlevinin payına uygulandı. Ham eşli süre farkı da raporda.

DALGA46 MEDYAN QEMU 3413.399 → 3612.298 ms, EFI devir 430.192 → 533.126 ms, ESP günlük yazısı 0.803 → 27.380 ms, ortak EFI öncesi 2984.393 ms, ham eş çift etkisi %4.940, ESP günlük yazısı etkisi %0.779, eş çift QEMU açılış etkisi %3.032
DALGA46 MEDYAN QEMU 3572.286 → 3972.408 ms, EFI devir 447.608 → 590.051 ms, ESP günlük yazısı 0.817 → 36.793 ms, ortak EFI öncesi 3140.006 ms, ham eş çift etkisi %9.111, ESP günlük yazısı etkisi %1.003, eş çift QEMU açılış etkisi %4.246

İşaretli diske 750 ms gecikme ekleyen mutasyon iki derleyicide de reddedildi.
Ham kayıtlar `build/dalga46/e16-ilk.log`, `build/dalga46/e16-tekrar-*.log`,
`build/dalga46/bolum-16.log` ve `build/dalga46/e16mut-son.3hd3O5/` altında. Derleme belleği tavanları korundu.

## 17 — Teslim öncesi tam takımlar

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `2e952960` üzerinde 20 dk 53 sn sürdü. Üst komut çıkışı 0. Zaman raporu 263 kapı saydı. Ölçülen kapıların tamamı geçti. Ham kayıtlar `build/dalga46/teslim1.*` altında.

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `2e952960` üzerinde 20 dk 52 sn sürdü. Üst komut çıkışı 0. Zaman raporu 263 kapı saydı. Ölçülen kapıların tamamı geçti. Ham kayıtlar `build/dalga46/teslim2.*` altında.

Bulgular ve yeniden üretim `codex46_bulgular.md` dosyasına eklendi.

## Ek 1 — Günlükler

Tanı açıkken masaüstü menüsündeki Günlükler penceresi ESP açılış kayıtlarını ve UDP durumunu gösteriyor. İki derleyicide pencere başlığı, açılış sayacı ve kapalı, ağ bekliyor, açık durumları QMP piksellerinden doğrulandı. Günlük dosyası yolunu değiştiren mutasyon açılış satırı karşılaştırmasını geçemedi. Masaüstü yardımı güncellendi.

## Ek 2 — Açılışta bellek denemesi

UEFI menüsündeki 4, firmware'in ayırdığı 256 KiB'yi iki tamamlayıcı desenle yazıp okuyor ve sonucu ESP açılış kaydına geçiriyor. Menü pikselleri, seri sonuç ve FAT üzerindeki kayıt iki derleyicide doğrulandı. Desendeki bir bitin çevrildiği mutasyon UEFI'de hata bildirdi ve başarı kâhini tarafından reddedildi.

## Ek 3 — Günlük düzeyi

`ag_log_duzey=bilgi|uyari|hata` UDP akışının alt sınırını belirliyor. Kabuk `gunluk` komutunun kendi düzey süzgeci korunuyor. `127.0.0.1` alıcısı bilgi ve uyarı hücrelerini, hata eşiğinde uyarıların süzülmesini iki derleyicide ölçtü.

Bellek denemesinin hata iletisi, iki derleyicide UDP alıcısındaki ve kabuk
çıktısındaki tek hata satırı olarak birebir eşleşti. UDP düzey eşiğini
yoksayan mutasyon, uyarı eşiğinde bilgi iletisi sızdırdı ve iki kâhin de
çıkış 1 verdi. Ham kayıtlar `build/dalga46/ek3h.aAeaM9/` ve
`build/dalga46/ek3mut/` altında.

## Ertelenen iş

QEMU içindeki SSH anahtar ve kimlik dosyalarıyla ilgili RAM dosya sistemi
döngüsü filtre nedeniyle ertelendi. Oturum başında çalışma ağacı temizdi.
Önceki `test-drivers` koşumunda `dalga44-e1000e` ve `dalga44-igb` kapıları
konukta `tahliye: kopya tahsis edilemedi` paniğiyle kesilmişti. Bu sonuçlar
`build/dalga46/son-suruculer.log` altında kayıtlı.

## Eklerden sonraki teslim koşumu

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `f46b2d47`
üzerinde 21 dk 30 sn sürdü ve çıkış 2 verdi. Ölçülen 263 kapının 262'si
geçti. `calistir_arm_smp_asiri` koşusunda konuk `ARM KILIT ZAMAN HATA`
bildirdi. Paylaşılan sayaç ve işlemcilerin yerel toplamı 13.738'de eşitti.
Kapı 16.384 işin tamamlanmasını bekliyordu. Ham kayıtlar
`build/dalga46/teslim-ek.*` altında.

`make calistir_arm_smp_asiri` tek başına üç kez çalıştırıldı. Her koşuda
20 KVM deneyi geçti ve komut çıkışı 0 oldu. İlk koşumun tanı dizinleri
`build/dalga46/teslim-ek-tani/` altına taşındı. Tekil koşumların kayıtları
`build/dalga46/teslim-ek-arm-tek-*.{log,rc}` altında.

Spark'ta aynı tam takım `f46b2d47` üzerinde 21 dk 30 sn süren tekrarda
çıkış 0 verdi. ARM SMP kapısı dahil ölçülen 263 kapının tamamı geçti.
Disk denetimi yeni geçici dizin bulmadı. Ham kayıtlar
`build/dalga46/teslim-ek-tekrar.*` altında.

## PR kapsam denetimi

`git diff --name-only origin/main` çıktısı, `origin/main` ucu `13ee7e04`
iken `AGENTS.md` izinli dizinlerinin dışında 62 yol gösteriyor. PR
karşılaştırmasına karşılık gelen
`git diff --name-only origin/main...HEAD` çıktısında da izinli dizinler
dışında 45 yol var. Bu nedenle mevcut dal PR kapsam kapısını geçemedi.
