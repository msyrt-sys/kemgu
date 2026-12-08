# Dalga 24 bulguları

Bölüm 4-7 ve 11 Claude'a devredildi

## Başlangıç

Çalışma dalı `codex/dalga24`, görev commit'i `6fd7d8c3` ve çalışma tabanı
`d25a9296`. Taban, Dalga 23 entegrasyonunu ve D-926'yı içeriyor. Konak
`aarch64` ve 20 işlemcili. x86 konukları TCG, ARM konukları KVM kullanabilir.
Normal kullanıcıyla yalıtılmış ağ alanında yalnızca loopback arayüzü açıkken
KVM başlatması doğrulandı.

Kökte `bootstrap`, `test-drivers` ve `lint` hedefleri bulunmuyor.
`make -j10 build/kemgu build/codegen` ile iki derleyici hazırlandı.
`make -f tests/drivers/Makefile.drivers drivers_test` iki mevcut sürücü
testini geçti. `calistir_chatgpt_kopru` 174 testte C/self-host
karşılaştırmasını geçti. Kapı kayıt, bütçe ve seçici denetimleri de geçti.

Yerel `origin/main` referansı `3e469e7c` iken görev commit'inin farkı
121 yol içeriyordu. `AGENTS.md` sürücü izin listesinin dışında kalan
87 yol tabandan geliyor. Bunlar arasında `src/tip_kontrol.c`,
`selfhost/codegen.kem` ve `stdlib/regex.kem` var.

## Bölüm 1 — TCP yeniden iletim sayısı

`calistir_bm_x86_tcp_kayip` pcap'i S5 ile QEMU süreci kapandıktan sonra
okuyor. Etkin daldaki kapı konuk ve pcap sayılarını yan yana yazıyor.
Kayıt sayacı, yük taşıyan paketlerin yalnızca birebir başlangıç sıra
numaralarını karşılaştırıyor. Konuk, SYN ve FIN tekrarlarını da sayıyor.
Bir ACK pencere içindeki verinin bir bölümüne geldiğinde yeniden iletim
önceki bir paketin başlangıcı yerine o paketin içinden başlayabiliyor.

| Yük turu | Derleyici | Konuk | Eski pcap | Yeni pcap | Kayıt |
|---:|---|---:|---:|---:|---|
| 4 | C | 132 | 130 | 132 | `nic.MzMKFI.pcap` |
| 4 | self-host | 137 | 136 | 137 | `nic.yljpQw.pcap` |
| 5 | C | 133 | 132 | 133 | `nic.0oMitr.pcap` |
| 8 | C | 133 | 132 | 133 | `nic.VXni1s.pcap` |
| 10 | C | 131 | 130 | 131 | `nic.QucyRt.pcap` |
| 10 | self-host | 131 | 130 | 131 | `nic.9cDsBZ.pcap` |

18 CPU işçisi altında 10 çift koşum 147,78–166,79 sn sürdü.
Mevcut kapı 10/10 rc=0 verdi. 20 derleyici kaydının 6'sında eski
pcap sayacı konuk sayacının gerisinde kaldı. Aynı 20 pcap yeni
sayımla konuk sayacıyla tam eşleşti.

Yeni kapının aynı yükle yaptığı 10 bağımsız çift koşum
149,82–168,97 sn sürdü. 20/20 doğrulama geçti ve atlama olmadı.
Beşinci turun C kaydında eski sayaç 135, konuk 136, yeni sayaç
135 veri ve 1 FIN olmak üzere 136 verdi.

`nic.MzMKFI.pcap` kaydında 49152 portundaki 193 ve 194 numaralı
çerçeveler aynı FIN'i taşıyor. 49153 portunda 1589 numaralı ACK
göreli 981486 sıra numarasını onaylıyor. Ardından 1590 numaralı çerçevenin
`[981486, 982946)` sıra aralığı, 1583 ve 1584 numaralı iki eski çerçevenin
aralıklarına yayılıyor. Aynı kayıt başlangıcı ölçütü ikincisini de
kaçırıyordu. İkinci turun self-host kaydında iki yeni çerçeve ters sırada
kaydedildi ve aralıkları çakışmadığı için ikisi de yeni veri olarak sayıldı.
Tablodaki kalan beş farkın her biri bir FIN tekrarından geliyor.

