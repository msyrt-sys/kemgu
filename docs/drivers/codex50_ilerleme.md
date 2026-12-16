# Codex Dalga 50 ilerlemesi

Çalışma dalı `codex/dalga50`, taban görev commit'i `925a7052`.
Onaylayıcı tam takımlar Spark üzerinde, yerel QEMU ile koşar.

## 1. Ağ aracı boru hattı ve TCP kapanışı

`calistir_bm_x86_ag_arac` güncel dalda da `-104` verdi. C50-001'de
iki ayrı derleyiciden paket kanıtı var. Spark'taki 30 yüklü taban
turunda 7 sıfırlama görüldü. Her tur iki CPU'ya sabit ve iki TCG yük
konuğuyla, bağımsız CPU çiftlerine dağıtılarak yürütüldü.

Düzeltmenin iki dalı ayrı mutasyonla sınandı. Alım FIN'inden sonraki
pencere ilanı geri getirilince iki derleyici de testten `15` ile çıktı.
`TIME_WAIT` RST işlemi geri getirilince iki derleyici de `16` ile çıktı.
Geri alımın ardından TCP testi, yerel `calistir_bm_x86_ag_arac` ve
`calistir_chatgpt_kopru` dil kartı ile 236 test geçti. İlk 50 yüklü
düzeltme turunda TCP sıfırlaması görülmedi. 49 tur kapının tamamını
geçti. Bir tur, arka plan işinin yarım seri satırını kapanış öncesi
başvuru çıktısına aldığı için kâhinde kırmızı verdi.

C50-002'de kaydedilen kapanış yarışı ayrı commit'te düzeltildi. Kâhin
çerçeve iadesiyle birlikte `nc` arka işinin tam çıkış satırını
bekliyor. Birleşik düzeltmelerle bağımsız 50 turluk kabul başladı.
Bu kabulde 50/50 tur geçti. Her turda iki derleyiciyle dört QEMU
başlatması ölçüldü. Toplam 200 başlatmada kapı kırmızısı ve TCP
sıfırlaması görülmedi. Tamamlanan örnekler `build/dalga50/01-kabul*.log`
kayıtlarında.

## 2. ARM SMP doğruluk ve ilerleme ölçümleri

Yüklü SMP ölçümleri `ilerleme` sütununa yazılıyor. Aşırı abonelik
örneğinde `kemgu` ile 20 QEMU koşusunun 17'si tamamlandı. Kalan üçünde
QMP'den okunan sayaçlar 13.518, 13.701 ve 14.779'du. Her üçünde
yerel yazım ortak sayaçla eşleşti ve tamamlanan biletlerde sıra bozulmadı.
SMP keşfi, PPI kâhini ve 33.554.432 adaylı asal eleği de çalıştı.
Dört seçili tarama kapısı toplam 74 QEMU başlatmasıyla doğruluk
denetiminden geçti. Süre sınırı, hızlanma eşiği ve PPI bandı
ayrı sütunda raporlandı.

`codegen` ile yüklü SMP keşfi, bilet kilidi ve asal matrisi çalıştı.
Sayaç eşitliği, FIFO doğrulaması ve eksik ilerleme kaydı için üç
ayrı mutasyon ilgili Python testini kırmızıya çevirdi. Geri alım ve
`yuk-taramasi --listele` birim denetimleri geçti.

## 3. Açılış süresi ve başarım sınıfı

`calistir_bm_x86_acilis_suresi` yüklü taramada `başarım` sınıfında.
Her derleyicinin beş açılışından alınan konak ve konuk medyanları
ayrı sütunlara yazılıyor. Normal takım 650 ms eşiğini iki medyana
da uyguluyor. Taramada açılış işaretleri, QEMU çalıştırma kanıtı ve
iki derleyiciden tek birer medyan zorunlu.

| Tur | `kemgu` konak / konuk (ms) | `codegen` konak / konuk (ms) |
| ---: | ---: | ---: |
| 1 | 501,4 / 392,6 | 676,7 / 521,1 |
| 2 | 679,7 / 495,2 | 702,9 / 522,1 |
| 3 | 645,7 / 489,3 | 802,1 / 562,5 |

Otuz QEMU açılışından ölçüm alındı. Medyanı yinelenmiş bir çıktıyı
kabul eden mutasyon Python testini kırmızıya çevirdi. Mutasyon geri
alındığında yük taraması testleri ve normal açılış kararının birim
testi geçti.

## 4. ARM dosya tanımlayıcıları

