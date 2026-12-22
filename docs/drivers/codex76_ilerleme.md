# Dalga 76 · H6

Başlangıç 48f045ed. Dalga 75 tabanı korunuyor. Kök Makefile tüm takımı
seçtiğinden include ayrı hazırlık commit’i 9664cbb0. Kayıt (292 kapı)
ve seçici geçti.

## 1 · Taşıma ölçümü

QEMU x86_64 TCG, OVMF, std VGA, 512 MiB. Süre QMP cont ile ilk
KABUK_HAZIR arasında, aynı koşucu üzerinde birer gözlem.

| Derleyici | MASAUSTU.ELF (B) | KEMGU.RD (B) | Boş (s) | Dolu (s) |
|---|---:|---:|---:|---:|
| kemgu | 1356880 | 2408137 | 18,81 | 20,97 |
| codegen | 1333424 | 2384681 | 21,16 | 21,08 |

Altı grafik uygulaması masaustu.kem içindeki menü dallarıdır. Tek ELF
tümü için yeterli. ILK.TXT ile boş paket 1050762 B. En büyük gövde
2408009 B, sınır 16773120 B. KEMRAM1 seçildi. Zaten ayrı imzalanıyor
ve aktarımı sığıyor. Tek ölçümdeki süre farkı performans garantisi vermez.
İki konuğun da ls çıktısında MASAUSTU.ELF, GOP 1280 800 5120 1 ve
RAMDISK ag 67108864 imzali vardı. Önyükleme bölümü yoktu. Elle açma
“masaustu sistem dosyasi veya ekran yok” döndürdü. Boy kapısının
sınırını onda bire indiren mutasyon bir kez eşleşti ve kırmızı verdi.

1024×768 tekrarı iki derleyicide de boş ve dolu imajla geçti.
Seçici 9664cbb0, dört kapı, rc=0. Süre yaklaşık 8 dk.

## 2 · İmzalı başlatma

KEMRAM1 bağlanırken ELF özeti ve yalnız "ac" + LF içeren MASA.CFG
okunur. PXE’de sonradan yazılan ELF başlatılmaz. ELFsiz, değiştirilmiş,
imzası bozuk (USB ve NVMe üzerinde ELF var), elle ve otomatik açılış
iki derleyicide sınandı. Otomatik ayar kontrolünü kaldıran çekirdek
(grep 1) kapalı olma denetiminde reddedildi. Kayıt 293 kapı.
Seçici 8feb20c9, 12 kapı. İlk iki seçimde rc=2 yalnız yeni kapıda.
İlkinde yaz var olan dosyayı değiştirmedi. Büyük ELF silme deneyi
FAT zincir sınırına geldi. Değiştirme için 13200 bayt merhaba.elf
silinip aynı adla başka içerik yazıldı ve cat ile okundu. İkincisinde
komut kabulü ve kapanış için ayrı KABUK_HAZIR olayları gerekti.
Düzeltmeden sonra tekil PXE kapısı rc=0. Son seçim rc=0.

## 3 · İlk kare

İlk tam çizimden sonra grafik sahibinin bildirimiyle tek hazır satırı.
Kâhin ilk satırda VM’yi durdurup gövdeyi ve çubuğun ilk 192 sütununu
karşılaştırır. Çizimden önce bildiren ELF (grep 1) “hazır anında
eksik masaüstü” ile reddedildi.
taban=9bf7783b rc=0

## 4 · Kipler ve satır adımı

OVMF 1024×768, 800×600 ve 640×480 BGR kiplerinde gövde piksel piksel,
çubuk ilk 192 sütunda ölçüldü. QEMU satır sonuna dolgu eklemedi.
Bu yüzden gerçek dikdörtgen döngüsü iki derleyiciyle konakta da koştu.
28 bayt hedef adımı, 20 bayt kaynak adımı ve üç piksellik kopyanın
her satır adresi doğrulandı. Hedef adımını 12 yapan mutasyon (grep 1)
C çalıştırmasında rc=1 verdi.
taban=7457b94d rc=0