Kontrollü yerel eş, ikinci bağlantının ilk FIN'ini bir kez alıp onaylamadı.
Her iki derleyicide konuk **5**, eski pcap **4**, yeni pcap **5**
yeniden iletim saydı. Kayda geçen çerçeveler dört veri ve bir FIN tekrarını
gösterdi. Ayrı kopyada FIN sayımını kaldıran değişiklik her iki kayıtta
rc=1 verdi. Yalnız birebir sıra başlangıcını sayan değişiklik
`nic.MzMKFI.pcap` kaydında `konuk=132 pcap=131` ile rc=1 verdi.
Son FIN'i kayıttan çıkaran negatif deneme `TCP FIN kayıtta yok`
tanısı verdi. Değişiklikler ölçüm aracı kopyalarına uygulandı.

Tam 4 MiB aktarım için ek kapı
`make -f tests/drivers/Makefile.drivers calistir_tcp_kayip_pcap`.
Mevcut SHA-256, kaynak kullanımı ve S5 denetimlerini çalıştırır.
Kapanmış kayıttaki SYN, veri ve FIN tekrarlarını konuk sayacıyla
eşitlik üzerinden sınar. Kapı ayrı sürücü Makefile'ında bulunuyor.
Ham günlükler ve pcap'ler `build/dalga24/` altında.

## Bölüm 2 — QEMU yük taraması

Dalga 23'ün dört tarama grubuna DNS, HTTP, FAT32 günlük ve büyük
disk, FAT32 uzun ad, GOP, iş denetimi, metin araçları ve ARM kabuk
paritesi kâhinleri eklendi. IPv4 sınırı ve açık USB dosyası
senaryolarını önceki kapılar zaten çalıştırıyor. Plan 31 genel
kapıdan 93 karar ve C/self-host açılışlarından 6 karar içeriyor.
Tarama 18 CPU işçisi ve yalnız loopback arayüzü bulunan ağ alanında
koştu. Ham günlükler `build/dalga24/bolum02/` altında.

İlk tarama diskte üç kez rc=124 verdi. Ölçüm tablosundaki disk
tarif bütçesi 246 sn. Tek başına `make calistir_bm_x86_disk`
262 sn bütçeli `calistir_bm_x86_ramdisk` tarifini de çağırıyor.
Eski dış sınır 296 sn'de bütün çağrıyı durdurdu. Yeni araç
Make'in bağımlılık ağacındaki tarif bütçelerini birer kez toplayıp
aynı %20 payla 610 sn hesaplıyor. İç QEMU süreleri ve kabul
koşulları aynı. Yalnız disk tarifini hesaba katan kopya 296 sn
hesapladı ve bütçe denemesi rc=1 verdi. Bağımlılığı olmayan UDP
kapısının dış sınırı iki durumda da 173 sn.

`calistir_arm_zaman_orani`, `calistir_arm_smp_saglamlik` ve
`calistir_kem_os_arm_ag` aynı çekirdek hedefini çağırıyor.
Genişletilmiş planda tek grupta sıraya giriyorlar. DNS kapısını
seçim listesinden çıkaran kopya `--kapi calistir_bm_x86_ag_udp --plan`
çağrısını rc=2 ile reddetti. Asıl plan rc=0 verdi.
ARM ağ kapısını ayrı gruba alan kopya da Make bağımlılığına göre
yapılan grup denetiminde rc=1 verdi.

İlk tarama 35 dk 55 sn sürdü. 99 kararın 96'sı yeşil,
üçü disk dış süre kesimi. ARM kapılarında görülen 45 atlama
satırının tamamı 1 GiB ve altı konuklara ait üst bellek
alt denetiminden geldi. ARM kabuk paritesi C ve self-host ile
KVM üzerinde üçer kez çalıştı. Açılış yük ölçümleri C ve self-host
için üçer kez geçti.

