# Codex Dalga 47

## 1. Intel ağ kapıları

Aynı anda soğuk başlayan iki alt make aynı `build/codegen.ll` üzerinden
çalıştı. İlk koşumda `build/codegen` bağlanırken `main` bulunamadı
(`build/dalga47/01-ilk.log`). Her iki kapıya ortak derleme önkoşulu
bağlandı. Test betiklerinin aygıt ve ağ kâhinleri korundu.

Önceki koşumda ortak önkoşula rağmen igb, seri kabuk girişi sırasında
`tahliye: kopya tahsis edilemedi` ile kesildi
(`build/dalga47/01-son.log`). Seri yankı her tuşta satırın bütün ara
UTF-8 öneklerini ayırıyordu. Yankı artık düzenleyicideki kod noktalarını
sırayla gönderiyor. QEMU'da paralel e1000e ve igb kapılarının iki derleyicideki
dört aygıtlı ve dört aygıtsız koşumu geçti. Ayrı seri kapısının iki
derleyicideki COM1, COM2, geçersiz ayar ve aygıtsız koşulları geçti.
Kayıtlar `build/dalga47/01-seri-duzeltme.log` ve
`build/dalga47/01-seri-kapisi.log` altında.

## 2. ARM64 SMP aşırı abonelik

Spark'ta KVM ve GICv3 ile sekiz vCPU, host CPU 8 ve 9'a sabitlendi.
Her CPU'ya 40 ms çalışıp 40 ms bekleyen bir yük süreci verildi.
`kemgu` ile 10 turun tamamı geçti. İki host CPU'nun ayrı ayrı ölçülen
meşguliyeti %59,1–94,6, seri sonuç ve QMP durdurma süresi
0,032–0,528 sn idi.

İki yük süreci sürekli iş yaparken `kemgu` ile 10/10, `codegen` ile
10/10 geçti. Ölçülen host meşguliyeti %97,8–100, en yavaş tur
11,466 sn sürdü. Her tur 16.384 işi tamamladı, sayaç ve yerel toplam
eşleşti ve FIFO kâhini geçti. Konuk iş adedini CPU başına 2.048'den
2.047'ye düşüren mutasyon iki derleyicide kâhin tarafından reddedildi.
Kapının süreleri değiştirilmedi. Kayıtlar `build/dalga47/02-yuk*.log`
ve `build/dalga47/02-mut.log` altında.

## 3. ESP rapor okuyucusu

`python3 tools/donanim/rapor_oku.py YOL` bağlı ESP dizininden veya ham
disk imajından açılış sayacını, son kayıtlı aşamayı, PCI bağlanma
durumlarını, tanı ayarlarını ve panik özetini okur. İmajda ESP'yi bulmak
için `sfdisk` kullanır. Kayıtlar salt okunur.

QEMU'nun normal, güvenli kip, e1000e kara listesi ve panik açılışları
iki derleyicide geçti. Aynı ESP'nin imaj ve dizin özetleri birebir
eşleşti. Yarım kayıtta son sağlam açılış korundu. Boy sınırı denetimini
çıkaran mutasyon yarım kaydı kabul ettiği için kâhin kırmızı verdi.
Kayıtlar `build/dalga47/03-rapor.log` ve
`build/dalga47/03-mut.log` altında.

## 4. Açılış aşamaları

x86 UEFI, açılış aşamasını GOP'ta ayrı satıra çizer ve çekirdek
günlüğüne ekler. Tanı ESP'si bağlandıktan sonra ağ, ses ve masaüstü
aşamaları aynı açılış kaydına işlenir. Önceki dört kayıt halkası ve
sonraki açılışın sayacı korunur. ESP'yi erişilebilir kılan depolama
başlatılmadan önceki aşamalar GOP ve çekirdek günlük halkasındadır.

Altı yeniden açılışta halka, salt okunur ve tanı işaretsiz imaj kapıları
iki derleyicide geçti. Ses başlatma öncesinde QEMU konuğunu asan
mutasyonda rapor okuyucusu `HDA/AC97` gösterdi. GOP'taki etiketin
pikselleri iki derleyicide PSF fontundan üretilen beklentiyle eşleşti.
Kayıtlar `build/dalga47/04-qemu.log`, `build/dalga47/04-gunluk-birim.log`
ve `build/dalga47/04-mut-tekrar.log` altında.

## 5. HDA init bekçisi

