# Dalga 105 bulguları

## A — Masaüstü ve betikler

Betik planı, sözcükler, değişken genişletme, işlev tablosu, koşul ve döngü ilerletme
`test/ornekler/kem_os_betik.kem` içinde. ARM64 ve x86_64 kabukları ile ELF terminali
aynı planı ve `kb_betik_ilerle` işlevini kullanır. Terminal, kendi ELF'ini
`--betik` ile ayrı bir süreçte başlatır. Bu seçimde çocuğun PID'si, boruları,
çıkış durumu ve sonlandırılması zaten görev yöneticisinin izlediği ABI'ye aittir.
Çekirdekte ayrıca yorumlayıcı hizmeti ya da yeni sistem çağrısı gerekmez.

`calistir_betik105` hem mutlak hem geçerli dizine göre yolu sınar. Sondaki
`&` aynı pencerede komut satırını serbest bırakır. Pencere başına bir çocuk
sınırı korunur. Ayrı terminallerin aynı anda yürüttüğü işler ayrı PID alır.
G/Ç bağdaştırıcısı `echo`, `yaz`, `cat`, `ayarla`, `kosul`, işlev içinde
`yerel` ve `don` destekler. Bilinmeyen komut 127 döner. Çekirdeğe özgü
yönetim komutları bu kümede yoktur. Betik boyutu en çok 65.536 bayttır.

`fa405678` ile `runtime/mimari/arm64/kem_vfs_hw.kem` dosyasından 1.717 satır
silindi, 9 satır eklendi. Bu adımda 6.754 satırdan 5.046 satıra inildi.
Kabuk ve çok işlemcili yürütme işleriyle son uzunluk 5.060 satır.
RAMFB, çizim ve giriş aygıtları kaldı. Uygulama işleyicileri üretim
çekirdeğinde yok. Masaüstü için FAT'ta `masaustu.elf` gerekir.

Önceki dalgaların özel sayaç, piksel ve bozulma karşılaştırmaları için
`tests/qemu/ramfb_eski.kem.in` içinde 1.711 satırlık tarihsel deney girdisi
korundu. `ramfb_eski.py` bu girdiyi yalnız geçici deney çekirdeğine ekler.
Bu eski deneylerin sonucu ELF eşliği sayılmaz. Üretim imajındaki terminal,
dosya, pencere ve ekran senaryoları `oturum104.py`, klavye ve izleyici
`masa103.py`, iki açılışta ayarlar `masa104.py`, arka plan işi ve
durdurma `betik105.py` ile sınanır. `masa102.py` artık bunları EL0
üzerinden çağırır. Eski iş numarası yerine gerçek PID ve eski ekran
koordinatları yerine ELF pencerelerinin hücreleri okunur.

`program103_iki_mimari` veri bölümünde arayıp bulduğu `merhaba` için
`argv[0]` değerini iki mimaride de `/ev/bin/merhaba.elf` bekler.
Bu yol bir çocuk süreç tarafından yeniden açılabilir.

## B — TCP ve SFTP

İki mimari 32 kayıtlı aynı tabloyu, port aramayı, gelen akışı eşlemeyi
ve kuyruk sınırını kullanır. Aygıta özgü paket taşıma ve tampon yerleşimi
ayrıdır. `calistir_ag105` dört dinleyici ve 16 eşzamanlı bağlantıyla
20 kayıt görür. Aynı dinleyiciye beş yeni bağlantıdan dördünü ekler.
Bir istemci gönderimini yarıda kapatır. Öteki 15 akışta ikinci bayt da
bire bir dönmelidir. Çocuklar çıkınca portlar yeniden bağlanır ve son
süreçten sonra açık kayıt sayısı sıfıra iner.

x86_64'te kullanıcıya açık bağlantı listesi ilk 16 soketi 32–47'de,
çekirdeğin UDP ve TCP dinleyicilerini 48 ve 49'da göstermeyi sürdürür.
Ek 16 kayıt 50–65 arasındadır. İlk genişletmede UDP yankı kaydının
görünmediğini `calistir_bm_x86_ag_arac` yakaladı. `calistir_ag105`
iki mimaride de yirmi dolu kayıt varken beşinci bir dinleyici açar.
Listenin ikinci yarısında tek bir eşleşme bekler, ardından bu dinleyiciyi
kapatır ve kalan dört dinleyicinin kuyruklarını sınar.

`calistir_sftp105` iki QEMU konuğu ile Dalga 37'nin değişmeyen
`dalga37_sftp_qemu.aktar` ve `sunucu` yordamlarını çalıştırır.
x86_64 konuğundaki `ssh.elf` dosyayı gönderir. ARM64'te `sftp105.elf`
iki sabit test portunda bağlantıları kabul eder, şifreli akışı taşır ve
oturum başına açılan iki tanıtıcıyı kapatır. Uçlar yalnız 127.0.0.1'e
bağlı QEMU yönlendirmeleridir. İlk aktarım ısınmadır. Sonraki 20 dosyanın
her biri 4.355 bayt ve konaktaki kaynakla bire bir aynıdır.

