# Codex Dalga 51 ilerleme kaydı

## 1. ESP çekirdek yuvaları

Dalga 41'in UEFI ham bölüm yolu ve Dalga 48'in açılış günlüğü incelendi.
`AYAR.TXT`, iki bağımsız ESP kaydı ve UEFI devir bilgisiyle A/B seçimi
kuruldu. Seçim için varsayım, `otomatik` kipte geçerli en büyük sürümü
önce denemek. Elle seçim için `A` ve `B` geçerli.

`make -f tests/drivers/Makefile.drivers dalga51-yuva` iki derleyicide
beşer OVMF açılışını geçti. Bozuk B iki deneme tüketti, üçüncü açılışta
reddedildi. Sağlam B `MASAUSTU` aşamasında iyi oldu ve bir sonraki
açılışta deneme tüketmedi. Bağımsız FAT okuyucu, iki çekirdeğin baytlarını,
kayıtların CRC32'sini ve açılış günlüğünü doğruladı. `fsck.fat -n` ve
sürücü lint kapısı geçti. UEFI kopyasında deneme azaltımı kaldırıldığında
iki derleyicide de B kaydı karşılaştırması kırmızıya düştü.
Ham kayıtlar `build/dalga51/01-yuva-tekrar.log`, `01-lint.log` ve
`01-mutasyon-{kemgu,codegen}.log`.

## 2. İmzalı güncelleme paketi

Dalga 41'in Ed25519 ve SHA-256 doğrulaması yeniden kullanıldı. `KEMUPD2`
çekirdek ve kullanıcı ELF'lerinin dosya adlarını, boylarını ve bağımsız
SHA-256 özetlerini imzalı gövdeye bağlar. `tools/guncelleme/paketle.py`
imzalı paketi üretir. Bu bölümde kullanılan geçici yayıncı anahtarı
`build/` altında üretildi.

`make -f tests/drivers/Makefile.drivers dalga51-paket` geçti. Python
üretilen paketi etkin KEMGU kodundan bağımsız açtı. C ve self-host geçerli
paketi, kesik gövdeyi, hatalı dosya özetini, geçersiz adı ve hatalı imzayı
aynı sonuçlarla işledi. Dosya özeti karşılaştırması kaldırıldığında her
iki ikili de üçüncü denetimde çıkış 3 verdi. Ham kayıtlar
`build/dalga51/02-paket.log` ve `02-mutasyon-{kemgu,codegen}.log`.

## 3. Ağdan indirme ve deneme yuvası

Kabuk ve otomatik açılan masaüstündeki **Ayarlar → Ağ → Güncelle**, aynı
imzalı paket yolunu çağırır. İndirme RAM'e yapılır. ESP kipinde güncelleme
yalnız sağlıklı yuva çalışırken ve otomatik seçim etkinse başlar. Doğrulama
tamamlanınca önce etkin olmayan yuvanın ELF'leri ve program listesi, en
son deneme kaydı yazılır. Büyük ELF'ler ayrılmış FAT sektörlerine yazılır.
Paket içindeki dosyalar konukta ayrı tamponlara kopyalanmadan doğrulanır.

`dalga51-guncel` ile iki derleyicide kesik HTTP gövdesi, bozuk özet ve
tam dolu ESP disk içeriğini korudu. Sağlam paket ikinci yuvaya yazıldı,
ikinci açılışta iyi sayıldı ve paketle gelen program bu yuvadan çalıştı.
`dalga51-grafik` iki derleyicide bağımsız PSF kâhiniyle adres alanını ve
yeniden başlatma mesajını, FAT okuyucuyla deneme kaydını doğruladı.
Deneme sayısını bire düşüren mutasyon diskteki kayıt denetiminde her iki
derleyicide kırmızıya düştü. Lint geçti. Ham kayıtlar `build/dalga51/03-*`
altında. [Ayarlar ekranı](dalga51_ekranlar/03_guncelle.png)

## 4. M900 güncelleme kılavuzu