HDA sıfırlama ve codec keşfi ortak tik bütçesi kullanır. Yanıt bekleyen
komut kalan bütçeyle sınırlanır. Süre aşımında halkaların durduğu
doğrulanır, DMA sayfası iade edilir ve açılış sürer. Sıfırlama onayı
gelmeyen QEMU benzetiminde iki derleyici de zaman aşımını hem ESP
günlüğüne hem donanım raporuna yazdı ve kabuğa ulaştı.
`build/dalga47/05-yanitsiz.log` iki sonucu içerir.
Genel init bekçisi açığı C47-002'de kayıtlıdır.

Kapsam denetimine değişmemiş Dalga 47 görev dosyasının başlangıç
commit'i eklendi. Intel testlerinin ortak önkoşulu korunarak hedefleri
envanterin tanıdığı biçime döndürüldü.

## Ara tam takım 5

Spark'ta `bb8d9fc2` üzerinde 22 dk 55 sn süren ölçümlü tam takım
çıkış 2 verdi. 265 kapıdan 264'ü geçti. Tek kırmızı kapı
`calistir_bm_x86_log` oldu. Aşama ve kip satırları seri çıktıda
bulunmadığı halde çekirdek halkasına yazıldığı için düşen satır sayısı
seri kâhininden farklıydı. Bu bilgiler ESP anlık görüntüsünde tutuluyor.
Log sarımı, sayfalama ve diske aktarma kâhini iki derleyicide geçti.
Normal, güvenli kip, kara liste ve panik raporları da iki derleyicide
tekrar doğrulandı. Ham kayıtlar `build/dalga47/ara5.*` ve
`build/dalga47/ara5-duzeltme/hedefli.log` altında.

İkinci Spark tam takımı `fdeb5b94` üzerinde 40 dk 18 sn sürdü ve çıkış
2 verdi. Seri log kapısı geçti. Ölçüm raporundaki 264 kapının tek
kırmızısı `calistir_bm_x86_http` oldu. 18 saniyelik TCP havuzu kapanış
kâhini `kemgu` turunda iki etkin yuva gördü. `codegen` geçti. Üç yalıtılmış
hedef koşusu iki derleyiciyle de geçti. Paket gözlemi C47-003'te.
Kayıtlar `build/dalga47/ara5-tekrar.*` altında.

Üçüncü Spark koşumu `db0c7039` hazırlanırken aynı kaynak koduyla 20 dk
52 sn sürdü ve çıkış 0 verdi. 264 kapı geçti. Seri günlük ve HTTP
hedefleri iki derleyicide de yeşildi. Ölçüm `build/dalga47/ara5-yeniden.*`
altında.

## 6. Q35 NVMe açılışı

PCIe kök port arkasındaki NVMe, ESP ve FAT32 veri bölümüyle iki kez
başlatıldı. İki derleyicide de konuk ilk dosyayı okudu, ikinci dosyayı
yazdı ve yeniden açılışta geri okudu. Konak FAT okuyucusu içeriği ve
ESP açılış sayacını, `fsck.fat` her iki bölümü doğruladı. NVMe hiç
bulunmadığında ve denetleyicinin namespace'i olmadığında USB açılışı
ve kabuk çalıştı. Konuk yazısındaki metni değiştiren mutasyon iki
konak kâhininde reddedildi. `build/dalga47/06-dal-kapi.log` ve
`build/dalga47/06-mut-*/sonuc.log` sonuçları içerir.

## 7. NVMe kurulum onayı

Kurulum kapısı USB'den Q35 PCIe kök portundaki NVMe'ye kuruyor.
Görsel silme uyarısı piksel kâhiniyle karşılaştırıldı. Enter ile iptalde
disk özeti aynı kaldı. `SIL nvme0` ile onaydan sonra konak ESP'yi ve veri
bölümünü denetledi, konuk `/diskler/nvme0p1` üzerinden yeniden başladı.
Onay metnini denetlemeyen mutasyon, boş yanıtla kuruluma geçince iki
kâhin de hata verdi. Sonuçlar `build/dalga47/07-dal-kapi.log` ve
`build/dalga47/07-mut/` altında. [QEMU ekranı](dalga47_ekranlar/07_nvme_kurulum.png)

## 8. Disk sağlığı

