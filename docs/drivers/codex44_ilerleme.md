# Dalga 44 ilerleme kaydı

Ölçüm konağı Spark (`spark-3be1`, ARM64), x86_64 konuklar QEMU 8.2.2 TCG ve OVMF ile açıldı.

## 1 — Intel HDA denetleyicisi

- PCI sınıfı 04:03:00 üzerinden denetleyici bulunuyor. Sürücü 256 girişli CORB ve RIRB halkalarını kuruyor, codec işlev gruplarıyla widget bağlantılarını okuyor ve analog stereo dönüştürücüye giden yolu seçiyor.
- `make -f tests/drivers/Makefile.drivers dalga44-hda` C ve öz derleyiciyle aynı sonuçları verdi. QMP kayıt ve DMA dökümlerinde `hda-output` codec `1af40012` (9 yanıt) ve `hda-duplex` codec `1af40022` (14 yanıt) için çıkış yolu 3 → 2. Denetleyici yokken ve codec takılı değilken kabuk normal komut işledi.
- Çıkış pininin widget türünü 4'ten 5'e çeviren mutasyon iki derleyicide de ELF üretti. DMA yanıtları geldiği halde beklenen çıkış yolu kayboldu ve QEMU kapısı kırmızı döndü. Kaynak geri alındı. Ham günlükler `build/dalga44/hda-ikinci.log`, `hda-mut-kemgu.log` ve `hda-mut-codegen.log`. Sürücü lint kapısı geçti.

## 2 — Kesme tabanlı HDA PCM

- 48 kHz, 16 bit stereo akış dört BDL yuvasında dönüyor. MSI tamamlanmasıyla sürücü tüketilmiş yuvayı yeniden dolduruyor. HDA'nın kullanılamadığı durumlarda mevcut AC97 yolu kullanılabiliyor.
- `make -f tests/drivers/Makefile.drivers dalga44-pcm` iki derleyicide geçti. QEMU WAV dosyasındaki farklı sol ve sağ kanallarda 23.968 çerçeve karşılaştırıldı. Sabit gecikme hizalaması iki derleyicide de 0, RMS ve en büyük örnek farkı 0. Kapının sınırları RMS 32 ve tepe 128 örnek birimi. Bozuk WAV ve codec yokluğu açık hata üretti. QMP durdurulmuş akışı ve 0x11 biçim değerini doğruladı.
- İki derleyicide derlenen, sağ kanalı soldan alan mutasyonda RMS 4.459,79 ve tepe fark 12.770 oldu. Mevcut AC97 QEMU sınaması iki derleyicide de 7.000 genlik ve sıfır kare hata ölçtü. Günlükler `build/dalga44/pcm-son.log`, `pcm-mut-*.log` ve `ac97-*.log`.

## 3 — Masaüstü sesi

- Dosyalar, WAV açma isteğini çekirdeğin ses kuyruğuna aktarır. Görev çubuğunda düzey, sessiz ve bildirim sesi ayarlanır. Kurulu oturum `/ayarlar/ses` kaydını kullanır. [QEMU örneği](dalga44_ekranlar/03_masa_sesi.png)
- `make -f tests/drivers/Makefile.drivers dalga44-masa-ses` iki derleyicide çubuk piksellerini, Dosyalar'dan %70 düzeyde stereo WAV'ı, sessiz kipini, bildirim tonunun açılıp kapanmasını, FAT kaydını, yeniden açılışı ve ses aygıtı yokken simgenin gizlenmesini doğruladı.
- Kayıt çağrısının uzunluğunu 3 yerine 2 gönderen mutasyon iki derleyicide de grafik ELF üretti ve FAT kâhininde kaydın bulunamamasıyla yakalandı. ABI ve sürücü lint kapıları geçti. Günlükler `build/dalga44/masa-ses-son.log` ve `masa-ses-mut-*.log`.

## 4 — Intel e1000e