`origin/main` (`1c722842`) kaynaklarıyla `calistir_arm_fd` yüklü
on turda 40 QEMU başlatmasıyla geçti. Kesilen işçinin tamamladığı
altı turun kanıtı korundu. Dört eksik tur aynı CPU çiftiyle tamamlandı.

`codegen` çekirdeğinde ARM TCG ve KVM ile dosya zinciri ve normal
açılış doğrulandı. Konakta FAT32 imajından okunan dört bayt beklenen
değerle eşleşti. C50-004'teki belge mutasyonu, ABI denetiminin aynı
sözleşme sapmasını yakaladığını gösterdi.

## 5. Taramanın ek bulguları

`calistir_bm_x86_arac16` ve `calistir_bm_x86_boru` eski tarama
kopyasında C50-004'teki aynı ABI 60 uyuşmazlığını verdi. Güncel dalda
iki kapı da geçti. Son tarama kaydı yeniden okundu. Güncellenmiş
tarama ağacında ARM fd üç turu da geçti. Kayıttaki SMP düşüşleri
Bölüm 2'de incelenen gruba ait.

`make -f tests/drivers/Makefile.drivers lint` geçti. Kapsam
mutasyonu ve görev dosyasının bütünlük denetimi C50-005'te.

## Ara tam takım 5

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0 verdi. `d7881d07` için 265 kapı 23 dk 09 sn sürdü. Disk
denetiminde 0 geçici dizin kaldı. Süre raporu bir doğrudan ve üç
şemsiye bütçe uyarısı kaydetti. Ham takım, zaman çizelgesi ve kapı
tablosu `build/dalga50/ara-5/` altında.

## 6. Ağ ayarları sekmesi

Ayarlar'da F1 ile açılan sekme aygıtları, IPv4 adresini, ağ geçidini
ve DNS'i gösteriyor. Yönetici DHCP veya sabit IPv4 profilini doğrudan
uyguluyor. Profil ESP'deki `AYAR.TXT` dosyasına yazılıyor.

`dalga50-ag-ayar` iki derleyicide QMP piksel kâhinini, DHCP paketlerini,
yanlış ağ maskesi reddini, ESP baytlarını, statik yeniden açılışı ve ağ
geçidine ping'i doğruladı. Maske sürekliliğini kaldıran mutasyon her iki
derleyicide birim testinden `25` ile çıktı. Geri alım sonrası birim ve
QEMU kapıları geçti.

## 7. DNS önbelleği ve yedek sunucu

TTL süresi dolan kayıt yeniden sorgulanıyor. Statik profilde ikinci
DNS isteğe bağlı. DHCP profilinde sunucular kira sırasıyla kullanılıyor.
İki derleyicide de 127.0.0.1 dinleyicileri ana sunucunun susmasını ve
yedek sunucuya geçişi, yanıt alınamayan sorgunun bekleme sınırını ve TTL yenilemeyi
doğruladı. Paket kayıtları 38'er çerçeve ve yaklaşık 2,47 sn gösterdi.

Ayarlar QMP kâhini ikinci adresi ve ESP'den geri yüklenmesini iki
derleyicide doğruladı. Birincil sunucuya sürekli dönen seçici mutasyonu
iki derleyicide DNS birim kapısından 17 ile çıktı.

## 8. Görev çubuğunda ağ durumu

Ethernet simgesi ve `ag durum` bağlantı yok, IP yok ve bağlı durumlarını
ayırt ediyor. İki derleyicide QMP ile bağlantı değiştirildi, DHCP kirası
kaldırıldı ve yenilendi, terminal çıktısı ve simge pikselleri karşılaştırıldı.
Simgeyi sürekli yeşil bırakan mutasyon iki derleyicide IP yok aşamasında
piksel kâhinini kırdı.

## 9. Yerel hesaplar ve ev dizinleri

Hesap ekleme varsayılan olarak `/ev/<ad>` dizinini oluşturuyor. Açıkça
verilen ev yolu eski iş akışını sürdürüyor. Hesap silme kullanıcı
dosyalarını koruyor. Geçersiz parola ve kullanımda olan ev yolu yazımı
durduruyor.

İki derleyicide yeni dizinler FAT okuyucusuyla, parola özetleri Python
SHA-256 ile, oturum dizini yeniden açılıştan sonra doğrulandı. Dizin
oluşturmayı atlayan mutasyon her iki imajda birden eksik `ada` kaydından
kaldı. Dalga 49 ekran kâhini iki derleyicide parola gizlemeyi, yanlış
parola gecikmesini ve aynı kullanıcı ile kilit açmayı doğruladı.

## 10. Dosya izinleri ve yönetici biti