Kılavuzda iyi çekirdekten ilk ESP yuvalarını oluşturma, büyük ELF'lere yer
ayırma, imzalı paketi ayrı bir yerel sunum dizininde yayımlama ve yeniden
açılışta yuvayı doğrulama adımları var. Konak aracı `esp_hazirla.py` yalnız
yeni bir çıktı dizini üretir. Uygulanacak ESP kopyası kullanıcıya bırakıldı.

İki derleyicinin ELF'iyle hazırlanan dizinlerde iki yuvanın boyutu,
yayınlanan ayar, uygulama alanları ve CRC32 kayıtları Python kâhiniyle
karşılaştırıldı. Var olan çıktı dizini ve geçersiz uygulama adı reddedildi.
Bir baytı dışarıda bırakan CRC mutasyonu iki yuvada reddedildi. Lint
geçti. Ham kayıtlar `build/dalga51/04-*.log`.

## 5. Boştaki masaüstünde HLT ve girdi

x86_64 TCG, dört vCPU, PS/2 ve 1280×800 masaüstü. Her ölçüm en az
60 saniye sürdü. İşlemci süresi Linux `/proc` sayaçlarından, HLT durumu
QMP'den, girdi gecikmesi QMP tuşundan bağımsız PSF piksel eşleşmesine kadar
ölçüldü. Varsayım, yüzde değerinin tek konak CPU'sının süresine göre
hesaplanmasıdır.

| Derleyici | Konak CPU taban → son | Son HLT örnekleri BSP/AP1/AP2/AP3 | Girdi medyanı taban → son |
| --- | ---: | --- | ---: |
| `kemgu` | %3,374 → %3,210 | 51/52, 52/52, 52/52, 52/52 | 26,682 → 26,785 ms |
| `codegen` | %3,621 → %3,259 | 51/52, 51/52, 52/52, 52/52 | 26,452 → 26,279 ms |

PS/2 IRQ kuyruğu boşken tekrar okunmuyor. USB'de bekleyen aktarım varsa
kuyruğun durumu kullanılıyor. Yalnız masaüstü girdi beklerken ağ servisi
kabuk turunda ilerliyor ve USB, ses veya süreç işi yoksa genel zamanlayıcı
gezintisi atlanıyor. Dalga 43'ün iki derleyici ve iki profilde girdi/çizim
kapısı, Dalga 48'in PS/2 ile HTTP kapanış kontrolü ve lint geçti.
`HLT` yerine `nop` koyulan iki ayrı çekirdekte BSP beş örneğin sıfırında
HLT'deydi ve yaklaşık bir konak CPU'sının tamamını kullandı. Ölçüm
kapısı iki mutasyonu da reddetti. Ham kayıtlar `build/dalga51/05-*.log`.

## Ara tam takım 5

Spark (`spark-3be1`) üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0 verdi. 265 kapı, 22 dk 49 sn. Başlangıçta ve sonda geçici
dizin sayısı sıfırdı. Süre raporunda `calistir_cekirdek_onbellek`
166,595 sn ile 138 sn bütçesini aştı. Ham kayıtlar `build/dalga51/tam-05/`.

## 6. Boşta AP zamanlayıcısı

Dört vCPU'da QMP'nin fiziksel bellek okuması, üretim masaüstünde AP
kesme hızının C ve self-host için sırasıyla 100,00 ve 99,94 Hz'den
24,89 ve 24,80 Hz'ye düştüğünü gösterdi. BSP 99,78–100,07 Hz aralığında
kaldı. AP boşta 40 ms tek atımlık zamanlayıcı kuruyor, kullanıcı dilimine
dönünce 10 ms periyodik kipi açıyor. Kuyruğa iş geldiğinde IPI ve kuyruk
nesli, zaman aşımını beklemeden AP'nin yeniden sınamasını sağlıyor.

`dalga51-tik` ölçümü iki derleyicide geçti. Dört katlık süreyi kaldıran
mutasyon AP hızını 98 Hz üstüne çıkardı ve iki derleyicide reddedildi.
Dört vCPU'da RTC, HPET/PIT zaman ve uyku kapıları, HDA için örnek örnek PCM
karşılaştırması ve PS/2 ile iki HTTP kapanışı geçti. Mevcut SMP tik ve
paralel asal kapıları ile lint geçti. Ham kayıtlar `build/dalga51/06-*.log`.