- Dalga 36'nın mevcut 82574L sıfırlama, MAC, DMA halkaları ve MSI-X/INTx geri dönüşü kullanıldı. Yeni kapı QMP'den PCI kimliğini, MAC yazmaçlarını ve 512 baytlık Rx/Tx halkalarını okudu.
- `make -f tests/drivers/Makefile.drivers dalga44-e1000e` iki derleyicide geçti. DHCP 10.0.2.15 verdi. Yerel HTTPS yanıtı ve Ed25519 kimlikli SSH kanalının 49.152 baytı FAT dosyalarıyla birebir eşleşti. SSH çıkış durumu 23, standart hata işareti ve NIC yokken kabuğun devam etmesi de doğrulandı.
- Rx halka boyunu 256 bayta indiren mutasyon iki derleyicide derlendi ve QMP kayıt kâhininde `(256, 512)` olarak yakalandı. Lint geçti. Günlükler `build/dalga44/e1000e-yesil.log` ve `e1000e-mut-*.log`.

## 5 — Intel igb

- Mevcut 82576 tek kuyruklu yol, `make -f tests/drivers/Makefile.drivers dalga44-igb` ile iki derleyicide geçti. QMP, Rx/Tx halka uzunluklarının yanı sıra SRRCTL'de gelişmiş Rx tanımlayıcısını ve 2 KiB tamponu doğruladı.
- DHCP, yerel HTTPS, Ed25519 kimlikli SSH ve 49.152 baytlık kanal çıktısı iki derleyicide eşleşti. Aygıtsız iki konuk da açık ağ hatası verdi ve komut işlemeye devam etti.
- Gelişmiş Rx tanımlayıcı bitini kaldıran mutasyon iki derleyicide ELF üretti. Kâhin SRRCTL'de `0x02000002` yerine `0x00000002` ölçerek mutasyonu reddetti. Günlükler `build/dalga44/igb-son.log` ve `igb-mut-*.log`.