Ext2 kapısı sahibi ve grup bilgilerini, yazma reddini ve kip bitlerini
QEMU ile Linux `debugfs` üzerinden doğruladı. Dosyalar penceresinde
aynı hesap açık dizine girebildi ve korumalı dizinde bağımsız PSF piksel
kâhini okunur izin hatasını doğruladı. Kabuk hata kodunun yanında
Türkçe açıklamayı gösteriyor.

Yönetici biti grup üyeliğinden bağımsız ayarlanabiliyor. Eski hesap
kayıtları GID 0 kuralıyla okunuyor. İki derleyicide de izin verildiğinde
tek komut çalıştı, izin kaldırılınca hesap yeni çağrıyı yapamadı ve
yetkili çağrılar diskteki denetim günlüğünde doğrulandı. Birim testi,
iki QEMU senaryosu ve lint geçti. Grafik hata çevirisi kaldırıldığında
aynı ekran kâhini eksik yazıyı yakaladı.

## Ara tam takım 10

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0 verdi. `1ad09a1f` için 264 kapı 22 dk 46 sn sürdü.
Disk denetiminde 0 geçici dizin kaldı. Kayıtlar `build/dalga50/ara-10/` altında.

## 11. Kilit ekranından kullanıcı değiştirme

Kilit ekranındaki F2, açılış masaüstünün ekran ve giriş sahipliğini
bırakıp yerel giriş panelini açıyor. Kullanıcı geri döndüğünde aynı
masaüstü süreci devam ediyor. Arka plandaki süreçler kendi kimlikleriyle
çalışmaya devam ediyor.

İki derleyicinin QMP kâhini giriş panelini, ikinci hesapta yanlış parola
reddini, ikinci masaüstünün ev dizinini, ilk masaüstünün PID'sine dönüşü
ve bekleyen işin `UID=1000` çıktısını doğruladı. İlk masaüstü yerine
yenisini açan mutasyon iki derleyicide de saklanan iş çıktısını kaybetti.
ABI tablosu iki mimaride doğrulandı.

Masaüstü için yeni süreç yuvası ayrılamadığında yerel giriş paneline
dönülüyor. İki derleyicide yapay yuva hatası sonrası ilk masaya
aynı PID ile dönüldü. Normal iki kullanıcı kapısı yeniden geçti.

## 12. 82574L ve I219-LM envanteri

Yerel Linux modülünde 82574L ve Q170 I219-LM PCI eşleşmeleri doğrulandı.
`belgeler/KEMGU_OS_Ag.md` PHY ve sıfırlama yollarını, K1 ile ULP'yi,
NVM erişimini ve paylaşılan kuyrukları karşılaştırıyor. KEMGU'nun
açılışta firmware'in hazırladığı MAC yazmaçlarını kullandığı ve
PCH NVM bankasına yazmadığı tablodan görülebilir.

## 13. Deneysel I219-LM bağlaması

`8086:15b7` ve önceki `8086:156f` deneysel PCH yolunu kullanıyor.
Donanım raporu bunu belirtiyor ve `surucu_kapali=i219` iki kimliği
de kapsıyor. Bağımsız Python kâhini PCI seçimi, ULP güç çevrimi, MDIO
sayfaları ve sıfırlama yazmaçlarını iki derleyicide doğruladı. TX
durdurma yazmacı ofseti mutasyonu iki derleyicide 21 ile çıktı.
M900 kılavuzu, ağsız ilk açılışta konsoldan tanı ve yedek arabirim
adımlarını açıklıyor. PHY zamanlaması fiziksel aygıt doğrulaması bekliyor.

## 14. ARM64 ağ ve hesap paritesi

RAMFB ağ ayarı x86_64 ile aynı profil ayrıştırıcısını ve DNS sunucusu
seçimini kullanıyor. İki derleyicide yanlış önek reddedildi, DNS2 FAT
yapılandırmasında bulundu ve yeniden açılışta `ag durum` satırına
yansıdı. DNS2'nin uygulanmasını kaldıran mutasyon yeniden açılış
kâhininden iki kez kaldı.

ARM hesap kapısı iki derleyicide `/ev/eda` dizinini FAT üzerinden,
çalışma dizinini ve UID'yi PL011 üzerinden doğruladı. Parola değiştirme,
yönetici ve ext2 izinleri de geçti. Grafik kullanıcı değiştirme
x86_64 açılış masaüstü üzerinden sınandı.

## 15. Kullanıcı kılavuzu ve test ölçütleri

Kılavuza ağ profili ve DNS2, yerel kullanıcı ve izin örnekleri, ext2
sahipliği ve yük taraması sınıfları işlendi. Kılavuzun arama ve masaüstü
yardım dizinleri üretildi. Belge örnekleri ve yardım karşılaştırması
lint kapısından geçti.