## 7. ACPI işlemci güç durumları

Donanım raporu doğrulanmış DSDT ve SSDT tablolarından sabit AML
`_CST` ve `_PSS` paketlerini okuyor. Yöntem çalıştırmıyor ve P-state
değerlerini yazmıyor. AP yalnız firmware aynı kip için FFH C1 tanımı
verdiğinde ve işlemci CPUID ile gerekli MWAIT C1 yeteneğini bildirdiğinde
MONITOR/MWAIT kullanıyor. Diğer AP'ler HLT ile bekliyor.

`dalga51-acpi` iki derleyicide boş tablo durumunu, geçersiz öğe sayısını
ve iki durumlu 800–2500 MHz tablosunu doğruladı. `max,monitor=on` ile
TCG gerekli C1 alt durumu bildirmedi. HLT QMP'de görüldü ve MWAIT sayacı
sıfır kaldı. İki derleyicinin MWAIT komut sırası üretilen ELF'te
doğrulandı. Alt frekansı üst frekansla değiştiren mutasyon reddedildi.
Lint geçti. Ham kayıtlar `build/dalga51/07-*.log`.

## 8. x86 SMP, iş dağıtımı ve eşzamanlı yük

Mevcut INIT–SIPI, bilet kilidi, çekirdek başına kuyruk ve iş çalma yolu
kullanıldı. İki derleyicide MADT ve QMP aynı dört APIC kimliğini gösterdi.
Üç AP çevrimiçi oldu. Dört ayrı PID ve CR3 tek donmuş QMP örneğinde dört
CPL3 çekirdeğine dağıldı. Süreçler çıkınca tüm çalışabilir kuyruklar boştu.
Çekirdek başına alınan işler C'de 135–150, self-host'ta 131–155 oldu.
İş çalma kapatılınca iki mutasyonda yalnız BSP'de bir çocuk görüldü.

Dört vCPU'da iki derleyiciyle bilet kilidinde 4 milyon geçiş, çekirdek başına
10.000 çerçeve verme/iade, 32 NVMe/MSI-X okuması, 32 klavye kesmesi,
21 ICMP yanıtı ve dosya gezgini sınandı. İşler bitince bellek eşlemi ve
FAT bütünlüğü doğrulandı. Ham kayıtlar `build/dalga51/08-*.log`.

## 9. Görev yöneticisinde çekirdek kullanımı

Görev yöneticisi son ölçüm aralığında her çekirdeğin yüzdesini gösteriyor.
BSP mevcut süre ve boşta kesme sayaçlarını kullanıyor. AP'lerin ayrı
zaman sayacı, seyrek tik altında HLT veya MWAIT beklemelerini süreyle
hesaba katıyor. 64 baytlık işlemci kaydıyla birlikte, 80 bayt isteyen
istemciler iki ek süre sayacı alabiliyor. F3 sığmayan çekirdekleri gösteriyor.

`dalga51-cpu` tek vCPU'da yalnız C0'ı, dört vCPU'da dört çekirdeği piksel
düzeyinde doğruladı. Yük AP2'ye sabitlendiğinde C ve self-host'ta C2
%100, C1 ve C3 %0 okundu. Yük bitince C2 boş duruma döndü. QMP'de PID
gerçek AP2 kaydında görüldü. Yüzdeyi sıfıra sabitleyen mutasyon iki
derleyicide de reddedildi. HLT, seyrek tik ve lint kapıları geçti.
[Görev yöneticisi](dalga51_ekranlar/09_cekirdekler.png)

## 10. Paralel iş ve masaüstü kareleri

Aynı dört parçalı asal eleği, bir ve dört vCPU'da Python kâhiniyle
karşılaştırıldı. Dört parça toplam 2.063.689 asal verdi. Duvar süresi
C'de 1,027 → 0,561 sn (1,83×), self-host'ta 1,098 → 0,517 sn (2,12×).
Her iki derleyiciyle 2 ve 8 vCPU koşuları da aynı toplamı verdi.