## Ara tam takım 5

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` 21 dk 39 sn sürdü. Zaman raporunda 264 kapı ve çıkış 0. Üst düzey geçici dizin sayısı 0 → 0. Derleme belleği mevcut tavanlarla geçti. Çekirdek önbellek kapısı süre bütçesi uyarısıyla başarıyla tamamlandı. Ham günlük ve raporlar `build/dalga44/ara5.*` altında.

## 6 — Ağ taşıyıcısı

- Görev çubuğu Intel taşıyıcı değişimlerini bildiriyor ve NIC bulunmadığında tıklamayla “Ağ yok” gösteriyor. DHCP kirası yeniden alınıyor. Fiziksel ağı kullanan TCP bağlantıları `-100` ile uyanırken geri döngü bağlantıları korunuyor. [QEMU örneği](dalga44_ekranlar/06_ag_kesildi.png)
- `make -f tests/drivers/Makefile.drivers dalga44-ag-bag` e1000e ve igb ile iki derleyicide geçti. Sabit piksel kâhini iki taşıyıcı bildirimini doğruladı. Bekleyen TCP okuması `-100` döndü ve QEMU tel kaydında iki ayrı DHCP DORA görüldü. Aygıtsız görünüm de iki derleyicide geçti.
- Taşıyıcı kaybında TCP kapatmayı çıkaran mutasyon iki derleyicide ELF üretti ve bekleyen okuma `-110` zaman aşımına düşünce yakalandı. İlk igb ölçümünde kâhin kabloyu görev çubuğu ilk bağlı durumu göstermeden çekiyordu. QMP kâhini artık bağlı pikseli bekliyor. Günlükler `build/dalga44/ag-bag-son.log` ve `ag-bag-mut-*.log`.

## 7 — ACPI güç düğmesi

- FADT'deki sabit güç düğmesi SCI yoluna bağlanır. Kesme PM1_STS bitini temizler ve olayı kabuğa aktarır. Masaüstü “Kapatılıyor” iletisini çizip yerleşimi kaydeder. Çekirdek temiz S5 öncesi oturum ve dosya sistemi kayıtlarını eşitler. [QEMU örneği](dalga44_ekranlar/07_kapatma.png)
- `dalga44-guc` iki derleyicide geçti. QMP bir SCI sayımı, `POWERDOWN` ve konuk `SHUTDOWN` olaylarını doğruladı. FAT temiz bayrağı ve `/ev/ikinci` ile taşınmış Dosyalar penceresi yeniden açılışta görüldü.
- `PWRBTN_EN` bitini kapatan mutasyon her iki derleyicide ELF üretti. Masaüstü çalışmaya devam etti, kapatma pikselleri gelmedi ve kapı kırmızı oldu. Lint geçti. Günlükler `build/dalga44/guc-uc.log` ve `guc-mut-*.log`.

## 8 — Masaüstünden yeniden başlatma

- Görev çubuğundaki güç menüsü oturum kaydı ve disk eşitlemesini mevcut yeniden başlatma yoluna bağlar. [QEMU örneği](dalga44_ekranlar/08_yeniden_baslat.png)
- `dalga44-yeniden` iki derleyicide FADT ve FADT yazmacı devre dışı bırakıldığında CF9 ile konuk `RESET` ve ikinci kabuğu doğruladı. Mevcut 8042 yolu korunuyor. ABI 74 x86_64 ve 25 ARM64 çağrısıyla geçti.
- Menüde yanlış güç eylemini gönderen mutasyon iki derleyicide de derlendi ve ikinci kabuğu bekleyen kapı mutasyonu yakaladı. Lint geçti. Günlükler `build/dalga44/yeniden-son2.log` ve `yeniden-mut-*.log`.

## 9 — QEMU q35 S3

- FADT, FACS ve DSDT doğrulandığında güç menüsündeki **Uyut** seçeneği ACPI S3'e geçer. OVMF uyanış vektörü üzerinden EFI açılışı aygıtları yeniden kurar. Açık pencerelerin kaydedilmiş yerleşimi geri gelir. Bellekteki süreç durumu geri yüklenmez. [QEMU örneği](dalga44_ekranlar/09_uyku.png)
- `dalga44-uyku` C ve öz derleyicide `SUSPEND`, gerçek FACS vektörü, `system_wakeup`, `WAKEUP`, Dosyalar pikselleri, DHCP ve USB'den dizin okumayı doğruladı. QEMU `ICH9-LPC.disable_s3=1` ile seçeneğin gizlendiği de ölçüldü.
- Yanlış uyku eylemi gönderen iki derleyicinin mutasyonu QMP'yi `running` durumunda bıraktı ve kapı yakaladı. İlk USB canlı ortamında oturum kaydı etkin değildi. Pencere geri yükleme kapısı bu nedenle kurulu NVMe oturumunu kullanır. Günlükler `build/dalga44/uyku-*.log`.

## 10 — HPET ve TSC kalibrasyonu

- ACPI HPET tablosu doğrulandığında ana sayaç TSC frekansını 20 ms aralıkta ölçüyor. HPET yoksa PIT kalibrasyonu kullanılıyor. LAPIC 10 ms zaman dilimi ve mevcut monoton çağrıların sözleşmesi korunuyor.
- `dalga44-zaman` iki derleyicide QMP yetenek, etkinleştirme ve sayaç yazmaçlarını okudu. PIT 999.000 çevrim/ms, HPET C derleyicisinde 1.001.111 ve öz derleyicide 1.001.201 çevrim/ms verdi. Fark sınırı %5. İstenen 240 ms konuk uykusu HPET ile 240–250 ms ve PIT ile 240 ms ölçüldü. Kabul aralığı 24–27 konuk tiki. Seri komut ve QMP dahil bağımsız HPET ölçüm aralığı 220–480 ms.
- HPET çarpanını yarıya indiren mutasyon iki derleyicide ELF üretti ve PIT karşılaştırmasında 500.565 ile 500.588 çevrim/ms ölçüldüğü için yakalandı. Lint geçti. Günlükler `build/dalga44/zaman-ilk.log` ve `zaman-mut-*.log`.

## Ara tam takım 10

İlk Spark koşumu 21 dk 20 sn sürdü ve çıkış 2 verdi. 258 kapı geçti, altı kapı kırmızı döndü. Önceki PS/2 masaüstü kâhinleri, SCI işleyicisinin temizlediği PWRBTN_STS bitini bekliyordu. APIC örneği kabuğa ait SCI yönlendirmesini de kaydediyordu. Donanım raporu kâhini SCI kesme türünü saymıyordu. Kapı-yüzey denetimi ayrı uyku fikstürünü tam takımda bulamadı. Tanı dizinleri `build/dalga44/ara10-tanilar/` altında, ham rapor `build/dalga44/ara10.*` altında.

SCI kaydı kabuğun açılışına taşındı. PS/2 kapıları oturum sonunda QMP kapanışını ve kesme sayısını, donanım kapısı da yeni kesme türünü ölçüyor. HPET, eski APIC testine eklendi. Sürücü kapısı `baslat saat geri 1` uygulamasının iki seri işareti arasındaki konuk tiklerini ölçüyor. Kabul aralığı 92–115 tik ve QMP HPET ile 900–1.250 ms. Hedefli çapraz ölçüm günlükleri `build/dalga44/ara10-*-onarim.log` ve `build/dalga44/zaman-son*.log` altında.

İkinci Spark koşumu 21 dk 00 sn sürdü ve çıkış 2 verdi. 263 kapı geçti. C derleyicili APIC kapısında yük altındaki PIT 946.000, HPET 1.001.137 çevrim/ms ölçüldü ve %5 fark sınırı aşıldı. Tam takım kâhini artık HPET kalibrasyonunun konuk belleğine yazıldığını ve HPET ana sayacının sekiz saniyelik gözlemde 7–10 saniye ilerlediğini ölçüyor. Üç kez yalıtılmış çalıştırılan `dalga44-zaman` kapısında HPET/PIT için %5 sınırı korunuyor. İkinci koşumun raporu `build/dalga44/ara10-tekrar.*`, başarısız konuk tanısı `build/dalga44/ara10-tekrar-tanilar/` altında.

Güncellenen APIC kâhini C ve öz derleyicide ayrı ayrı üç açılışta geçti. Lint geçti. Günlükler `build/dalga44/ara10-apic-*-uc.log` ve `build/dalga44/ara10-lint-son.log` altında.

Üçüncü Spark koşumu 20 dk 51 sn sürdü ve çıkış 0 verdi. Tarif tablosunda 264 kapı yeşil. C ve öz derleyicili APIC kapıları onar açılışta geçti. Geçici dizin sayısı 0 → 0. Koşum `make -k -j10 --output-sync=target test_tumu_olcum` komutuyla yerelde çalıştı. Ham çıktı ve tablolar `build/dalga44/ara10-son.*` altında.

## 11 — Donanım raporu ve Sistem Bilgisi

- `donanim rapor` ayrıntılı UEFI bellek tanımlarını, saat kaynağını ve PCI/firmware/USB raporunu seri konsola verir. Yazılabilir ev alanında aynı baytları `/ev/donanim.txt` dosyasına kaydeder. Güç menüsündeki salt okunur **Sistem Bilgisi** penceresi tekrar açılan masaüstü oturumunda yerini korur. [QEMU örneği](dalga44_ekranlar/11_sistem_bilgisi.png)
- `dalga44-donanim` her derleyicide e1000e/HDA takılı ve çıkarılmış iki biçimde geçti. QMP PCI kimlikleri, firmware bellek tanımları, PSF hücreleri ve diskteki FAT dosyası bağımsız olarak karşılaştırıldı. HDA, FADT/CF9 ve S3 kapıları ile ABI ve lint tekrarları geçti.
- Dosya hedefi değiştirilen iki konuk doğru yolda `HATA bulunamadi` verdi. Günlükler `build/dalga44/donanim11-son.log`, `donanim11-gerileme.log` ve `donanim-mut-*.log`.

## 12 — PCI sürücü bağlama tablosu

- Ağ, xHCI, NVMe, AHCI, HDA ve AC97 seçimi ortak PCI tablosunu kullanıyor. `PCI_BAG` satırında seçilen sürücü, bekleyen ağ kartı veya başlatma hatası aygıt kimliğine bağlı. HDA codec yolu kurulmadan görev çubuğunda ses göstergesi açılmıyor.
- `dalga44-pci` iki derleyicide ağ/ses aygıtsız, yalnız HDA denetleyicili ve tüm aygıtların takıldığı üç düzeni çalıştırdı. QMP PCI kimlikleri, bağlama nedenleri, masaüstü ve ses pikselleri karşılaştırıldı. Eski HDA ve Dalga 36 donanım raporu kapıları geçti.
- e1000e adayı devre dışı bırakıldığında igb bağlandı. İki derleyicinin QMP rapor kâhini bu değişikliği yakaladı. Günlükler `build/dalga44/pci12-simge.log`, `pci12-rapor.log` ve `pci-mut-*.log`.

## 13 — USB depolamayı güvenle çıkarma

- Yeni USB depolama otomatik bağlanır. Dosyalar kenar çubuğunu yeniler ve bildirim gösterir. USB dizininde F3 ile ayırma, FAT durumunu temizleyip aygıtı eşitler ve eski bağ ile dosya tanıtıcılarının neslini geçersiz kılar. [QEMU örneği](dalga44_ekranlar/13_usb_guvenli_cikar.png)
- `dalga44-usb` iki derleyicide sıcak takmayı, PSF bildirimi ve kenar çubuğunu, FAT32 ana ve yedek BPB'nin kirli → temiz geçişini ve eski yoldaki hatayı ölçtü. `calistir_x86_usb_cikar_tak` fiziksel sökme öykünmesinde açık ve eski tanıtıcılarda EIO, yeniden bağlandıktan sonraki yeni tanıtıcıda başarılı okuma verdi.
- BPB'yi kirli bırakan mutasyon her iki derleyicide güvenli çıkarma sonrasındaki disk denetimine takıldı. Günlükler `build/dalga44/usb13-bpb.log`, `usb13-fd.log` ve `usb-mut-*.log`.

## 14 — Aynı makinede NVMe ve AHCI kurulumu

- `dalga44-cift-disk` aynı kapasiteli AHCI ve NVMe imajlarını aynı QEMU konuğuna bağladı. Kurulum önce `sata0`, sonra `nvme0` için tamamlandı. Her kurulumda diğer tam imajın SHA-256 değeri sabit kaldı. Açılış USB'sine kurulum reddedildi ve iki iç imaj da değişmedi.
- İki derleyicide GPT, ESP içeriği, sistem ELF'i ve FAT denetlendi. İki disk de takılıyken AHCI ve NVMe'den ayrı ayrı açılıp kabuk komutu çalıştırıldı.
- AHCI hedefini NVMe'ye çeviren mutasyonda iki derleyici de hedef dışı imajın değiştiğini saptadı. Günlükler `build/dalga44/cift14-ilk.log` ve `cift-mut-*.log`.

## 15 — Mutasyon envanteri ve kayıt denetimi

- Envanter 15 bölümde mutasyon, kapı, gözlem ve ham günlük eşleşmesini kaydeder. 7 PNG başlığı ve değişiklik kapsamı denetlendi. `--yerel` kipinde bütün kayıtlı günlükler bulundu.
- 14. bölüm satırı çıkarılan envanter sıra hatasıyla reddedildi. Lint geçti. Günlükler `build/dalga44/envanter15-mut.log` ve `envanter15-lint.log`.

## Ara tam takım 15

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` yerelde 22 dk 14 sn sürdü ve çıkış 0 verdi. Tarif tablosunda 264 kapı yeşil. Geçici dizin sayısı 0 → 0. Ham çıktı ve tablolar `build/dalga44/ara15.*` altında.