Düzeltilen dış sınırla ilk kesintisiz yük ölçümü 527,60 sn ve rc=0.
Her iki çekirdek de 21 güç kesintisini, FAT32 bütünlüğünü ve
büyük dosya SHA-256 denetimlerini geçti. Sonraki 475,05 sn
koşumu rc=0 verdi. Bu koşum sırasında ilk tarama açılış
ölçümlerine geçti ve CPU işçilerini yeniledi.

İki ayrık tekrar, aynı 18 CPU işçisiyle 458,04 ve 455,04 sn'de
rc=0 verdi. Üç kesintisiz yük kaydının her birinde iki güç
kesintisi sonuç satırı ve altı büyük disk SHA-256 sonucu var.
Bu üç geçerli disk tekrarıyla planlanan 99 kararın tamamı
doğrulandı. Tarama ve tekrarlar yaklaşık 51 dk sürdü.

`python3 tests/drivers/dalga24_yuk.py build/dalga24/tarama --plan`
kapıları ve bütçeyi hesaplar. Aynı komut `--plan` olmadan QEMU
taramasını başlatır. Bu dalgada komut normal kullanıcı ağ
alanında, loopback açık ve varsayılan rota bulunmadan çalıştı.

## Bölüm 3 — Tam takım süresi

| Tur | Taban (sn) | Ayrık düzen (sn) | Kapı | Atlama satırı |
|---:|---:|---:|---:|---:|
| 1 | 1164,28 | 970,74 | 240 | 18 |
| 2 | 1139,73 | 973,32 | 240 | 18 |
| 3 | 1141,78 | 978,49 | 240 | 18 |

Altı koşum rc=0 verdi. Ölçülen 240 kapının 529 tarif kaydı,
kapı adı, çıkış kodu ve tekrar sayısı üzerinden birebir eşit.
Altı koşumun sonunda geçici çalışma dizini sayısı sıfır.
Medyan 19:01,78'den 16:13,32'ye indi. **16 dakika hedefi
13,32 sn farkla açık.**

Disk tarifi tabanda 930,30–953,50. saniyelerde başladı.
`X86_UZUN_KAPILAR` sırasının tek başına değiştirildiği pilot
1114,52 sn ve rc=0 verdi. RAM disk pilotta erken bitti, disk
tarifi 926,05. saniyede başladı.

Ayrık düzende disk ve RAM disk kapıları bir Make kolunda,
diğer 249 kayıtlı kapı ikinci kolda aynı iş sunucusuyla
çalışır. Disk tarifi üç koşumda 99,08–100,08. saniyelerde
başladı. Make kapsam denetimi iki kolun kesişiminde kapı
bulmadı ve birleşimi orijinal 251 kayıtlı kapıyla eşleşti.
Öncelik dosyasına fazladan hedef eklenen kopya, erişilen
hedef kümesi denetimini rc=1 ile düşürdü.

64 MiB okuma testi hizalı 16 KiB tamponları mevcut
`sis_alan` yordamıyla sekizer bayt karşılaştırıyor.
Bağımsız QEMU denemesinde self-host okuma süreleri toplamı
34,41 sn'den 11,43 sn'ye, C 8,60 sn'den 7,35 sn'ye indi.
İki derleyicide üçer disk SHA-256 ve `fsck.fat` doğrulaması
aynı sonucu verdi. Okunan son baytı değiştiren kopya iki
derleyicide de konuk çıkış kodu 16 ve kâhin rc=1 ile yakalandı.
ASCII çözümleme adayı ayrı konak deneyinde ölçüldü. Tam takım
süresi üzerindeki etkisi ölçülmediği için çalışma ağacına alınmadı.

Ayrık ölçüm komutu, repo kökünden:

```sh
MAKEFILES="$PWD/tests/drivers/Makefile.oncelik" \
  make -k -j10 --output-sync=target -f tests/drivers/Makefile.takim dalga24_takim_olcum
```

Tam takım günlükleri `build/dalga24/bolum03/taban` ve
`build/dalga24/bolum03/ayrik` altında.