Dört vCPU'lu masaüstünde boşta ve üç AP'nin sabitlenmiş arka plan işi
varken altışar pencere sürükleme karesi ölçüldü. Kare profili konuk
TSC'sinden, fareden piksele süre QMP ve bağımsız PSF'den alındı.

| Derleyici | Konuk kare medyanı boş → yük | Yükte en uzun konuk kare | Fareden piksele medyan boş → yük |
| --- | ---: | ---: | ---: |
| `kemgu` | 7,527 → 14,752 ms | 23,619 ms | 24,612 → 34,238 ms |
| `codegen` | 7,861 → 15,137 ms | 23,069 ms | 24,395 → 32,315 ms |

`dalga51-kare`, üç arka plan PID'sini karelerden önce ve sonra QMP'de
doğruladı. Sunum süresini sıfıra sabitleyen mutasyon iki derleyicide de
reddedildi. Ham kayıtlar `build/dalga51/10-*.log`.
[Sürükleme karesi](dalga51_ekranlar/10_kare.png)

## Ara tam takım 10

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0 verdi. Zaman raporu 264 kapı ve 22 dk 16 sn gösterdi. Kapı
tablosundaki adlar ilk koşuyla eşleşti. Altı geçici dizin koşu öncesi
ayrıldı, disk denetimi başlangıç ve sonda sıfır geçici dizin buldu.
Önbellek kapısı ve iki bileşik kapı süre bütçesinin üstünde kaldı.
Ham kayıtlar `build/dalga51/tam-10/`.

## 11. Yük taramasının durumu

Claude'un günlüğü 19.28 TRT'de 61 tur ve tamamlanan 20 kapı gösteriyordu.
139 kapılık tarama sürüyordu. Eski ARM SMP ve x86 açılış düşüşleri,
Dalga 50'deki doğruluk, ilerleme ve başarım kanıtlarıyla eşleştirildi.
[Tarama özeti](dalga51_yuk_taramasi.md)

## 12. ARM64 ESP yuvaları ve WFI

EFI köprüsü ARM64 ELF'i seçilen ESP yuvasından yükler ve çekirdeğe DTB
ile yuva sürümünü devreder. RAMFB masaüstü çizilince seçilen deneme
kaydı başarılı olarak kaydedilir. ARM64 QEMU `virt` üzerindeki EDK2
deneylerinde 256 MiB kullanıldı. 128 MiB ön incelemesinde firmware
bağlama adresine yükleme alanı ayıramadı.

İki derleyicide bozuk B arka arkaya iki deneme tüketti ve A'ya döndü.
Sağlam B masaüstünde kalıcılaştı. Bağımsız FAT okuyucu her açılıştan
sonra sürüm, deneme sayacı, CRC ve ELF baytlarını doğruladı. Her imaj
`fsck.fat -n` kapısından geçti. Deneme azaltımını kaldıran iki mutasyon
B kaydı karşılaştırmasında reddedildi.

Doğrudan DTB açılışındaki boş masaüstü artık zamanlayıcı kesmesine kadar
WFI ile bekliyor. TCG ölçümünde konak CPU C için %100,26 → %2,05,
self-host için %100,50 → %1,45 oldu. Her iki derleyicide QMP 27 örneğin
27'sinde WFI komutunun adresinde veya hemen sonrasında durdu. Bastırılan
WFI ile örneklerin tamamı reddedildi. İki derleyicide Dalga 43 ARM
RAMFB, x86 A/B ve paket kapıları da geçti. Ham kayıtlar
`build/dalga51/12-*.log`. [ARM64 RAMFB](dalga51_ekranlar/12_arm.png)

## 13. Kullanıcı kılavuzu

Güncellemenin yönetici oturumundan çalıştırılması, elle A/B seçiminin
ardından otomatik kipe dönüş, masaüstündeki güç onayı, boşta ekran
ayarı ve çekirdek göstergeleri kılavuzda yer alıyor. ARM64'te ESP
yuvalarının hazırlığı ve 256 MiB QEMU koşulu belirtildi. İki konak
aracının yardımı, üretilen kılavuz dizini ve lint geçti. Geçici bir
kopyada kırılan yuva kılavuzu bağlantısı reddedildi. Ham kayıtlar
`build/dalga51/13-*.log`.