Donanım raporu ATA modelini, sektör sayısını ve mantıksal sektör
boyunu, NVMe için ise SMART uyarısı, sıcaklık, yedek ve aşınmayı
veriyor. SMART için mevcut denetleyici alanında ayrı bir DMA sayfası
ayrıldı. Sayfa isteği reddedildiğinde sürücü açılışı sürüyor ve rapor
`NVMe SMART yok` gösteriyor. İki derleyicide QEMU uyarı değerleri 0 ve
1 ile, AHCI tarafında `QEMU HARDDISK` ve imajın gerçek sektör sayısı
doğrulandı. SMART sayfa numarasını geçersiz yapan mutasyonda iki konuk
da kabuğa ulaştı ve AHCI raporu korundu. Kayıtlar
`build/dalga47/08-dal-kapi.log` ve `build/dalga47/08-mut/` altında.

## 9. RTC, saat dilimi ve NTP

RTC birim kapısı BCD/ikili ve 12/24 saat kiplerini doğruladı. ESP'deki
`+03:30` ile masaüstünde `13:12`, geçersiz `+14:01` ile UTC `09:42`
görüldü. Pikseller iki derleyicide de font kâhiniyle eşleşti. Başlangıç
saat dilimini yok sayan önceki çekirdek iki görsel kâhinde de reddedildi.
Kurulu sistemin açık saat dilimi ayarı ESP değerini geçersiz kılabilir.
NTP varsayılanı kapalı kaldı. Yerel SNTP sunucusuyla otomatik ve elle
ayarlama, uyumsuz damga reddi ve QMP RTC ±2 sn kapısı geçti. Kayıtlar
`build/dalga47/09-dal-kapi.log`, `build/dalga47/09-mut-*/sonuc.log` ve
`build/dalga47/09-ntp.log` altında. [QEMU ekranı](dalga47_ekranlar/09_saat_dilimi.png)

## 10. ACPI güç düğmesi

QMP `system_powerdown`, otomatik ve elle açılan masaüstünde E/H onayı
istiyor. H sonrası masaüstü giriş almaya devam etti. E sonrası konuk
çıkış yaptı, ESP temiz kapanış kaydını taşıdı ve `fsck.fat` geçti.
Sonraki temiz açılış ve QEMU'nun aniden kesildiği açılış, son kaydın
kapanış durumunu doğru gösterdi. Rapor okuyucusu durumu özetliyor.
Onay olmadan kapanan önceki çekirdek iki piksel kâhininde reddedildi.
Kayıtlar `build/dalga47/10-dal-kapi-tekrar.log` ve
`build/dalga47/10-mut-*/sonuc.log` altında.
[QEMU ekranı](dalga47_ekranlar/10_guc_onayi.png)

Önceki `dalga44-guc` kâhini kapanış onayına uyarlandı. Tuş
öncesi QMP durumu `running`, tuş sonrası S5, ACPI SCI sayacı,
temiz FAT ve geri yüklenen oturum iki derleyicide doğrulandı.
`build/dalga47/10-eski-sci.log` sonucu içerir.

## Ara tam takım 10

Spark'ta `bfedad4b` üzerinde 21 dk 54 sn süren ölçümlü tam takım 264
kapı ölçtü, çıkış 2 verdi. ACPI, RTC/NTP ve seri log kapıları geçti.
Tek hata `calistir_bm_x86_http` oldu. Beşinci bölümün ikinci koşusundaki
HTTP/TCP kapanış davranışı aynı şekilde tekrar etti. Üç yalıtılmış hedef
ve üç eşzamanlı yüklü tanı turu geçti. Kök açık. Ayrıntılar C47-003 ve
`build/dalga47/ara10-http/` altında.

## Ara tam takım 10

Spark’ta `b20e1306` üzerinde 39 dk 13 sn süren tam takım çıkış 0
verdi. 264 kapı geçti. Kayıtlar `build/dalga47/ara10-tekrar.*` altında.

## 11. Ekran karartma ve dönüş

Mevcut ekran koruyucu için QMP kâhini eklendi. 1.280 × 800 GOP
pikselinin tamamı boşta siyaha döndü. Klavye ve fare ayrı ayrı giriş
verdiğinde Ayarlar penceresi yeniden doğru piksellerle çizildi. İki
derleyicide geçen kapı, boşta eşiğini uzatan mutasyonda iki kez
kararmayı göremedi ve hata verdi. Sonuçlar `build/dalga47/11-dal-kapi.log`
ve `build/dalga47/11-mut-*/sonuc.log` altında.
[QEMU ekranı](dalga47_ekranlar/11_ekran_uyanisi.png)

