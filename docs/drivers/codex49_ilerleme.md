# Codex Dalga 49 ilerleme kaydı

## 1. QEMU yük taraması

Tarama kök make takımının sınıf haritasından 171 kapı seçiyor.
İki TCG yük konuğu ve hedef aynı iki host CPU'suna sabitlenir.
Her turda ölçümlü tarifler ve QEMU başlatmaları tutulur.
`python3 -B tests/qemu/dalga49_yuk_test.py` ve
`python3 -B tests/qemu/yuklu_kahin_test.py` geçti. QEMU çalıştırma
kanıtını zorunlu tutan koşul kaldırıldığında aynı birim kapısı
sahte yeşili reddetti. Ham mutasyon günlüğü
`build/dalga49-01-mutasyon.log` altında.

İlk saha doğrulaması mevcut ARM64 smoke ve x86_64 Ring 3 kapılarıyla
yapıldı. Bunlar kendi özgün derleyici ve test matrislerini kullanır.
Tam taramanın kapsamı ve gerçekleşen tekrarlar CSV'de ayrı izlenir.

## 2. ARM64 SMP aşırı abonelik

İlk iki tarama turu 20 saniyede sırasıyla 13.157 ve 12.389 işte kaldı.
Sayaç kaybı yoktu. İki derleyiciyle üç eşli tanı turu geçti. Ayrı
kırmızı tanı turunda konuk ilerlemesi ve host koşulabilir beklemesi
ölçüldü. Bilet devrinin host zamanlamasına bağımlılığı C49-001'de kayıtlı.

## 3. Tekrar çalıştırılabilir yük hedefi

`make -f tests/drivers/Makefile.drivers yuk-taramasi` taramayı açar.
`--listele` konuk başlatmadan planı gösterir. Kılavuzda donanım
çekişmesi, bütçe oranı ve hedef seçimi açıklanıyor. Bu dalgada ayrı
yürütülen NIC matrisi taramaya dahil edilmiyor.

## 4. QMP kesinti deneyi

x86_64 QEMU'da iki derleyiciyle aynı 50 tohumlu yazma sınırı koşuldu.
Tamamlanmış iki işlemde de yeni dosya eksiksiz ve fsck temizdi.
Aşağıdaki sayılar her derleyici için aynıdır.

| Bölüm | Kesinti | Eski | Yeni | Yarım | fsck bulgusu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FAT32 ESP | 28 | 24 | 4 | 0 | 27 |
| ext2 | 22 | 15 | 1 | 6 | 9 |

Ham partition tabloları ve seri günlükler `build/dalga49/` altında.
Süre dışındaki sonuçlar `dalga49_olcumler/kesinti-taban.csv` içinde.
ESP'de farklı çekirdek boyları nedeniyle değişen sektör adresleri
iki ayrı sütunda tutuluyor.
Tekrar komutu `bash tests/drivers/fs/dalga49_kesinti.sh --isci 3`.

## 5. Kalıcı yazma sırası

ESP tanı yazımları uygun ayrılmış alanı olan FAT32 biriminde mevcut
sektör günlüğünü kullanıyor. ext2 dosya yazımı önce dolaylı blokları ve
tahsisleri kalıcılaştırıyor, inode ve dizin girdisini yayımlıyor, eski
blokları son evrede bırakıyor. Sözleşme
[Dosya sistemi yazma sırası](../../belgeler/Dosya_Sistemi_Yazma_Sirasi.md)
belgesinde.

Tohum 49 ile iki derleyici aynı 50 sonucu verdi. 25 ESP kesintisinin
hepsinde konuk yeniden açıldı, iki FAT kopyası ve hedef dosya denetlendi.
25 ext2 kesintisinin hiçbirinde yarım dosya kalmadı. Tüm ext2 imajları
konakta gerekirse onarıldıktan sonra aynı eski veya yeni içeriği verdi.
Ham imajlarda 24 ESP ve 7 ext2 denetim kaydı vardı. Bir ESP imajındaki
FAT ayrışması yeniden açılışta giderildi. İki ESP kesintisinde konuk,
etkin günlükteki yeni içeriği tamamladı.

Eski çekirdekle mutasyon, ESP 37'de günlük yolunun yokluğunu ve ext2
20'de yarım dosyayı yakaladı. Mevcut ext2 yazma, dizin ve dolu disk
QEMU kapıları iki derleyicide geçti. Rapor
`dalga49_olcumler/kesinti-yazma-sirasi.csv` ve ham günlükler
`build/dalga49/` altında.