## 5 · GOP özeti

GOP’dan satır adımı ve biçimiyle RGB geri okunuyor. Masaüstü istekleri
ve yönetici kabuğundan ekran ozet için duvar, saat dışındaki çubuk,
etkin başlık ve içerik örnekleri QMP ve PSF modeliyle eşit.
Ayrı çekirdeklerde bir piksel sağa kayma çubukta, kullanıcı sürecinin
gerçek çizim tamponunu kullanma duvarda kırmızı verdi. İlkinde bir
eşleşme, ikincisinde adres aktarımı ve okuma için birer eşleşme.
taban=6d386e8d rc=0

## 6 · Seri kayıt

H5 genel denetleyicisi ile ayrı H6 tablosu birlikte kullanılıyor.
Kayıtlı QEMU kesiti ve iki canlı otomatik açılış geçti. H5 yalnız G6
için olan dört satırı QEMU’da atlar. Kesik satır denetimi çıkarılınca
(grep 1) son LF’si eksik kayıt rc=0 verdi. Sağlam denetleyici rc=2
ile reddetti. Bellek tablosuna aynı anda en çok altı 512 MiB konuk
kaydedildi.
taban=808b20e7 rc=0

## Ara tam takım

1a5782fb üzerinde 10.10.11’de kuyruğa girildi. Kilit 10.31.46’da
alındı. 11.24.44’te `make -j10 --output-sync=target test_tumu_olcum`
rc=2 ile bitti. PXE kapısı 88,54 s sürdü, iki H6 raporunda dörder
donanım kuralı atlandı. Eksik veya yasak satır yok.

İki kırmızı hedef calistir_bm_x86_ekran_fare_bolum_c_ps2 ve
calistir_bm_x86_ekran_fare_bolum_self_ps2 idi. İkisinde de
yeniden açılışta eski kâhin KABUK_HAZIR sonrası soketi okumayı
bırakıyordu. Seri çıktı üçüncü özetin ortasında durdu. Dört
özetin sonuna kadar soket tüketilip tek hazır satırı aranıyor.
İki PS/2 bölümü 7. bölüm seçiminde yeniden sınandı. Ek tam takım
başlatılmadı. Başarısız denemelerin iki surec dizini temizlendi.

Duvar süresi 52 dk 56 sn, 274 ölçülen hedef. Açılış süresi
çekişme nedeniyle iki derleyicide de bir kez yeniden ölçüldü.
İkinci medyanlar 507,2 ve 522,6 ms ile 650 ms altında kaldı.
Süre raporundaki eski kapıların bütçe uyarıları için tavan değişmedi.

## 7 · Kayıtlı girdi

Yalnız seri yönetici kabuğunda, hazır masaüstünün PID’si için izin
açılıyor. Oynatma, HID ile aynı tuş halkasını ve aynı fare raporu
yuvasını kullanıyor. Bir önceki rapor işlenene kadar yeni olay
reddediliyor. Kuyruk testi tüketici çalışmadan dolu fare yuvasını
ve tek boş yeri kalan halkaya iki olay yazma girişimini sınar.

PXE konuğunda kapalı, bozuk, taşan sayı, geçersiz Unicode, gerçek a
glifi, geri silme, sağ kenar kırpması ve yeniden açınca kapalı olma
sınandı. PID karşılaştırması kaldırılan QEMU çekirdeği (grep 1) kapalı
durumda MASA KUYRUK döndürdü ve test reddetti.

taban=1a5782fb rc=0

## 8 · Pencere turu

İki derleyicide USB HID ve kayıtlı girdi ile aynı dokuz adım.
Her adımda 1024×744 gövde ve dört bölge karşılaştırılıyor. Alt+Tab
sonrasında geçiş panelinin kapanması için Alt bırakma olayı da
gerekiyor. Beklenen taşıma konumunu bir piksel oynatınca (grep 1)
QEMU taşıma kontrolü zaman aşımına düştü. İlk seçici rc=2 verdi.
USB yarım döşemede piksel güncellenmişti ama alan bildirimi henüz
gelmemişti. Kâhin özet istemeden önce QMP ile beklenen alanı bekliyor.
Piksel ve özet denetimleri korunuyor.