## 12. Dosya yöneticisi

`dalga42-dosyalar` ve `dalga43-cop`, kopyalama, taşıma, yeniden
adlandırma, silme onayı ve dolu disk yolunu iki derleyicide doğruladı.
Yeni kapı, kurulu NVMe'nin salt okunur ESP'sindeki `BOOTX64.EFI`
dosyasını Dosyalar ile yazılabilir KEMGU veri bölümüne kopyaladı.
Konak iki dosyayı FAT üzerinden bayt bayt karşılaştırdı. Kaynak dosyanın
ilk içeriği korundu. Başka bir hedef adı kullanan mutasyon iki kâhinde
de eksik hedef olarak reddedildi. Kayıtlar `build/dalga47/12-dal-kapi.log`
ve `build/dalga47/12-mut-*/sonuc.log` altında.
[QEMU ekranı](dalga47_ekranlar/12_esp_kopya.png)

## 13. Karışık masaüstü dayanıklılığı

Q35'te iki derleyici için ayrı konuklar, NVMe veri bölümü, yerel HTTP
sunucusu, Intel HDA ve GOP ile ölçülüyor. Her tur pencere açıp kapatıyor,
NVMe üzerinde dosya kopyalayıp siliyor, indirilen dosyayı konukta bayt
bayt denetliyor, WAV çalıyor ve ekranı karartıp geri getiriyor. İki
çevrimli kısa kapı yaklaşık 49 sn sürdü. Aynı uzunlukta bozuk HTTP
verisi iki konukta da reddedildi. `build/dalga47/13-kisa-tekrar.log` ve
`build/dalga47/13-mut-tekrar-*/sonuc.log` kısa sonuçları içerir.
İlk uzun koşu 24 çevrimde iki konukta da büyüme gösterdi.
Isınma sonrasında kabuk eğimi `kemgu` için 466.218 B/saat,
`codegen` için 478.125 B/saat idi. Masaüstü canlı belleği sabitti.
İndirme sonrası süreç çıkışındaki disk eşitlemesi ile kısa bildirim
tonunun PCM dizisi, kabuk bölgesindeki artışın ana kaynaklarıydı.
Her iki işlem artık geçici bölge kullanıyor. İki derleyicinin beş
çevrimli QEMU denemesinde masaüstü ve çekirdek canlı bellek sayaçları
sabit kaldı. Kabuk bölgesine çevrim başına 240 B eklendi.
Dört çevrimlik kısa kapı ısınma sonrasında 4.096 B tavanını ve
500 Hz WAV içeriğini iki derleyicide doğruladı. Eski çekirdeklerle
ölçülen 21.648 B ve 22.296 B farklar tavanı geçti ve kapı kırmızı verdi.
Süreç çıkışında FAT yazma ve masaüstünde HDA oynatma kapıları geçti.
Kayıtlar `build/dalga47/13-kisa-dort.log`,
`build/dalga47/13-bellek-mut-*/sonuc.log`,
`build/dalga47/13-surec-kapi.log` ve `build/dalga47/13-ses-kapi.log`
altında.
İlk uzun koşu durduruldu ve düzeltilen sürümle
`make -f tests/drivers/Makefile.drivers dalga47-dayanik` yeniden
başlatıldı. İlk koşunun CSV dosyaları
`build/dalga47/dayanik.HFmh57/` altında.

6 saatlik tekrar çıkış 0 verdi. Her konuk 256 karma çevrim ve
257 QMP örneği tamamladı. Son doğrulamalar 500 Hz müzik kaydını
ve NVMe'deki kaynak dosyayı doğruladı. Eğim ilk iki ısınma turu
çıkarılarak hesaplandı. Her üç sayaç iki derleyicide de 50.000 B/saat
eğim tavanının altında kaldı.

| Derleyici | Süre (sn) | Masaüstü canlı (B/saat) | Çekirdek canlı (B/saat) | Kabuk (B/saat) | Kabuk bloğu |
| --- | ---: | ---: | ---: | ---: | ---: |
| `kemgu` | 21.600,046 | 0,0 | 15.789,2 | 10.231,7 | 2 → 3 |
| `codegen` | 21.600,052 | 0,0 | 13.222,6 | 10.228,9 | 2 → 3 |