## 14. Performans tablosu

`dalga51-sure` ile her derleyicide üçer tek çekirdek dosyası ve üçer
ESP B yuvası açılışı ölçüldü. Kâhin, `KABUK_HAZIR` işaretinin yanında
firmware'in B seçimini de doğruladı. ESP ayarını kaldırıp koşuyu B
olarak etiketleyen mutasyon iki derleyicide reddedildi. Açılış, boşta
CPU ve paralel iş değerleri [performans tablosunda](dalga51_performans.md).
Ham kayıtlar `build/dalga51/14-*.log`.

## 15. Dalga 50 açık ölçümleri

Spark'ta CPU 16–17 üzerinde iki yük konuğuyla beş kapı birer tur koştu.
84 QEMU başlatmasının ardından tarama çıkış 0 verdi. PPI bandı,
bilet süresi ve asal hızlanması ayrı ilerleme alanlarında raporlandı.
Aynı CPU çifti üzerinde self-host ARM PPI, bilet ve asal işlemleri
ayrı QMP ölçümünden geçti. İki
derleyicinin asal toplamı doğru, hızlanmaları 1,50× altında kaldı.

Dalga 50'nin doğruluk düzeltmeleri, güncel iki yerel tam takımda geçti.
Tarama doğruluk kapısında eksik QEMU, bozulmuş FIFO ve eksik ölçüm
örneklerini reddediyor. Ham kayıtlar `build/dalga51/15-*.log` ve
`build/dalga49/yuk/tara-bw6f6wb8/`.
[Ölçüm bulguları](codex51_bulgular.md#c51-003--iki-konak-cpusında-arm64-smp-ilerlemesi)

## Ara tam takım 15

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` ilk koşuda
çıkış 2 verdi. `calistir_bm_x86_belge15`, yeni kılavuz bölümündeki
`işlemcilerin` sözcüğünü beklenen kök arama sonuçlarına katmadığı için
iki derleyicide de kırmızıydı. İlgili kapı, beklenen çekimli biçim
eklendiğinde C bootstrap ve self-host ile 166'şar komutta geçti.

Aynı tam takım komutu çıkış 0 verdi. Raporda 264 kapı ve 21 dk 44 sn
vardı. Önceki hata tanısına ait üç dizin ayrıldı. Disk denetiminde
başlangıçta ve sonda sıfır geçici dizin vardı. APIC ve çok süreçli çocuk
kapılarının bileşik süre bütçesi uyarıları sürdü. Ham kayıtlar
`build/dalga51/tam-15/`, `build/dalga51/tam-15-tekrar/` ve
`build/dalga51/15-belge15-duzeltme.log`.

## 16. M900 ilk açılış kontrol listesi

Liste, doğrulanan USB'nin ESP hazırlığını, ilk A açılışını, imzalı
paketin yerel ağdan aktarılmasını ve deneme onayını sıraya koydu.
İki yarım açılıştan sonra otomatik dönüş ve elle A/B seçiminden sonra
otomatik kipe geçiş açıklandı. İki belge bağlantısı ve açılış işaretleri
doğrulandı. Bozuk bağlantı mutasyonu reddedildi. `dalga51-yuva` iki
derleyicide bozuk yuvadan dönüşü ve iyi sürümün kalıcılaşmasını yeniden
doğruladı. Lint geçti. Ham kayıtlar `build/dalga51/16-*.log`.

## 17. İki ardışık tam takım

Spark'ta aynı `65b3804c` commit'i için
`make -k -j10 --output-sync=target test_tumu_olcum` ardışık iki kez
çıkış 0 verdi. İlk koşu 21 dk 38 sn, ikinci koşu 21 dk 35 sn sürdü.
Her rapor 264 kapı gösterdi. Başlangıçta ve sonda geçici dizin sayısı
sıfırdı. APIC ve çok süreçli çocuk kapılarının bileşik süre bütçesi
uyarıları iki koşuda da sürdü. `git diff --check origin/main` ve lint
geçti, 50 değişen yol kapsamla eşleşti. Claude'un görev dosyası ilk
commit'teki içerikle aynı. Ham kayıtlar `build/dalga51/tam-17a/` ve
`build/dalga51/tam-17b/`.

## Ek 1. Güncelleme geçmişi

**Ayarlar → Ağ → Güncelleme geçmişi** yazılabilir ESP'deki son sekiz
kaydı UTC tarih, sürüm ve sonuçla gösteriyor. Kâhin boş pencereyi ve
geçerli indirmeden sonraki `Hazır` satırını PSF pikselleriyle doğruladı.
Konak FAT okuyucusu onaydan sonra `İyi`, otomatik geri dönüşten sonra
bir kez `Geri dönüş` okudu. Kesik indirme, hatalı özet ve dolu ESP
denemelerinde ESP özeti değişmedi. `Hazır` kaydını atlayan mutasyon
iki derleyicide reddedildi. Ham kayıtlar `build/dalga51/ek1-*.log`.
[Güncelleme geçmişi](dalga51_ekranlar/ek1_guncelleme_gecmisi.png)

## Ek 2. Görev çubuğu CPU grafiği

Disk ve Bellek arasındaki 22 pikselde, çevrimiçi çekirdeklerin toplam
kapasite kullanımı yaklaşık yarım saniyelik 11 sütunla çiziliyor.
QMP dört vCPU'da iki yük PID'sini bağımsız izledi. Kâhin boş, %50,
eski ve yeni yükün doğru sıradaki sütunları ve tekrar boş durumlarını
piksel piksel denetledi. Bir ilk koşuda yük kaldırılırken oluşan ara
örnek, kâhinin geçiş deseninde eksikti. Ara örnek eklenince tek başına
üç ardışık koşu iki derleyicide geçti. Sütun yüksekliğini sıfırlayan
mutasyon reddedildi. `dalga51-cpu` ve `dalga42-cubuk` iki derleyicide
geçti. Ham kayıtlar `build/dalga51/ek2-*.log`.
[CPU grafiği](dalga51_ekranlar/ek2_cpu_grafigi.png)

## Ek 3. Güç düğmesi tercihi

Kurulu masaüstü **Sor**, **Kapat** ve **Uyku / ekran kapat** seçeneklerini
`/ayarlar/sistem.cfg` dosyasına kaydediyor. QMP fiziksel düğme olayını
gönderdi. İki derleyicide iptal, geçersiz ayarın diski değiştirmemesi,
klavye ve fare ile ayar seçimi, yeniden açılışta kalıcılık, temiz kapanış,
S3 uyanışı ve S3 yokken siyah ekran ile tuşla dönüş doğrulandı. Uyanış
kâhini öne gelen kayıtlı Ayarlar penceresini doğruluyor. Tercihi yok
sayan mutasyon iki derleyicide karartma kâhininde reddedildi.
`dalga47-guc` ve `dalga47-karart` regresyonları da geçti.
Ham kayıtlar `build/dalga51/ek3-*.log`.
[Güç düğmesi ayarı](dalga51_ekranlar/ek3_guc_dugmesi.png)

## Son teslim doğrulaması

Ek havuz tamamlandıktan sonra `19946169` uygulama commit'i Spark'ta
`make -k -j10 --output-sync=target test_tumu_olcum` ile çıkış 0 verdi.
22 dk 13 sn ve 264 kapı raporlandı. Geçici dizin denetimi başlangıçta
ve sonda sıfır gösterdi. APIC ve çok süreçli çocuk kapılarının bileşik
süre bütçesi uyarıları sürdü. `dalga51-bos` son ağaçta dört vCPU ile
60 sn'de C bootstrap için %2,829, self-host için %2,681 konak CPU ve
25,844 / 23,731 ms girdi medyanı ölçtü. HLT, C'de 208/208 ve
self-host'ta 207/208 örnekte görüldü. Lint, fark denetimi ve 56 yolun
kapsam denetimi geçti. Ham kayıtlar `build/dalga51/tam-son/` ve
`build/dalga51/son-bos.log`.