taban=45382f40 rc=0

## 9 · Uygulama envanteri ve tek açılış

Kök ve alt make veritabanları ile kuru çalıştırma izleri incelendi.
Kök test_tumu, calistir_bm_x86_ekran_fare üzerinden iki ayrı
ekran-ps2 bölümünü çalıştırır. test/bm_x86_surec_harness.sh ve
tests/qemu/surec_kahin.py içinde ilk tur ve ek açılışlar izlendi.

| Uygulama | Var olan piksel kâhini | 9 öncesinde kök takım |
|---|---|---|
| Terminal | terminal_kos, acilis_kos | Evet |
| Dosyalar | dosyalar_kos | Evet |
| Düzenle | belgeler_kos | Evet |
| Görüntüleyici | belgeler_kos, PNG | Evet |
| Ayarlar | dalga43-ayarlar, ayar_kos | Hayır |
| Görev yöneticisi | dalga42-uygulamalar, programlar_kos | Hayır |

Tekrar için `make -qp`, `make -n --trace calistir_bm_x86_ekran_fare`
ve `make -n --trace -f Makefile -f tests/drivers/Makefile.drivers dalga42-uygulamalar dalga43-ayarlar`.
Alt takımın iki eski tarifi ayrı kaldı. Yeni kapıda tek oturumda
PSF glifleri ve 256×120 PNG alanı ölçülüyor. PNG örneklemesinde
256 yerine 257 (grep 1) ilk satırda kırmızı verdi.

taban=e2b4bace rc=0

## 10 · Dayanım

Her turda aç, taşı, döşe, kapat, başlangıç görüntüsünü ve dört
özeti doğrula. QMP ile duraklatıp iki ayırıcının da boş listelerini
çıkar. H5’in sabit kullanıcı eşlemesi içindeki gerçek tahsisler bu
şekilde ölçüldü. Süreç sayısı her turda bir. H5’in aynı TCP ve
bellek koşulları için her turda 127.0.0.1 üzerinde bir yankı ve
temiz kapanış var. Sekiz saatlik kip takım dışında.

Kapanmayı önleyen ELF (grep 1) ilk turda gövde eşitliğini bozdu.
Oturum bölgesini bırakmayan ELF (grep 1) 20 turda kullanıcı tepesini
3114832 bayta, eğimi 62832,71 B/s değerine çıkardı ve H5 reddetti.
örnek=32 tcp=32 cekirdek_heap tepe=15233824 eğim=-5198.31 taban=0.00 kullanici_heap tepe=1868128 eğim=0.00 taban=0.00
örnek=32 tcp=32 cekirdek_heap tepe=15063968 eğim=-651.72 taban=0.00 kullanici_heap tepe=1802512 eğim=0.00 taban=0.00

taban=74b44de7 rc=0

## 11 · Seri oynatıcı

Başlangıç ve dokuz adımın komutları ile SHA-256 değerleri Python
piksel modelinden üretiliyor. Sahte akışta eksik bağlantı yolu,
eksik onay, hatalı özet ve hata sonrası izin kapatma sınandı.
Özet karşılaştırmasını kapatan mutasyon (grep 1) bozuk örneği
geçirdiği için test kırmızı oldu. İki gerçek QEMU Unix seri soketinde
aynı oynatıcı kullanıldı. G6 bağlantısı yapılmadı.