## Bölüm 8 — Eşzamanlı TCP

`calistir_tcp_coklu`, sekiz ayrı kullanıcı sürecini gerçek x86 QEMU
kabuğunda başlatıyor. Her eş 8193 bayt gönderiyor ve 8193 bayt alıyor.
Yükler kimliğe göre değişiyor. Konak yanıtları iki turda gönderiyor.
İlk turdan önce QMP sekiz etkin yuva ölçtü. Dokuzuncu süreç bu noktada
`surec tablosu dolu` döndürdü. Sekiz iş `bekle` ile toplandıktan sonra
dokuzuncu akış başarıyla tamamlandı. İki TCP yuva ve çerçeve iadesi
denetimiyle birlikte pcap'te dokuz farklı SYN ve iki yönde FIN görüldü.

İlk denemede arka plan yönlendirmesi kabuk tarafından reddedildi.
İkinci denemede `bekle` olmadan biten işlerin süreç tablosunda kaldığı
görüldü. Üçüncü deneme C ve self-host ile geçti. Dokuzuncu yanıtın son
baytı değiştirilen kopya iki derleyicide de konuk çıkış kodu 6 ve
kâhin rc=1 verdi. ChatGPT köprüsünde kart + 173 test geçti.

## Bölüm 9 — DHCP kirası ve bağlantı dönüşü

`calistir_dhcp_kira` her iki derleyicide geçti. Loopback üzerindeki
Python eşi ilk adres için 8 sn kira verdi. Aynı adresin T1
yenilemesini tekil DHCPREQUEST ve 12 sn'lik ACK ile doğruladı.
QMP bağlantıyı kapattı, konuk adresi bıraktı. Bağlantı yeniden
açıldığında konuk 192.0.2.33 adresini yeni DISCOVER ile aldı.
Kapanmış pcap üç ayrı işlem kimliği ve üç ACK gösterdi.
T1 ACK'sini göndermeyen eş iki derlemede de 7 sn sınırında rc=1 verdi.

## Bölüm 10 — Kalıcı HTTP/1.1

Mevcut `calistir_bm_x86_http` C ve self-host ile geçti. `indir` iki
isteği aynı TCP kaynak portundan tamamladı. Yanıt başlığı ve gövdesi
kesilen iki senaryo her iki derlemede de -110 verdi. FAT32 ve SHA-256
doğrulamaları da geçti.

Yeni `calistir_http_kalici`, `sunucu http` üzerinde iki yanıtın aynı
soketten HTTP/1.1 ile geldiğini ve boşta kalınca 3001 konuk tikinde
FIN görüldüğünü ölçtü. Ardından yeni bir istekte açık `Connection: close`
kapanışı geçti. QEMU pcap'te yalnız iki TCP bağlantısı açıldı.
Zaman aşımını 1000 tike indiren üç değişiklik iki derlemede de
1000 tik, kâhin rc=1 verdi.

## Bölüm 12 — USB depolama

| Derleyici | Taban yaz/oku (sn) | Yeni yaz/oku (sn) | Yeni tekrar (sn) |
|---|---:|---:|---:|
| C | 1,253 / 0,935 | 0,214 / 0,152 | 0,234 / 0,153 |
| Self-host | 1,722 / 1,344 | 0,849 / 0,553 | 0,834 / 0,615 |

`calistir_usb_yuk` gerçek QEMU USB diskine 64 MiB yazar, sistemi
kapatıp tekrar açar ve dosyayı okur. QEMU BOT izi, her derlemede
yazma koşumunda 1037 ve okuma koşumunda 1034 adet 64 KiB komut
gösterdi. Sayıya dosya sistemi ve açılış trafiği dahildir.
İlk milisaniyede olay halkasını 125 µs aralıkla yoklayınca tabloda
görülen süreler düştü. Ardından önceki 1 ms aralık korunur.
Bekleme toplam sınırı 999 ms, BOT komut boyları ve doğrulamalar aynı.