**B5 sınırı.** Depodaki x86 senaryosunda SSH/SFTP sunucusu konaktaki
Paramiko'dur. ARM64 konuğunda da SSH protokolünü sonlandıran yerel bir
sunucu yoktur. Bu nedenle ölçülen bölüm ARM64 sunucu taşımasıdır.
`runtime/kullanici/ortak/kem_ssh_ulasim.kem` içindeki `ssh_ac` istemci
işlevidir. `runtime/kullanici/arm64/kem_rastgele.kem` sıfır kaynak
bildirince bu işlev bağlantıdan önce hata döndürür. Kimlik, anahtar,
rastgelelik veya güven denetimi değiştirilmedi. Son iki konuklu koşuda ARM64 taşıma süreci
20 örneğin tamamında 69.792 bayt kullandı. Eğim 0 bayt/oturumdur.
Çekirdek eğimi −394,78 bayt/oturum, standart hata 553,05 bayt/oturumdur.
Sıfır kabul aralığındadır. Tek konuklu `--yerel` tanısında da taşıma
sürecinin eğimi sıfırdır. Çekirdek anlık değerleri değişebilmektedir.

## C — Süreç ve sahiplik

`runtime/kem_gorev_cekirdek.kem` içinde `kg_yuva_ayir` ve
`kg_yuva_birak` yer ayırmayı ve iadeyi ortaklaştırır. İkinci taşıma
`kg_kuyruktan_al` ile hazır bitini siler, imleci ilerletir, durumu ve
sahibi kaydeder. Her iki taşıma sonrasında iki mimarinin süreç kapıları koşuldu.

ARM64'te uygun işler `kg_hazir_sec` ile seçilir. Hedef işlemci
`(pid-1) % işlemci_sayısı` ile belirlenir. İşçi dilimleri bitmeden
açılış işlemcisi sayfa hatası veya G/Ç hizmetini yürütmez.
`calistir_arm_smp105` yalnız planlanan hedefe bakmaz. İstisnanın alındığı
işlemciyi, sekiz ASID'yi, FD kayıtlarını ve fiziksel sahiplik tablosunu okur.
25 turda sekizer iş, her turda 8 → 0 veri tanıtıcısı ve 3.584 boş çerçeve.
Yayın kapsamı daraltılan TLB komutu bozuk ikili açılmadan yakalanır.

## D — Ölçüm yöntemi

`make -j1 calistir_omur105` iki mimariyi sırayla ikişer saat,
`make -j1 calistir_omur105_8s` sekizer saat çalıştırır. İkisi de
on dakika sınırı nedeniyle dayanıklılık sınıfındadır. Bu dalgada her
mimarinin Python komutu ayrı başlatıldı. Girdi varsayılan olarak QMP'dir.
x86_64 için `D105_GIRDI=seri`, giriş ve ilk açılıştan sonra yöneticiye
ait `masa kayit` protokolünü kullanır. QMP bellek ve piksel gözlemini
sürdürür. Fiziksel donanım ve dış ağ kullanılmadı.

Isınmadan sonra monoton konak saatiyle dakika başına bir örnek alınır.
Canlı yığın, ayrılmış alandan serbest bloklar çıkarılarak ölçülür.
Çerçeveler ve standart akışlar dışındaki FD sayıları her örnekte ilk
değere eşit olmalıdır. İlk 60 dakika dışarıda bırakıldıktan sonra
`tools/yuk/kabul_egilim.py` içindeki Newey–West standart hatası kullanılır.
Mutlak eğim dört standart hatayı aşarsa kapı düşer. Saatlik gecikmelerin
birimi milisaniyedir. Yüzde 99 değeri sıralı dizide üst sıraya yuvarlanır.
Kısa deneme yalnız işlevi doğrular.

### 25–26 Aralık, iki saatlik QMP sonuçları

| Mimari | Saat | Tur | Çekirdek (bayt) | Kullanıcı (bayt) | Boş çerçeve | Veri FD | Ortanca (ms) | %99 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ARM64 | 1 | 241 | 3389200 | 2051616 | 2664 | 0 | 61,82 | 129,88 |
| ARM64 | 2 | 240 | 3389248 | 2051616 | 2664 | 0 | 60,69 | 105,98 |
| x86_64 | 1 | 241 | 2137552 | 3362336 | 37084 | 0 | 472,67 | 786,70 |
| x86_64 | 2 | 240 | 2137552 | 3362336 | 37084 | 0 | 460,02 | 661,41 |

İki mimaride de 120 dakikalık örnek dizisi tam. Başlangıçta kullanıcı
yığını ARM64'te 1.986.032, x86_64'te 3.296.752 bayttı. İlk saatin
sonundaki kilit işleminden sonraki değerler ikinci saat boyunca sabit.
Son 60 örnekte ARM64 çekirdek eğimi −10,42 bayt/sn, standart hata
6,04 bayt/sn, kabul sınırı ±24,15 bayt/sn. x86_64 çekirdek eğimi ve
iki mimarinin kullanıcı, boş çerçeve ve açık veri FD eğimleri sıfır.
Her konuk tek açılışta 481 ölçüm turunu tamamladı. Kapandıktan sonra
FAT ve indirilen dosya doğrulandı. İki saatlik sonuç sekiz saatlik H6
kabulü için yeterli değildir.

## E — Kurulum ve sürüm notları

Kurulumun ARM64 FAT bölümüne ELF ve ekran ayarı eklendi. Kılavuz deneyi
ilk pencerenin gerçek hücrelerini ve kabuğa dönünce boş çerçeveleri kontrol
eder. `calistir_surum105` başlık ile dosya adını, sürüm biçimini, dört
bölümü ve her maddenin sonunda belirtilen make tarifini doğrular.
Sürüm biçimi taslak önerisidir.

## Derleyici ve ayırıcı

Doğrulanmış bir derleyici ya da ayırıcı kusuru bulunmadı. EL1 hizalama
istisnası satıriçi çağrının geri dönüş adresini saklamamasından kaynaklandı.
C105 numarası ayrılmadı.

## 1.0 sonrası

Bu dalgada ek kapsam açılmadı.