İlk seçimde C konuğu geri açma adımında beklenenden farklı özet
verdi. İlk hata iletisi alan adını saklamıyordu. Gelen ve beklenen
gruplar hata iletisine eklendi. Aynı C konuğunda 25 ardışık tur ve
iki derleyicide tekil PXE kapısı geçti. İlk farkın kaynağı
kesinleşmedi. İkinci seçimin tanısında self konuğunun çubuk
özetinde 64 yerine 59 karakter geldi. Aynı konaktaki Unix
soket çiftinde tüketici durduğunda tek baytlık 278 yazım sığdı.
Dört özet 390 bayt civarında. Bağlı soketin gönderim tamponunu
QEMU'ya devretmeden önce büyütünce 555 yazım sığdı. Eşitlik
denetimi değişmedi. Kısmi veri için yeniden deneme yapılmıyor.

taban=7e7584a5 rc=0

Bağlı seri soketle 25 ardışık C turu geçti. İki derleyicide
başlangıç ve dokuz adımın tümünde özetler eşleşti.

## 12 · Teslim

`git merge origin/main` ile b7a52a0a alındı. Üretilen iki kapı
haritasının çakışmaları birleşik tariflerden yeniden üretilerek
çözüldü. Birleşim 121763ae. Claude’un dosyaları origin/main ile
aynı. Kapsam kontrolü görevin KAPSAM listesine göre yapıldı.
Dalga 75’in 5829caf6 tabanı farkta görünebilir. Kendi commit’lerimde
DOKUNMA listesindeki dosyalar değişmedi.
taban=121763ae rc=0

## Son tam takım

4fea92d7, `make -j10 --output-sync=target test_tumu_olcum`. 12.08.59’da
sıraya girdi, 13.30.17’de kilidi aldı ve 14.20.13’te bitti. Kuyruk
81 dk 18 sn. Süre raporu 49 dk 54 sn. Kayıt 297 kapı, raporda
278 ölçülen hedef. İki PS/2 bölümü yeşil. Kapsam denetiminin
olumsuz örneğinde yalnız dosya listesinin bir kopyasına eklenen
tek src yolu (grep 1) rc=1 verdi.

| Yeni kök kapı | Toplam tarif süresi | Sonuç |
|---|---:|---|
| calistir_x86_masaustu_pxe | 106,82 s | geçti |
| calistir_x86_masaustu_temel | 35,83 s | geçti |
| calistir_x86_masaustu_dayanim_kisa | 69,48 s | geçti |
| Toplam | 212,13 s | 480 s altında |

H6 iki derleyicide ilk kare dahil on durumda USB ve seri özetleri
eşit buldu. Her iki kısa oturumda 32 TCP kapanışı, bir süreç, sıfır
hata, kullanıcı eğimi 0 ve düzeltilmiş çekirdek eğimi 0.

Genel rc=2. İki performans ölçümü kırmızı. Açılışta ikinci konak
medyanları 832,1 ve 995,9 ms, sınır 650 ms. Her iki yeniden ölçümde
çekişme 11. ARM paralellik oranı 1,249 ve eşik 1,50. Dört tanı
dizini temizlendi. Tavanlar ve karar kodu değiştirilmedi. İki tam
takım sınırı nedeniyle yalnız bu iki kapı tekil olarak tekrarlanıyor.

Tekil ARM denemesi 75 dk boş aralık bekledi. Başlangıç çekişmesi
13, ilk oran 1,083. Kapının kendi sessizlik bekleyişi de süreyi
doldurdu ve ikinci oran 1,478 oldu (rc=2). x86 tekil ölçümü için
bekleme sürerken ek havuzun seçici kontrolüne geçildi.

## Ek 1 · ARM64 virt RAMFB

İlk çizim ve bellek bariyerinin ardından çözünürlük, duvar ve etkin
pencere alanları, oturum kipinde ayrıca saatsiz çubuk bildiriliyor.
Seri çıkış normalde RAMFB konsoluna da yazıyor. İlk denemede
konuk ve Python aynı özeti üretse de QMP’de 16. satırdan başlayarak
161280 renk baytı değişmişti. Yalnız bildirimler sırasında metin
yansımasını durdurduk. İlk QMP örneği yeniden alınmıyor.