Üç koşum çifti, `fsck.fat` ve SHA-256
`a711c42af236026fde48002ee62604b473e58e87d2cce521ce0ab937c212fc7f`
ile geçti. Hız sınırlı gerçek USB QEMU qtest kapısı ve iki sürücü
testi C/self-host ile geçti. Yazılan parçanın son baytını sıfırlayan
kopyada iki derleme de okurken konuk çıkış kodu 16 ve kâhin rc=1 verdi.

## Bölüm 13 — USB seri

QEMU 8.2.2 `usb-serial` aygıtı FTDI 0403:6001 bildiriyor.
`calistir_seri_qmp` C ve self-host ile gerçek aygıta Unix soketi
üzerinden iki gidiş-dönüş yaptı. UTF-8 baytları eşleşti ve veri
olmayan okuma zaman aşımı verdi. Tek PID karşılaştırması
değiştirilince iki derleme `USB seri aygiti yok` ile düştü.

CDC ACM denetim yolu Union ile veri uçlarını seçiyor, 115200 8N1
hat ayarını ve DTR/RTS'yi gönderiyor. Tanımlayıcı, yanlış Union
bağı ve yedi baytlık hat verisi iki derleyicide host testinde
sınandı. QEMU'nun FTDI aygıtı CDC ACM denetim isteklerini sunmuyor.
Canlı CDC ACM uçtan uca koşumu bu ortamda doğrulanamadı.

## Bölüm 14 — FAT32 bütünlük denetimi

`calistir_fsck_qmp`, 64 MiB FAT32 bölümlerinde üç sahipsiz küme,
çapraz zincir ve 513 bayt görünen tek kümeli dosyayı x86 QEMU
ve `fsck.fat -n` ile karşılaştırdı. Salt-okunur taramada disk
birebir aynı kaldı. `--onar`, yazma izni verilince sahipsiz
kümeleri iki FAT kopyasında boşalttı ve iki FSInfo sayacını
yeniledi. Son imaj temizdi ve özgün dosya baytları korundu.
Çapraz zincir veya boy farkında onarım planı kurulmaz.
Tek kümelik boy hatasını kabul eden değişiklik iki derleyicide
de rc=1 verdi.

## Bölüm 15 — Disk doluluğu ve kota

FAT taraması her küme için sektör önbelleğini aramak yerine
sektördeki girdileri birlikte dolaşıyor. İki derleyiciyle
`calistir_disk_dolu` geçti. 12 MiB açık FAT32 imajında son küme
yazıldı, sonraki yazı `HATA disk dolu` verdi, silmeden sonra
aynı kapasite yeniden kullanılabildi. Başlangıç ve bitişte
`fsck.fat -n` temizdi, iki FAT kopyası ve FSInfo uyuştu.
İki boş kümeli sabotajda beklenen doluluk sınırı oluşmadığı için
iki derleme de rc=1 verdi.

64 MiB imajda bir boş küme kalınca önceki kapı iki derlemede
`HATA sektor onbellegi siniri` verdi. Yalnız bütçe artırılınca
her eksik sektörde baştan tarama 15 sn komut süresini aştı.
Yazma planı şimdi tarama imlecini ve bulunan kümeleri saklıyor.
Bütçe FAT kopyalarının sektör sayısına göre yükseliyor ve 4096
sektörde sınırlanıyor. Son küme, ENOSPC ve silmeden sonra yazma,
C ve self-host ile geçti. `fsck.fat -n`, iki FAT kopyası,
FSInfo ve geri yazılan içeriği doğruladı. Eski 256 kayıt sınırı
bir noktada geri getirildi ve iki tur rc=1 verdi. Süreç kaynak
kotası Bölüm 6 işine ait.

## Bölüm 16 — Kabuk betikleri

`calistir_bm_x86_boru` iki derleyicide geçti. Yeni senaryolar, doğru
ve yanlış koşulu, iç içe `eğer/iken` bloklarını, iç betiğe argüman
aktarımını ve dönüşte üst argümanların korunmasını doğruladı.
Eksik `son` ilk satırın yan etkisinden önce reddedildi. Sonsuz
döngü 4096 adımda durdu. Önceki CRLF, `-e`, `$?` ve sekiz
yuvalama derinliği kontrolleri de geçti. Atlamada sıfır ve
sıfır dışını yer değiştiren tek değişiklik `akis.ks` için
C ve self-host QEMU'da rc=1 verdi.