USB sayacı ile ses ayarının ortak görev çubuğu sözcüğünde çakıştığı görüldü. Ses ayarı doğrudan çiziciye geçirildi. Sayaç 7 ile başlayan iki QEMU konuğunda bir güvenli çıkarma 7 → 8 oldu ve sıfır ses düzeyinin pikselleri korundu. Eski masaüstü ELF'leri iki derleyicide aynı çekirdek ve olayla ilk ses çubuğunu yeşile çevirdi. Günlükler `build/dalga44/usb-ses-sinir.log`, `usb-ses-son.log` ve `usb-ses-mut-*.log`.

## 16 — ARM64 paritesi

- Yönetici seri kabuğundaki `kapat` diskleri eşitleyip firmware'in bildirdiği PSCI yöntemiyle SYSTEM_OFF çağırıyor. C ve öz derleyicide KVM virt, konuk kaynaklı QMP kapanışını ve FAT'taki son yazıyı doğruladı. Boş DTB adresi kullanılan test çekirdeğinde açık hata ve çalışan kabuk ölçüldü.
- İki derleyicide VirtIO ağ DHCP, ARP, ping, 1 MiB TCP, HTTP ve yerel HTTPS geçti. Mevcut virtio-sound kapısı QEMU WAV kaydında 1.500 Hz ve 4.500 tepe genliğini ölçtü. ARM64 virt DTB açılışında ACPI-GED güç düğmesi desteği yok. QMP `system_powerdown` sonrasında kabuk çalışmaya devam etti.
- SYSTEM_OFF kodu değiştirilince iki konuk da -1 döndürdü ve QMP `running` kaldı. Günlükler `build/dalga44/arm16-psci-son.log`, `arm16-https-*.log`, `arm16-ilk.log` ve `psci-mut-*.log`.