640×400 KVM’de C ve öz derleyiciyle normal oturumda dört bölge,
çubuksuz oturumda üç bölge ve yeniden açılış geçti. Duvarın x
koordinatını bir piksel oynatan geçici ARM imajı (grep 1) üçlü
eşitlikte kaldı. Kök takımın calistir_kem_os_arm_ag hedefi aynı
iki çekirdeği kullanarak iki oturumu da sınar.

`make test_secili TABAN=4fea92d7` ile seçilen 10 hedef geçti (rc=0).
İki çekirdekte çubuksuz yeniden açılış ve dört RAMFB bölgesi doğrulandı.

## Ek 2 · 50 kabuk ve masaüstü geçişi

Aynı imzalı açılışta her kapanışta başarılı çıkış, işleyen kabuk
ve sıfır süreç, her dönüşte bir süreç, ilk 1024×744 gövde ve dört
özet ölçülüyor. Pencere turundan hemen sonra başlamak ilk kabuk
örneğini farklı bir iş yüküyle karşılaştırıyordu. Geçişler bu
nedenle turdan önce. USB kolunun QMP örnek dosyası ayrıdır.

C ile ilk ayrı denemede kullanıcı belleği kabukta 0, açıkken
1549936 bayt. Çekirdek 14774736–14905968 aralığında iki geçici
bölge oynadı. Bu gözlemi eşik sayan ilk seçici denemesi öz
derleyicide kırmızı verdi. Dört bölgeye kadar gidip geri dönen
değerler görüldü (8085504–8347968). Her iki derleyicide aynı H5
ölçütüne geçildi. Kabuk ve masaüstü ayrı ayrı örnekleniyor. Tur
başına 127.0.0.1 üzerinden gerçek TCP yankısı ve kapanışı var.
Kullanıcı tahsisleri ısınma dahil 50 örnekte de eşit olmalı.

`make test_secili TABAN=22f1e88a` ile seçilen yedi hedef birlikte
200,9 sn sürdü (rc=0). Geçişler 144,75 ve 149,48 sn. Her iki
derleyicide de 50 kapanışta kullanıcı belleği sıfır ve 50 açılışın
tümünde kendi ilk değeriyle aynı (1549936 ve 1484320 bayt). Masa
için düzeltilmiş çekirdek eğimleri 0,02 ve 0,25 B/s, kabukta
ikisi de sıfır. Her iki koşuda 50 TCP kapanışı ve sıfır hata.
Kullanıcı ölçümüne geçiş başına 4096 bayt ekleyen geçici sürüm
(grep 1) aynı örnek sayısıyla sabitlik denetiminde kırmızı verdi.
Ekler ikinci takımdan sonra seçiciyle doğrulandı.

## Teslim öncesi tekil tekrarlar

960ea8cb üzerinde `make calistir_arm_smp_paralel` rc=0.
KVM dört süreç hızlanması 1,831 (eşik 1,50). Diğer QEMU
konukları kapandığında `make calistir_bm_x86_acilis_suresi`
başlatıldı. CPU çekişmesi sürdü. Her iki derleyicide de ilk beşli
ölçümde eşik geçildi (rc=0).

| Derleyici | Konak medyanı (ms) | Konuk medyanı (ms) | Sınır (ms) | Çekişme |
|---|---:|---:|---:|---:|
| kemgu | 510,5 | 416,9 | 650 | 2 |
| codegen | 582,9 | 462,4 | 650 | 1 |

İki tam takım da ilk koşumlarında rc=2 verdi. Kırmızı kapılar daha
sonra tekil olarak geçti. Üçüncü takım koşulmadı. Bütünleşik onay
takımı entegrasyon betiğine ait.

Teslim notları için `make test_secili TABAN=960ea8cb` iki hedefle
geçti. `make calistir_kapi_kayit calistir_kapi_butcesi calistir_kapi_yuzey`
rc=0. Üretilen 59 dosya güncel. Kapsamda 62 yol var.