Boş çerçeve sayısı `kemgu` için 41.491, `codegen` için 41.428'de
sabit kaldı. Kabuk her turda 240 B ekledi. Uzun koşu kayıtları
`build/dalga47/13-tam.*` altında.
[C bootstrap CSV](dalga47_olcumler/13_dayanik_kemgu.csv) ·
[Self-host CSV](dalga47_olcumler/13_dayanik_codegen.csv)

Sürücü toplamasının kapsam koşusu ve lint 28 dk 31 sn'de çıkış 0
verdi. Eski koşumda Intel ve RTL8139 testleri QEMU için `build/`
altında geçici SSH kimlikleri üretti. Kapsam koşusundan bu üç hedef
ve aynı dosya işlemlerini yapan `dalga45-bellek-kisa` ile
`dalga46-kabuk-yuk` çıkarıldı. İlk kapsam koşusundaki kısa AC97
kaydı C47-004'te. Yeşil tekrar `build/dalga47/surucu-takimi-izinli-tekrar.*`
altında.

## 14. M900 açılış takılması kılavuzu

İlk açılış kılavuzuna son aşamayı kaydetme, güvenli kip, tek sürücü
kara listesi, salt okunur ESP raporu, UDP günlük ve PXE adımları eklendi.
İmaj ve dizin için örnek rapor komutları verildi. İki iç bağlantı
doğrulandı. Hedefi olmayan bağlantı mutasyonu reddedildi.
[M900 ilk açılış kılavuzu](../../belgeler/M900_Tiny_Ilk_Acilis.md#açılış-takılırsa)

## 15. ARM64 açılış tanısı

QEMU virt açılışı BELLEK, VIRTIO-BLOK, GIC/ZAMANLAYICI, VFS ve
KABUK aşamalarını UART üzerinden gösteriyor. Bağlanabilen tanı
ESP'sindeki halkaya aynı sıra ekleniyor. İki derleyicide üç açılış
ve panik kaydı, salt okunur ve işaretsiz ESP doğrulandı.

VirtIO blok sürücüsü sıfırlama onayını ARM genel sayacıyla en fazla
bir saniye bekliyor. Sıfırlama onayı gelmezse aygıtın DMA halkası
yeniden kullanılmıyor ve UART, süre aşımını tanı yoluna geçmeden önce
yazıyor. Legacy aygıt da tanı yoluna döndü. Yanıtsız yazmaç
benzetiminde QEMU, `kemgu` için 1,142 sn ve `codegen` için 1,128 sn
sonra tanı işaretine ulaştı. Aşama adını değiştiren ve bekçiyi
atlayan mutasyonlar iki derleyicide reddedildi.
Kayıtlar `build/dalga47/15-bekci-dal.log`,
`build/dalga47/15-bekci-mut.log` ve `build/dalga47/15-mut-*.log`
altında.

## Ara tam takım 15

Spark'ta `9e35b71b` üzerinde ölçümlü tam takım 21 dk 22 sn sürdü.
264 kapı geçti ve üst komut çıkış 0 verdi. Ham kayıtlar
`build/dalga47/ara15.*` altında.

## 16. Açılış süresi

Q35, aynı HDA ve depolama aygıtlarıyla `866a166c` temel sürümünü
ve `fdeb5b94` aşama işaretleri ve HDA bekçisi sürümünü karşılaştırdı.
Süre QEMU sürecinin başlatılmasından ilk `KABUK_HAZIR` işaretine
kadar ölçüldü. Her derleyici için yedi çiftte ilk açılan sürüm
değiştirildi. ESP günlüğü her imajın beklenen sürümünü doğruladı.

İlk sabitlenmemiş C ölçümünde medyan fark %3,550 idi. Spark'ın
2,81 ve 3,90 GHz host çekirdekleri arasında göçü kaldırmak için
tekrarın iki imajı da CPU 8'e sabitlendi. Kâhin %3 tavanını kullandı.

| Derleyici | Temel medyan (ms) | Aşama medyanı (ms) | Eşli medyan etki |
| --- | ---: | ---: | ---: |
| `kemgu` | 3.414,657 | 3.458,033 | %1,270 |
| `codegen` | 3.457,477 | 3.526,291 | %1,915 |

Kabuk hazır işareti öncesine 400 ms gecikme ekleyen mutasyon,
eşli medyanı %13,028 ve %13,396'ya çıkardı. İki kâhin de reddetti.
Tekrar komutu
`taskset -c 8 bash tests/drivers/fs/dalga47_acilis_olcum.sh 866a166c fdeb5b94`.
Kayıtlar `build/dalga47/16-olcum.log`, `16-sabit.*` ve
`16-mut-*.log` altında.
[C bootstrap CSV](dalga47_olcumler/16_acilis_kemgu.csv) ·
[Self-host CSV](dalga47_olcumler/16_acilis_codegen.csv)

Önceki Dalga 46 ölçümü, son ESP yazısının yeni çağrı noktasına
bağlandı. Self-host, eski ölçümün eşli EFI devir hesabında %5,030
ile %5 tavanını aştı. Günlük tamponu baştan ayrıldı ve ardışık
açılış aşamaları bağlı ESP'nin doğrulanmış tanı işaretini yeniden
kullandı. Kapanış tanı işaretini güncel diskten kontrol ediyor.
Önceki kapının yedi çiftli tekrarı C bootstrap için %3,545,
self-host için %4,862 ile geçti. Kayıtlar
`build/dalga47/16-eski-yedi.log` ve `16-eski-isaret.*` altında.
ESP raporu, ACPI kapanışı ve seri günlük kapıları iki derleyicide
tekrar geçti. Kayıtlar `16-rapor-guc.log` ve `16-log-kapi.log` altında.

## Ek 1. Sistem Bilgisi

Güç menüsündeki Sistem Bilgisi penceresi CPU, bellek, disk, ağ ve
sürücü ayrıntılarının yanında çekirdek girişinden ilk kabuk hazır
işaretine kadar geçen açılış süresini gösteriyor. HDA/e1000e olan
ve bu iki aygıtın olmadığı QEMU şekillerinde süre seri zaman
damgası ve PSF piksel kâhiniyle doğrulandı. Süreyi kaydetmeyen
mutasyon iki derleyicide reddedildi. Kayıtlar
`build/dalga47/ek1-dal.log` ve `build/dalga47/ek1-mut.log` altında.
[QEMU ekranı](dalga47_ekranlar/ek1_sistem_bilgisi.png)

## Ek 2. Klavye düzeni

`dalga45-klavye` iki derleyicide Türkçe Q, ABD ve Türkçe F
göstergelerini, Ayarlar seçimini ve Ctrl+Alt+Boşluk geçişini
piksel düzeyinde doğruladı. FAT'ta kayıtlı Türkçe F, yeniden
açılışta giriş dizisini doğru çözdü. Açılışta düzeni Türkçe Q'ya
döndüren mutasyon iki derleyicide kalıcılık kapısında reddedildi.
Kayıtlar `build/dalga47/ek2-dal.log` ve `build/dalga47/ek2-mut.log`
altında. [QEMU ekranı](dalga47_ekranlar/ek2_klavye.png)

## Ek 3. Ekran çıkışları

M900 kılavuzu, masaüstünün firmware tarafından seçilen tek GOP
yüzeyini kullandığını belirtiyor. Bağımsız ikinci DisplayPort
çıkışı açık iş olarak kaydedildi.
[Ekran çıkışları](../../belgeler/M900_Tiny_Ilk_Acilis.md#ekran-çıkışları)

## 17. Ardışık tam takımlar

Güncel `main` (`721dfea6`) mevcut dala birleştirildi. Kılavuzun
konuk arama dizini Markdown kaynağından yeniden üretildi. Yerel
lint geçti. `git diff --name-only origin/main` ve üç noktalı PR
karşılaştırması aynı 55 izinli yolu gösterdi.

Spark'ta aynı `7c9e858b` kaynak sürümünde
`make -k -j10 --output-sync=target test_tumu_olcum` iki kez art arda
çalıştı. Her koşudan önce geçici build dizinleri ve Python önbellekleri
temizlendi.

| Koşu | Geçen kapı | Duvar süresi | Çıkış |
| --- | ---: | ---: | ---: |
| 1 | 264 | 22 dk 29 sn | 0 |
| 2 | 264 | 20 dk 57 sn | 0 |

Ham kayıtlar `build/dalga47/son1.*` ve `build/dalga47/son2.*` altında.

Aynı kaynakta kapsam içindeki sürücü toplaması ve lint 27 dk
50 sn'de çıkış 0 verdi. 13. bölümde kaydedilen beş SSH kimlik
hedefi bu koşunun dışında tutuldu. Ham kayıtlar
`build/dalga47/son-surucu.*` altında.