## 17 — Kullanıcı kılavuzunda Donanım

- İlk açılış kontrol listesi, COM1 bağlantısı, seri terminal ayarları, raporun alınması ve mini PC hazırlığındaki bilinen sınırlar Donanım bölümünde yer alıyor.
- `dalga44-kilavuz` doğrulamasında `ag durum` yerel ağ kâhiniyle, `donanim rapor` ve `cat /ev/donanim.txt` donanım raporu kâhiniyle eşleşti. Kılavuzun tamamında 193 örnek ve 506 komut satırı doğrulandı. Kâhinde bulunmayan dosya adıyla yapılan mutasyon reddedildi. Günlükler `build/dalga44/kilavuz17*.log`.

## 18 — İki ardışık yeşil tam takım

- Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` aynı `d12b10df` commit'inde yerelde ve sırayla iki kez çalıştı. İlk koşum 21 dk 41 sn, ikincisi 20 dk 53 sn sürdü. Her ikisi çıkış 0 verdi. Tarif tablolarındaki aynı 264 kapı yeşil ve geçici dizin sayısı her koşumda 0 → 0.
- `dalga44-takim-kaydi` iki başarılı kaydın commit kimliğini ve başlangıç-bitiş sırasını doğruladı. Aynı kayıt ikinci kez verilince reddedildi. Ham Spark raporları `build/dalga44/son1.*` ve `son2.*`, kayıt denetimleri `takim18-son.log` ve `takim18-mut.log` altında.

## Ek 1 — HDA ses kaydı

- `ses kaydet <yol.wav> <100..2000 ms>` HDA giriş yolunu bulur, kesmeli DMA ile 48 kHz 16 bit stereo PCM toplar ve WAV dosyasını FAT'a eşitler. QEMU ALSA dosya eklentisi girdiyi `build/` altındaki sentetik veriden aldı.
- `dalga44-kayit` iki derleyicide 9.600 stereo çerçevenin tamamını sıfır hizalama farkıyla doğruladı. ADC'siz codec ve 99 ms isteği reddedildi. Sol kanalı sağa kopyalayan mutasyon iki derleyicide örnek dizisi karşılaştırmasına takıldı. Günlükler `build/dalga44/kayit-ek1-kararli.log` ve `kayit-mut-*.log`.
- Sürücü takımı ilk geçişte dört yuvalı kayıt halkasının yük altında taştığını gösterdi. İstenen süreye ayrılan DMA alanı bir kesmeyle tamamlanıyor ve akış ikinci tanımlayıcı alanında durduruluyor. Yeni düzen paralel sınama ve üç tekil tekrarda hem C hem öz derleyiciyle 9.600 çerçeveyi birebir verdi. Günlükler `build/dalga44/kayit-sonlu-*.log`.

## Ek 2 — GOP parlaklığı ve boşta ekran

- Ayarlar, GOP renklerini F5 ile dört düzeye indirir ve F6 ile boşta kalma süresini seçer. Süre dolunca ekran kararır, girdiyle açık pencereler geri çizilir. Özellik yazılımsal GOP parlaklığını değiştirir. [QEMU örneği](dalga44_ekranlar/ek02_ekran.png)
- `dalga44-ekran` iki derleyicide %75 RGB değerlerini PSF hücreleriyle karşılaştırdı. Beş saniye ayarında tam siyah ekranı, Shift ile dönüşü, oturum açılınca varsayılanları ve 2× yazıyı doğruladı. Sabit %100 mutasyonu ilk karartılmış hücrede reddedildi. Günlükler `build/dalga44/ekran-ek2-olcek.log` ve `ekran-mut-*.log`.

## Ek 3 — RTL8139 ağ sürücüsü

- RTL8139 PCI bellek kaydını, 32 bit DMA ile klasik 8 KiB alma halkasını ve dört gönderme yuvasını kullanır. Ortak ağ katmanı aygıt adını, bağlantıyı ve sayaçları bildirir.
- İki derleyicide QMP kayıtları, DHCP, yerel HTTPS ve SSH, aygıtsız açılış ve PCI raporu geçti. NIC matrisi 130 çerçevenin alımında halka dönüşünü, CAPR değerini, bellek sayaçlarını ve pcap baytlarını doğruladı. Yayın filtresini kapatan mutasyon RCR okumasında reddedildi. Günlükler `build/dalga44/rtl-ek3-ilk.log`, `rtl-ek3-matris.log` ve `rtl-mut-*.log`.

## Ek 4 — ACPI pil göstergesi

- Üst düzey SSDT aygıtındaki statik `_HID`, `_BIF` ve `_BST` değerleri açılışta denetlenir. Pil durumu donanım raporuna ve masaüstü görev çubuğuna taşınır. Dinamik AML ve gömülü denetleyici yöntemleri için veri bulunmaz. [QEMU örneği](dalga44_ekranlar/ek04_pil.png)
- İki derleyicide QEMU'ya verilen sentetik pil tablosu %65 ve şarj durumunu gösterdi. Kâhin seri raporu ve simgenin 143 pikselini doğruladı. Standart q35 açılışında pil alanı gizli kaldı. Dolguyu küçülten mutasyon iki derleyicide reddedildi. Günlükler `build/dalga44/pil-ek4-son.log` ve `pil-mut-*.log`.

## Ekler sonrası doğrulama

- Spark'ta `a3063839` üzerinde `make -f tests/drivers/Makefile.drivers -k -j10 --output-sync=target test-drivers` 5 dk 05 sn sürdü ve çıkış 0 verdi. Ham günlük `build/dalga44/son-driverlar.log` altında.
- Sürücü takımından sonra yerel `make -k -j10 --output-sync=target test_tumu_olcum` aynı commit'te 22 dk 19 sn sürdü ve çıkış 0 verdi. Tarif tablosunda 264 yeşil kapı ve 0 → 0 geçici dizin. Zaman raporunda çekirdek önbelleği ve iki şemsiye hedef için bütçe uyarısı, x86 ekran ve ARM MCS ilerleme ölçümleri için süre uyarısı var. Ham kayıtlar `build/dalga44/ekler-sonu.*` altında.
- Lint, x86 ve ARM sistem çağrısı ABI denetimi ve yerel mutasyon envanteri geçti. 22 mutasyon kaydı ve 9 PNG doğrulandı.