## Bölüm 17 — Düzenleyici panosu ve tamponlar

Her belge kendi imlecini, görünümünü ve geri alma geçmişini tutuyor.
Ctrl+Q herhangi bir tampon kirliyse onay istiyor. Pano, satırın son
karakteriyle beraber varsa satır sonunu da kopyalıyor. x86'da Ctrl+C
ön plan sürecini sonlandırdığı için satır kopyalama Ctrl+Insert'e
bağlandı. ARM seri düzenleyicide Ctrl+C kullanılıyor.

`calistir_bm_x86_duzenle` C/self-host için onar QEMU turunu
geçti. QMP ekran görüntüsü, imleç, boş pano, UTF-8, Ctrl+O/T
ve geri alma/yineleme, bağımsız FAT okuyucusu da kaydedilen
dosyayı doğruladı. `calistir_kem_os_arm_ag` ARM KVM'de iki
derleyiciyle seri kısayolları ve aynı disk içeriğini doğruladı.
Kopyalanan aralığı bir noktada sıfır bayta indirince her iki x86
GOP turu ve her iki ARM seri turu rc=1 verdi.

## Bölüm 18 — Süreç durumu

`top`, zamanlayıcının her dilim dönüşünde tuttuğu TSC farkını
örnekleme penceresinde ölçüyor. Bellek, süreç için ayrılmış
fiziksel çerçevelerin bayt karşılığıdır ve sayfa tablolarını içerir.
`calistir_ps_qmp` tek vCPU'da çalışan süreç için C/self-host
%99 ve uyuyan süreç için %0 ölçtü. İki vCPU'da çalışan süreç
%96/%93, uyuyan yine %0 ölçüldü. QMP çerçeve haritasında her
iki süreç 14.721.024 bayt yer tuttu ve bitişte çerçeveler iade
edildi. `ps` durum, dilim ve kayıt iadesi karşılaştırmaları geçti.
Bellek hesabına tek bir 4096 baytlık sayfa ekleyen sabotaj
C ve self-host ile rc=1 verdi.

## Bölüm 19 — ARM kabuk envanteri

Dalga 23 Bölüm 4–10'un karşılığı, ARM KVM ve GICv3 ile C ve
self-host `calistir_kem_os_arm_ag` çıktılarından yeniden denetlendi.

| Özellik | ARM gözlemi | Kâhin |
|---|---|---|
| `<`, `>`, `>>` ve üç aşamalı boru | Çalışıyor | Seri çıktı, FAT kopyaları ve ESP'nin SHA-256 özeti |
| Betik, `-e`, ortam, `$?`, `/ev/.kabukrc` | Çalışıyor | Başlangıç çıktısı, hata sonrası çıkış kodu ve devam durumu |
| Betik koşulu, döngü ve argümanlar | x86'da vardı, ARM yürütücüsü satırlarla ilerliyordu | Bölüm 20 KVM kapısında aynı blok dili |
| `wc`, `head`, `tail`, `sort`, `uniq`, `grep`, `diff` | Çalışıyor | Türkçe UTF-8 girdide GNU araçları |
| `find`, `cp -r`, `rm -r`, `df`, `du` | Çalışıyor | Konuk çıktı dizisi ve bağımsız FAT ağacı |
| `duzenle` arama, satıra git, geri al, kaydet, çık | Çalışıyor | PL011 girdisi ve FAT dosyası |
| `duzenle` pano ve belge tamponları | Bölüm 17 ile çalışıyor | PL011 girdisi, geri alma ve UTF-8 dosyası |
| `duzenle` harf duyarlılığı, değiştir ve yinele | x86 arayüzünde vardı | Bölüm 20 KVM kapısında düzenleme ve FAT baytları |
| `&`, `isler`, `onplan`, `sonlandir` | Çalışıyor | Tamponlanmış çıktı, iptal kodu 130, işlem ortasında dosya durumu |
| Türkçe FAT32 uzun adlar | Çalışıyor | UTF-16 uzun dizin girdisi ve `fsck.fat -n` |