## Ara tam takım 1

Beşinci bölümün ardından Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`
22 dk 28 sn sürdü ve çıkış kodu 0 oldu. Yeni geçici dizin sayısı sıfır.
Ham çıktı ve ölçümler `build/dalga49/ara-1*` altında.

## 6. Kirli kapanış sonrası `/ev` denetimi

Önceki ESP kaydı kirli kapanış gösterdiğinde açılış, `/ev` FAT
zincirlerini mevcut fsck koduyla denetler. Onarılabilir sahipsiz kümeler
iade edilir. Çapraz zincir görülen dosya sistemi salt okunur kalır.
Temiz kapanış bu taramayı tetiklemez. Masaüstü denetim sonucunu bildirir.

`bash tests/drivers/fs/dalga49_fsck_acilis.sh` üç imajı iki derleyicide
doğruladı. Test üç kümenin iadesini, onarılan bölüme yazmayı ve çapraz
zincirli bölümün baytlarının korunmasını konakta karşılaştırdı. Onarım
ve salt okunur bildirimleri aynı fontla üretilmiş piksellerle eşleşti.
Önceki çekirdek, otomatik onarımın kalıcı günlüğünü doğrulayan denetimde
kırmızı verdi. Kayıtlar `build/dalga49/fsck-acilis-b.log` ve
`build/dalga49/fsck-mutasyon.log` altında.

[Açılışta disk denetimi bildirimi](dalga49_ekranlar/06_fsck.png)

## 7. Görev yöneticisinin süreç ölçümleri

Mevcut 60 saniyelik grafik, onaylı sonlandırma ve kaynak iadesi
iki derleyicide tekrar ölçüldü. Süreç listesine ayrılmış 4 KiB blok
sayısı ve bir ölçüm aralığındaki CPU payı eklendi. Üst satır çekirdek
ve masaüstü için blok sayılarını gösterir.

QMP kâhini süreç satırındaki blok sayısını fiziksel ayırıcının boş
çerçeve farkıyla karşılaştırdı ve yoğun sürecin CPU payını doğruladı.
3.594 çerçevenin tamamı her iki derleyicide de süreç sonlandırılınca
geri verildi. İptal sırasında çerçeve sayısı değişmedi. Eski masaüstü
ELF'iyle mutasyon, blok sütununu doğrulayan piksel denetiminde kırmızı
verdi. Günlükler `build/dalga49/gorev-{taban,d49,mutasyon}.log` altında.

[Görev yöneticisi](dalga49_ekranlar/07_gorev.png)

## 8. Mevcut çöp kutusu

`_dalga43-cop` iki derleyicide dosya ve alt dizinin özgün konumuna
alınmasını, onaylı boşaltmayı ve dolu diskte kaynağın korunmasını
sınadı. Konak FAT içeriğini kontrol etti. F7 ile çöp listesinin
açılmasını devre dışı bırakan mutasyon iki derleyicide de piksel
kâhininde kırmızı verdi. Bu bölüm mevcut uygulamanın davranışını
ölçtü. Kayıtlar `build/dalga49/cop-d49.log` ve
`build/dalga49/cop-mutasyon.log` altında.

[Çöp kutusu](dalga49_ekranlar/08_cop.png)

## 9. ZIP ve TAR arşiv penceresi

Dosyalar, ZIP ve sıkıştırılmamış USTAR arşivlerini arşiv yöneticisinde
açar. Oklarla seçilen üye arşivin bulunduğu dizine çıkarılır.
Arşiv adları doğrulanır ve mevcut hedefler korunur. ZIP çözme ve CRC
denetimi kabuk ile arşiv yöneticisinin ortak sürücüsündedir.

`dalga49-arsiv` iki derleyicide Python `zipfile` ve `tarfile`
ile hazırlanmış imajları açtı. ZIP'te seçilmeyen üye çıkarılmadı.
Çıkarılan ZIP ve TAR üyeleri konakta bayt bayt eşleşti. Bozuk ZIP ve
mevcut hedef için hata pikselleri doğrulandı. Eski masaüstüyle mutasyon
arşiv başlığı kâhininde kırmızı verdi. Mevcut kabuk arşiv ve ZIP
kapıları da iki derleyicide yeşil. Kayıtlar `build/dalga49/arsiv-*`
altında.

[Arşiv yöneticisi](dalga49_ekranlar/09_arsiv.png)

## 10. Dosyalardan Türkçe içerik araması

Dosyalar'da Ctrl+F açık dizinde aramayı başlatır. İçerik kâhini,
UTF-8 kod noktası iki disk okumasına bölünen `İSTANBUL` örneğini
buldu. Aynı dizindeki noktasız `ISTANBUL` örneği eşleşmeye girmedi.
UTF-8 baytlarını dışlayan mutasyon iki derleyicide de kırmızı verdi.

385 dosyalı dizinde, sorgu gönderiminden sonuç satırının QMP ile
okunmasına kadar ad araması 0,850 ve 0,856 sn sürdü. Mevcut ad,
içerik, boş sonuç ve sonuçtan açma kâhini de iki derleyicide geçti.
Günlükler `build/dalga49/arama*.log` altında.

[Dosya arama](dalga49_ekranlar/10_arama.png)

## Ara tam takım 2

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
yeniden geçti (31 dk 34 sn, çıkış 0). İlk koşuda beş
kapı aynı süreç listesi ABI uyuşmazlığını bildirdi. Ayrıntılı biçim
iki argümanlı sistem çağrısının kapasite alanına taşındı. İlk tekrar,
uygulamadaki kapasite ifadesinin türünü reddetti. İfade düzeltildikten
sonra ABI denetimi ve iki derleyicinin masaüstü derlemesi geçti.
Sonraki ölçümde işlevsel kapılar geçti ve dört süre uyarısı görüldü.
Taslak deneylerinden kalan iki geçici dizin denetimi kırmızıya çevirdi. Deneyler
bitirildikten sonra tam takım ayrı CPU kümesinde tekrar koşuldu.
Son tam takım zaman çizelgesi `build/dalga49/ara-2-yalin-zaman.tsv`.

## 11. Birleşik Ayarlar

F12, kurulu x86 masaüstünde yetkili kullanıcıya açılış ESP'sindeki
`AYAR.TXT` ayarlarını gösterir. NTP, ağ günlüğü ve sürücü kara
listesi satırları diğer kayıtları koruyarak ESP günlüğüyle yazılır.
Geçersiz değer reddedildi ve ham dosya aynı kaldı. NTP değişikliği
yeniden açılışta etkinleşti. `dalga49-ayarlar` senaryosu iki
derleyiciyle geçti. Önceki masaüstü iki derleyicide F12 görüntü
denetimini geçemedi. Ekran örneği `11_ayarlar.png`.

## 12. Yerel oturum

Grafik ekranda hesap adı ve gizli parola girişi var olan tuzlu özet
doğrulamasına bağlandı. Yanlış parola yarım saniye bekledi. Parola
seri çıktıda ve veri bölümünde bulunmadı. Super+L, parola ile açılan
kilidi etkinleştirdi. `dalga49-giris` senaryosu iki derleyiciyle
geçti. Önceki çekirdek her iki görsel kapıda oturum panelini
gösteremedi. Ekran örneği `12_giris.png`.

## 13. ARM64 paritesi

VirtIO FAT32 veri yazımı, ana BPB ve varsa yedeğinde kirli durumu
kalıcılaştırır. Kirli bölüm bir sonraki bağlamada ortak FAT denetimini
çalıştırır. KVM QEMU'da her derleyiciyle 25 FAT32 ve 25 ext2 kesintisi
koşuldu. Her derleyicide FAT32 denemelerinin 24'ü açılışta onarıldı.
Bir ayna ayrışmasında salt okunur bağlama imajı bayt düzeyinde korudu.
Kesinti deneylerinde dosyalar eski veya yeni tam içerikle okundu.
Ext2'nin bağımsız `e2fsck` denetimi kopya üzerinde yapıldı.
Pozitif açılış üç yetim kümeyi geri aldı, çapraz zincir salt okunur
kaldı ve yedeksiz BPB ile temiz yazım geçti. Eski ARM çekirdeği
yetim küme onarım kâhininde reddedildi.

## 14. Kılavuz

`codex49_kullanim.md` yük taramasının komut ve kayıtlarını, kurulu
QEMU konuğunda yerel oturum ve kilidi, çöpü, arşivleri, Görev
Yöneticisi'ni ve Ayarlar'ı aynı kullanım sırasına bağlıyor.

## Ek 1. On dakikalık bellek grafiği

Görev Yöneticisi'nde F2 ile bellek grafiği 60 saniye ve 10 dakika
arasında değişir. Uzun pencerede 60 örnek ve 10 saniye aralık
kullanılır. Sentetik sayaç testi örnek aralığını ve halka
devrini doğruladı. İki derleyicide QMP görünüm değişimini ve
süreç kaynaklarının iadesini gözledi. Eski arayüz 10 dakika
görüntü denetiminde kırmızı verdi. Örnek `18_bellek.png`.

## Ek 2. Çöp kutusunda RTC temizliği

Çöp kutusu açıldığında RTC kaydı 30 günden eski olan öğeler
temizleniyor. İki derleyicideki QMP senaryosu 31 günlük kaydın
silindiğini, 29 günlük, gelecekteki, bozuk ve tarihsiz kayıtların
kaldığını bağımsız FAT okuyucuyla doğruladı. Eski uygulamada 31
günlük kayıt kaldığı için mutasyon reddedildi. Örnek `19_cop_yas.png`.

## Ek 3. ZIP oluşturma

Dosyalar'da F11 seçili dosyayı ZIP'e kaydedip yeni arşivi açar.
Deflate daha küçük çıktı verdiğinde kullanılır, diğer dosyalar
Store olarak yazılır. Python `zipfile` iki yöntemin CRC ve dosya
baytlarını iki derleyicide doğruladı. Aynı adlı hedef korundu
ve 64 KiB üzeri kaynak reddedildi. Eski uygulama F11 ile arşivi
açmadığı için mutasyon reddedildi. Örnek `20_zip_yaz.png`.

## 15. Açılış süresi

Açılışta doğrulanan önceki ESP günlüğü ilk günlük güncellemesinde
yeniden kullanılıyor. Temiz kapanışta FAT zincir taraması yapılmıyor.
QEMU deneyi, aynı kaynakla hazırlanmış denetimli ve denetimsiz
çekirdekleri dönüşümlü sırada başlattı. Kirli açılışta yalnız
denetimli konuk onarım işareti verdi. Konuk çekirdek girişinden
ilk kabuk istemine kadar geçen süre karşılaştırıldı. Konak
başlatma süreleri de CSV'lerde yer alıyor.

| Derleyici | Çift | Temiz medyan fark | Kirli medyan fark |
| --- | ---: | ---: | ---: |
| kemgu | 12 | +0.062% | +246.0 ms |
| codegen | 9 | -0.508% | +272.0 ms |

Eşzamanlı derleme ve QEMU yükü sırasında C denemelerinde temiz
açılışın varyansı yüksekti. C için son ölçüm, tam takım ve diğer
taslak kapıları çalışmazken 12 çiftle tekrarlandı.

## Ara tam takım 3

Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
32 dk 25 sn sürdü ve çıkış kodu 0 oldu. Açılış önbelleği,
ARM64 FAT denetimi ve ek masaüstü özellikleri aynı kaynak ağacındaydı.
Zaman çizelgesi `build/dalga49/ara-3-zaman.tsv`.

## 16. Dalga 48 açık bulguları

USB klavyeli e1000 HTTP kapısı üç yüklü C/self turda tekrar geçti.
HDA'nın varsayılan zamanlayıcı kipinde bir C koşusunda PCM kaybı
ile DAC taşması aynı alarmda görüldü. Üç tekrar ve arka uç geri
çağrısı karşılaştırması C49-005 ve C49-006'da kayıtlı.

## 17. Teslim doğrulaması

Son yürütülebilir kaynaklarla Spark'ta iki ardışık
`make -k -j10 --output-sync=target test_tumu_olcum` geçti.
Nihai ilk tam takım 31 dk 56 sn, ikinci tam takım
31 dk 29 sn sürdü. Arada test veya çekirdek kaynağı
değişmedi. İkinci koşumun zaman çizelgesi
`build/dalga49/son-takim-zaman.tsv`. Sürücü lint kapısı geçti.

Genel yük taraması 171 kapı seçiyor. Yayımlanan ölçüm CSV'sinde
üç kapının on turu, ARM64 SMP'nin iki ilk turu var. Kalan kapıların
on turluk yük sonuçları tamamlanmadı. ARM64 SMP ve ARM ağ yalıtımı
için elde edilen kök tanıları bulgular dosyasında yer alıyor.