## Ara tam takım 15

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0 verdi. `c5f0193c` için 264 kapı 22 dk 56 sn sürdü.
Disk denetiminde 0 geçici dizin kaldı. Kayıtlar `build/dalga50/ara-15/` altında.

## 16. Ext2 izin denetiminin ölçümü

Spark'ta iki ayrı x86_64 TCG konuğu aynı iki CPU üzerinde sırayla
çalıştı. Aynı ext2 inode'u, her gruptan önce sekiz ısınma turuyla
okundu. Ölçülen 32 turda dosya okuma için açıldı, bir bayt doğrulandı,
kapatıldı, yazma için açılıp kapatıldı. İkinci çağrı diske içerik
yazmadı. Altı eşte önce çalışan kimlik dönüşümlü seçildi.

| Derleyici | UID 0 medyanı (ms) | Sahip UID 1000 medyanı (ms) | Eş farklarının medyanı (ms) |
| --- | ---: | ---: | ---: |
| `kemgu` | 1245 | 1275 | 35 |
| `codegen` | 475 | 525 | 5 |

Ölçüm açma, okuma ve kapatma zincirini kapsar. Konuk saati 10 ms
çözünürlüklüdür. `codegen` farkı tek örneğin bu çözünürlüğünden
küçük kaldı. Eş farkları iki yönde de değişti. UID 0 kısa yolu ile
sahip denetimi arasındaki farkın yanında ext2 ve emülasyon maliyetleri
bulunur. `000` kip mutasyonu iki derleyicide sahip işleminden çıkış
4 verdi. Bağımsız `debugfs` okuması test dosyasının baytlarını doğruladı.
Ham eşler `build/dalga50/16-olcum.log` dosyasındadır.

## 17. Ardışık tam takımlar

Spark'ta iki takım aynı kaynak commit'inde sırayla koştu. Her ikisi
`make -k -j10 --output-sync=target test_tumu_olcum` ile çıkış 0 verdi.

| Koşu | Kaynak | Kapı | Duvar saati |
| --- | --- | ---: | --- |
| `son-1` | `628a3df6` | 264 | 22 dk 13 sn |
| `son-2` | `628a3df6` | 264 | 21 dk 44 sn |

Takım çıktısı, zaman çizelgesi ve kapı tablosu ilgili
`build/dalga50/son-1/` ve `build/dalga50/son-2/` dizinlerinde.
Kılavuzun üretilmiş indeksine tek bayt ekleyen denetim çıkış 1 verdi.
Kaynakla eş indeks lint kapısından geçti.

## Ek 1. Ağ geçidine bağlantı testi

Ağ sekmesinden bağlantı düğmesi çalıştırıldı. İki derleyicide QMP
piksel kâhini, bağlantı açıkken ağ geçidi yanıtını ve link kesildiğinde
hata iletisini doğruladı. Paket kâhini iki başarılı isteğin de yerel
geçide gittiğini gördü. Hedefi geri döngüye çeviren mutasyon, ekran
başarılı görünse de beklenen paketleri göndermediği için kaldı.

## Ek 2. Hesaba özel tema ve klavye

Hesaplara ayrı tema ve klavye değeri kaydediliyor. İki derleyicide
piksel kâhini, iki hesap arasında farklı değerleri ve yeniden açılışta
ilk hesabın görünümünü doğruladı. Bağımsız FAT okuyucusu iki kaydı
ayrı okudu. Klavye düzenini sabitleyen kayıt mutasyonu FAT kâhininden
iki kez kaldı.

## Ek 3. Dosyalar uygulamasında izin sütunu

Ext2 kip bitleri hem masaüstü Dosyalar penceresinin liste görünümünde
hem bağımsız grafik Dosyalar uygulamasında sekizlik olarak gösteriliyor.
İki derleyicide QMP kâhini sütun başlığını ve `700` kipini doğruladı.
Her dosyaya sıfır döndüren mutasyon sütun kâhininden kaldı. Arayüz
kayıtlarıyla çekirdek ve sarmalayıcı ABI tabloları eşleşti.

## Ek havuz sonrası tam takım

`f6f78871` Spark'ta
`make -k -j10 --output-sync=target test_tumu_olcum` ile çıkış 0 verdi.
264 kapı 24 dk 06 sn sürdü. Ağ geçidi, kullanıcı tercihleri ve izin
sütunu aynı birleşik kaynakla iki derleyicide ayrıca QEMU'da geçti.
Kayıtlar `build/dalga50/ek-tam/` ve `build/dalga50/ek-son-*.log` altında.