## Bölüm 20 — ARM betikleri ve düzenleyici

`calistir_kem_os_arm_ag` her iki derleyiciyle KVM/GICv3
konuğunda geçti. Ön planda iç içe bloklar, koşulun iki dalı,
argüman devri ve dönüşü, eksik blok ve 4096 adım sınırı
sınandı. Arka plan betiğine verilen argüman `onplan` ile
toplanan çıktıda doğrulandı. Seri düzenleyicide Ctrl+I/W/Y
ile harf duyarsız değiştirme ve yineleme yapıldı. Bağımsız
FAT okuyucusu `PANO.TXT` içindeki Türkçe UTF-8 baytlarını
ve `fsck.fat -n` bütünlüğü doğruladı.

Dalda tek bir koşul karşılaştırması ters çevrildiğinde
`AKIS.KS` C ve self-host ile yanlış dalı çalıştırdı ve
iki ARM kâhini rc=1 verdi. Kopya derleme ürünleri silindi.

## Bölüm 21 — Açılış süresi

PIT kanal 2'nin üç adet 10 ms TSC ölçümü, LAPIC'i ölçen
kanal 0'ın on kesmesi sırasında yapılıyor. İki kanalın
ölçüm sayıları, kalibrasyon aralığı ve USB bağlantı
beklemesi korundu. Yakın konak yükü için taban ve aday
görüntüleri her derleyicide beş kez dönüşümlü açıldı.

| Derleyici | Önce konak / konuk (ms) | Sonra konak / konuk (ms) |
|---|---:|---:|
| C | 542,8 / 426,2 | 516,1 / 402,7 |
| Self-host | 609,6 / 491,7 | 597,0 / 467,1 |

Açılış damgalarında self-host ACPI evresi yaklaşık 30 ms
erken bitti. Normal açılış kapısı iki medyanı da 650 ms
altında buldu. Kasıtlı 60 kesmeli denemede konak/konuk
medyanları C için 1075,3/939,2 ms, self-host için
1139,5/1008,3 ms oldu. APIC IRQ ve yönlendirme kapısı geçti.

## Ek 1 — IPv4 yolları

`rota ekle/sil/bak` tablosu ve en uzun önek seçimi x86
giden NTP, DNS, UDP, TCP ve ICMP yollarına bağlandı.
QEMU kâhini `lo` trafiğinin Ethernet'e çıkmadığını, aynı
hedefe /32 yoluyla 192.0.2.3 ve /24 yoluyla 192.0.2.1
üzerinden ARP ve ICMP gönderildiğini doğruladı. İki
derleyici de geçti. En kısa öneği seçen değişiklik
her ikisini de rc=1 ile düşürdü.

Uygulama `lo` ve mevcut tek etkin fiziksel arayüz
`eth0` üzerinde çalışıyor. Birden fazla fiziksel NIC'in
aynı anda kullandığı alım, ARP ve sürücü durumunun
ayrılması açık.

## Ek 2 — Dosya adı jokeri

x86 ve ARM kabukları son yol bileşeninde `*` açıyor. Kapılar
sıralama, gizli dosya, eşleşmesiz sözcüğü koruma, `cat` ve
borudaki veri akışını C ve self-host çekirdekleriyle doğruladı.
Ad eşleşmesini tersine çeviren sabotaj dört koşuda da düştü.

## Ek 3 — AltGr klavye tablosu

QMP PS/2 ve USB klavyelerde 49 fiziksel tuşu normal, Shift,
AltGr ve Shift+AltGr katmanlarında bağımsız Türkçe Q tablosuyla
karşılaştırdı. Her iki derleyicide 38 AltGr eşlemesi dahil
dört koşu geçti. Türk lirası işaretini avroya çeviren üretim
sabotajı bu dört koşunun tümünü düşürdü.
