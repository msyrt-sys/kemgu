# Dalga 42 ilerlemesi

## 1 — Çoklu pencere ve odak

- x86_64 QEMU/OVMF üzerinde `baslat masaustu terminal 16` üst üste binen on altı pencere açtı. Tıklama en öndeki hedefi yükseltti. Alt basılıyken Tab, geçiş başındaki sırada iki pencere ilerledi ve seçim şeridi Alt bırakılınca kayboldu.
- `make -f tests/drivers/Makefile.drivers dalga42-odak` C ve öz derleyicide yeşil. Kapı 17 pencerenin reddini, odak öncesi ve sonrası girdinin doğru terminale ulaşmasını, piksel düzeyinde pencere sırasını ve PSF geçiş şeridini doğruladı. İki derleyicinin 640×360 masaüstü pikselleri eşleşti.
- Alt+Tab seçim indeksini sıfıra sabitleyen mutasyon iki derleyicide de derlendi. Kâhin ilk Alt+Tab'da seçili öğede renk farkı buldu. Günlükler `build/dalga42/odak-ilk.log` ve `build/dalga42/mut1.log` altında.
- ChatGPT köprüsünün 227 testi ve kart denetimi geçti. Sürücü lint hedefi kılavuz, yardım ve konuk kılavuz diziniyle yeşil. [QEMU örneği](dalga42_ekranlar/01_odak.png)
- VARSAYIM: Terminal sayısı isteğe bağlı üçüncü argümandır. Varsayılan iki oturum için Dalga 41 kayıt biçimi kullanılır. Geçiş şeridi Alt basılıyken ekranın üstünde görünür.

## 2 — Pencere işlemleri

- Pencere sayısı açıkça verilen terminal oturumlarında dört kenar ve köşelerden boyutlandırma, ekrana kırpma, başlığı çift tıklayarak büyütme veya geri alma ve küçültme eklendi. Küçültülen pencere görev çubuğundan veya Alt+Tab ile geri açılabilir.
- `make -f tests/drivers/Makefile.drivers dalga42-islemler` C ve öz derleyicide yeşil. Kâhin asgari boyutu, ekran dışına sürüklemeyi, aralıklı iki tıklamanın büyütmemesini ve kapalı pencerenin geri açılmamasını da doğruladı. [QEMU örneği](dalga42_ekranlar/02_pencere.png)
- Fare saatini devre dışı bırakan mutasyon iki derleyicide de derlendi ve hızlı çift tıklama kâhininde ilk büyütme karesini veremedi. Günlükler `build/dalga42/bolum2-son.log` ve `build/dalga42/mut2-tik.log` altında. Pencere birim kapısı ve sürücü lint hedefi geçti.
- VARSAYIM: Çift tıklama penceresi 350 ms, başlık içi konum toleransı dört pikseldir. Açıkça sayı verilen oturumlar eski iki pencerelik kayıtla etkileşmez.

## 3 — Kirli dikdörtgenlerle çizim

- Pencere, odak ve fare değişikliklerinin eski ve yeni alanları birleştirilir. İstemci hücre tamponlarından gelen içerik arka tamponda kırpılarak çizilir. Tamamlanan dikdörtgenler ön plan sürecinin GOP sunum çağrısıyla öne aktarılır.
- Spark x86_64 QEMU/TCG üzerinde 1280×800, sekiz terminal ve 12 sürükleme karesi. C derleyicisinde medyan 68,2 ms ve en uzun 87,2 ms. Öz derleyicide medyan 182,6 ms ve en uzun 227,9 ms. Süre QMP girdi gönderiminden doğru kareyi okuyan ekran dökümüne kadar ölçüldü.
- İki derleyicide de her hareket için 45.440 piksel aktarıldı. Kâhin tüm masaüstü alanını bağımsız olarak çizdi ve 9 tam ekran terminal isteğinin reddedilmesini doğruladı. [QEMU örneği](dalga42_ekranlar/03_cizim.png)
- Eski pencere alanının işaretlenmesini kaldıran mutasyon iki derleyicide de derlendi ve ilk sürükleme karesinde eski çerçeve izi bıraktı. ABI kapısı yeşil. Lint, 5. bölümde ABI iz adları yeniden üretildikten sonra geçti. Günlükler `build/dalga42/bolum3-cizim.log` ve `build/dalga42/mut3.log` altında.
- GOP piksel aktarımı ekran taramasına kilitlenmediği için ara kare ve fiziksel yırtılma garantisi açık kaldı.

## 4 — Açılış ve seri kabuk

- UEFI açılış bölümündeki `/KEMGU/MASAUSTU.ELF` grafik oturumunu başlatır. Görev çubuğu ve terminal, hesap kilidi açıldıktan sonra görüntülenir. Seri giriş ve çıktı kabukta kalır. Terminalden veya seri kabuktan `masaustu kapat` grafik kabuğa dönüyor. [QEMU örneği](dalga42_ekranlar/04_acilis.png)
- `make -f tests/drivers/Makefile.drivers dalga42-acilis` C ve öz derleyicide geçti. Kâhin UEFI açılışını, seri komutun masaüstü katmanını bozmamasını, grafik kabuk geri döndüğünde PSF satırını ve yeniden açılışı doğruladı. Açık olmayan oturumun kapatılması hata verdi.
- Kapanış isteği bitini değiştiren mutasyon iki derleyicide de derlendi. Seri komut çalıştı, masaüstü kapanışı gözlenmedi. Günlükler `build/dalga42/bolum4-son.log` ve `build/dalga42/mut4.log` altında. ABI geçti. ABI iz adları 5. bölümde yenilenip lint tekrar koşturuldu.
- `dalga42-imaj` hedefi masaüstü ELF'ini içeren `build/dalga42/masaustu-uefi.img` dosyasını üretti. FAT okuyucu ELF baytlarını doğruladı ve `fsck.fat` geçti. VARSAYIM: Masaüstü dağıtım imajındaki uygulama mevcutsa otomatik açılır. Uygulama bulunmayan imajlar grafik kabukla açılır.

## 5 — Görev çubuğu

- Görev çubuğu açık pencerelerin tümünü, dar kipte iki haneli düğmelerle gösterir. Odaktaki düğme küçültür. Başka bir pencerenin düğmesi onu öne getirir veya küçültülmüşse geri açar. Disk, bellek, ağ ve saat ekranın sağ kenarına göre konumlanır. [QEMU örneği](dalga42_ekranlar/05_gorev_cubugu.png)
- `make -f tests/drivers/Makefile.drivers dalga42-cubuk` iki derleyicide 16 düğmeyi, 1280×800 yerleşimini, RTC değişimini, bağlantının kesilip gelmesini ve bağımsız çerçeve sayımıyla bellek oranını doğruladı. Kurulu Dalga 41 kapısı disk doluluğunu da ölçtü.
- Odaktaki düğmenin küçültmesini atlayan mutasyon C ve öz derleyicide derlendi. İki kâhin de ilk düğme tıklamasından sonra odak değişimi ve küçültülmüş düğme rengini bulamadı. Günlükler `build/dalga42/bolum5-cubuk.log` ve `build/dalga42/mut5.log` altında.
- Yeni piksel çağrısı için iz adı tablosu ve modülü yeniden üretildi. Lint ve kullanıcı kılavuzu denetimleri geçti.

## Ara tam takım 5

İlk `make -k -j10 --output-sync=target test_tumu_olcum` koşumu Spark'ta 23 dk 32 sn sürdü. 263 kapının tamamı geçti. Disk denetimi, takımın başlangıcında bulunan Dalga 42 QEMU tanı dizinlerinin 21'i de hâlâ üst düzey `build/` altında olduğu için komutu çıkış 2 ile kapattı. Takım yeni geçici dizin bırakmadı. Tanılar `build/dalga42/tanilar/` altında korundu. İlk raporlar `build/dalga42/ara5-ilk/` altında.

Aynı komut Spark'ta yeniden koştu ve çıkış 0 verdi. Duvar süresi 22 dk 06 sn, ölçülen kapı sayısı 262. Disk denetiminde başlangıçta ve bitişte geçici dizin sayısı sıfırdı. Derleme ölçümü mevcut tavanlarla geçti. Son günlük `build/dalga42/ara5.log`, rapor ve ham ölçümler `build/dalga42/ara5.*` altında.

## 6 — Uygulama menüsü

- KEMGU düğmesi veya Alt+F1, Terminal, Dosyalar, Düzenle, Görüntüleyici, Ayarlar ve Kapat öğelerini gösterir. Ok tuşları, Enter, Esc ve fareyle gezinilir. Menüden yeni terminal açılabilir ve açık pencereler birlikte kalır. [QEMU örneği](dalga42_ekranlar/06_menu.png)
- `dalga42-menu` iki derleyicide ESP menü dosyasının değiştirdiği sırayı, fareyle açmayı, klavye dolaşımını, ikinci terminali ve Kapat öğesini piksel kâhini ve seri dönüşle doğruladı. Olumlu koşum `build/dalga42/bolum6-menu.log` altında.
- Aşağı tuşuyla ilerlemeyi atlayan mutasyon iki derleyicide derlendi ve seçim rengi kâhini kırmızı oldu. Birim kapısı CRLF, boş, bilinmeyen ve yinelenen girdileri doğruladı. Lint geçti.
- VARSAYIM: Yazılabilir `/ayarlar/menu` dosyası, ESP'deki `/KEMGU/MENU.TXT` sırasından önce gelir. Hatalı dosya varsayılan listeyi açar. Kapat grafik oturumunu kapatır.

## 7 — Duvar kâğıdı ve simgeler

- `/ayarlar/duvar` veya ESP'deki `/KEMGU/DUVAR` PNG ve JPEG resmi masaüstü alanına en yakın komşuyla ölçeklenir. Terminal ve Merhaba simgeleri iki farklı pencere açar. [QEMU örneği](dalga42_ekranlar/07_duvar.png)
- `dalga42-duvar` C ve öz derleyicide Python'un ürettiği PNG renk bölgelerini, gri JPEG'i ve bozuk PNG'de yerleşik arka plana dönüşü doğruladı. Tek tıklama pencere açmadı. Çift tıklamalar belgeyi ve terminali açtı. Mevcut PNG ve JPEG birim kapıları, menü kapısı ve lint geçti.
- Çift tıklamayı devreden çıkaran mutasyon her iki derleyicide derlendi ve belge kısayolunun beklenen penceresini açamadı. Günlükler `build/dalga42/bolum7-ilk.log` ve `build/dalga42/mut7.log` altında.
- VARSAYIM: Başlangıç kısayolları Terminal ve açılış bölümünün Merhaba belgesidir. Resim dosyası boyutu 512 KiB ile sınırlandırılır. Yerleşik görüntü çözücülerin boyut denetimleri uygulanır.

## 8 — Yeniden boyutlanan terminal

- Masaüstü terminalinin VT hücreleri pencereyle büyüyüp küçülür. Alt ekran açıksa hem etkin hem saklanan tampon yeniden boyutlanır. Her terminalin çalışma dizini, girdisi ve geçmişi bağımsızdır. [QEMU örneği](dalga42_ekranlar/08_terminal.png)
- `dalga42-ssh` iki derleyicide yerel OpenSSH PTY'sinin 32×8 ile başladığını, 42×12'ye büyüdüğünü ve 22×5'e küçüldüğünü doğruladı. QMP, kırmızı Türkçe alt ekran metnini ve öteki terminalin çıktısını PSF deseninden doğruladı. `indir` yerel HTTPS yanıtını kaydetti. HTTP isteği reddedildi ve sunucuya ek istek ulaşmadı.
- Boyut iletisini kaldıran mutasyon her iki derleyicide derlendi ve 42×12 SSH bildirimi beklenirken yakalandı. Günlükler `build/dalga42/bolum8-ssh.log`, `mut8-c.log` ve `mut8-oz.log` altında. Konsol ve VT birim kapıları, pencere işlemleri, duvar kâğıdı, imaj ve lint geçti.
- Masaüstü imajı SSH ve HTTPS istemcilerini ESP'ye ekler. VARSAYIM: Yeniden boyutlanan pencerelerin bellek kullanımı için geçmiş terminal başına 64 satırla sınırlıdır.

## 9 — Dosya yöneticisi

- Dosyalar penceresi liste ve simge görünümünü, USB, NVMe ve SATA bölümleri için kenar çubuğunu, çift tıklama ve Enter ile açmayı sunar. F5 ve F6 hedef yolu onaylatır. Delete için E/H onayı gerekir. [QEMU örneği](dalga42_ekranlar/09_dosyalar.png)
- `dalga42-dosyalar` C ve öz derleyicide geçti. Kâhin bağımsız PSF hücreleriyle görünümü, diskleri, kopyayı, taşımayı, iptalden sonra dosyanın kalmasını, onayla silinmesini ve HTML dosyasının görüntüleyiciyi açmasını doğruladı. RAM test dizininin son durumu kabuktan da kontrol edildi.
- Dosya çift tıklamasını kaldıran mutasyon iki derleyicide derlendi ve görüntüleyici başlığı piksel denetiminde yakalandı. Günlükler `build/dalga42/bolum9-dosyalar.log` ve `mut9-*.log` altında.
- VARSAYIM: Pencere en çok 512 dizin girdisini listeler ve sol panelde görünen bölüm sayısı pencere yüksekliğine bağlıdır. Mevcut VFS izinleri kopyalama, taşıma ve silmede uygulanır.

## 10 — Düzenleyici ve görüntüleyici pencereleri

- Dosyalar birden çok Düzenle penceresi açar. Her pencere UTF-8 tamponu, imleci, görünüm konumu ve hedef yolunu ayrı tutar. Ctrl+S dosyayı kaydeder, yeni belge hedef yolunu sorar. Görüntüleyici metin ve HTML'in yanı sıra PNG ve JPEG içeriğini de pencerede gösterir. [QEMU örneği](dalga42_ekranlar/10_belgeler.png)
- `dalga42-belgeler` iki derleyicide iki ayrı düzenleyicinin değiştirilen ve kaydedilen içeriğini, gerçek dosya baytlarını, HTML'nin Türkçe düz metnini, Python modelinden tam PNG bölgesini ve bozuk resim uyarısını doğruladı. `dalga42-duvar` ve lint yeniden geçti. Dosyalar ve belge kapıları mevcut x86 PS/2 tam takım kapısına bağlandı.
- Kaydetme sonucunu başarı yerine hata yapan mutasyon iki derleyicide derlendi ve `Kaydedildi` satırının piksel ölçümünde yakalandı. Günlükler `build/dalga42/bolum10-son.log` ve `mut10-*.log` altında.
- VARSAYIM: Pencere düzenleyicisi 64 KiB metin sınırını ve görüntüleyici resim dosyaları için 512 KiB okuma sınırını kullanır. Resim içerik alanına en yakın komşuyla ölçeklenir.

## Ara tam takım 10

İlk `make -k -j10 --output-sync=target test_tumu_olcum` koşumu Spark'ta 22 dk 28 sn sürdü. 262 kapı ölçüldü ve çıkış 2 oldu. Öz derleyicinin PS/2 kapısında 16 terminal, arka tampon için yeterli bellek bırakmadı. Tanı derlemesi arka tampon tahsisini ayrı çıkış koduyla doğruladı. Hücre dizileri pencere büyüdüğünde, geçmiş dizisi satır geldikçe ayrılır. Düzeltme sonrasında öz derleyicinin 16 pencere kapısı art arda üç kez geçti. Çizim ve SSH boyut bildirimi iki derleyicide yeniden doğrulandı. Yeniden kullanılan terminal geçmişi ve düzenleyiciye gerçek satır sonu ekleme de tekrar sınandı.

Kılavuzun kök arama kâhini yeni “penceresinin” biçimini beklenen konuya ekledi. QEMU'da konular, gövde araması ve kök arama yeniden geçti. Dört tanı dizini `build/dalga42/tanilar/` altında, ilk takım günlük ve raporları `build/dalga42/ara10-ilk/` altında korundu. Tekil düzeltme günlükleri `build/dalga42/ara10-duzelt-*.log` altında.

İki düzeltmeden sonra aynı komut Spark'ta 23 dk 08 sn sürdü ve çıkış 0 verdi. 262 kapı ölçüldü. Başlangıçta ve bitişte üst düzey geçici dizin sayısı sıfırdı. Çıktılar `build/dalga42/ara10.log` ve `ara10.*` raporlarında.

## 11 — Pano

- Ctrl+C ve Ctrl+V, yeniden boyutlanabilen terminalle düzenleyici arasında ortak metin panosunu kullanır. Düzenleyici fare veya Shift ile seçilen UTF-8 aralığını kopyalar. Seçimsiz Ctrl+C terminalin kesme işlevini korur. [QEMU örneği](dalga42_ekranlar/11_pano.png)
- `dalga42-pano` iki derleyicide terminalden kopyalamayı, düzenleyicide metni değiştirmeyi, düzenleyiciden geri kopyalamayı, seçimsiz Ctrl+C'yi ve `yardim` satırını bağımsız PSF hücreleriyle doğruladı. Düzenleyiciden panoya aktarımı atlayan mutasyon iki derleyicide derlendi ve terminalin beklenen yapıştırma satırını üretmedi. Lint geçti.
- VARSAYIM: Pano 1.023 bayta kadar metin taşır ve UTF-8 karakteri ortadan kesmez. Günlükler `build/dalga42/bolum11-pano.log` ile `bolum11-mut.log` altında.

## 12 — Sürükle-bırak

- Dosyalar'dan sürüklenen metin dosyası, bırakıldığı düzenleyicinin mevcut penceresinde açılır. Kaydedilmemiş metin korunur ve düzenleyici önce kaydetme uyarısı gösterir. [QEMU örneği](dalga42_ekranlar/12_surukle.png)
- `dalga42-surukle` C ve öz derleyicide sürüklenen dosyanın içeriğini ve yolunu, terminale bırakmanın etkisiz kalmasını ve kaydedilmemiş belgenin korunmasını doğruladı. Bırakma hedefinde dosya yolunu boşaltan mutasyon iki derleyicide derlendi ve ilk belge hücresinin PSF denetiminde yakalandı. Lint geçti.
- VARSAYIM: Bırakma, dosya yöneticisinde metin olarak açılan dosya türlerine ve düzenleyicinin içerik alanına uygulanır. Günlükler `build/dalga42/bolum12-surukle.log` ve `bolum12-mut.log` altında.

## 13 — Bildirimler

- Başarılı HTTPS indirmesi, yeni USB aygıtı ve imzalı güncellemenin B yuvasına yazılması sağ alt köşede bildirim üretir. Bekleyen türler sırayla gösterilir; her bildirim yaklaşık üç saniye sonra kapanır. [QEMU örneği](dalga42_ekranlar/13_bildirim.png)
- `dalga42-bildirim` iki derleyicide yerel HTTPS indirmesini, HTTP'nin reddini, QMP ile USB takmayı ve bildirim kaybolduktan sonra arka planın piksel desenini doğruladı. Bildirim metnini kaldıran mutasyon her iki derleyicide derlendi ve başarılı indirmeden sonra görünür metin kâhininde yakalandı.
- Grafik girdi ve ekran sahibi, seri kabuğun başlattığı ön plan sürecinden ayrıldı. Bu değişiklikle `dalga42-guncel-bildirim` iki derleyicide imza, özet ve sürüm hatalarında bildirim olmadığını, geçerli yerel pakette B yuvasının hazır bildirimini ve sonraki açılışta sağlık kaydını doğruladı.
- VARSAYIM: Aynı türden bekleyen bildirimler birleştirilir. Disk imajları ve TLS sunucuları test sırasında yereldir. Günlükler `build/dalga42/bolum13-bildirim.log`, `bolum13-guncel.log` ve `bolum13-mut.log` altında. Lint geçti.

## 14 — Erişilebilirlik

- Ayarlar penceresinde F2 içerik yazılarını 1x ve 2x arasında değiştirir. F3 yüksek karşıtlık temasını açar. Ölçek değişince terminal satır ve sütunları, metin seçimi ve fare koordinatları yeni hücre boyutunu kullanır. [QEMU örneği](dalga42_ekranlar/14_erisim.png)
- `dalga42-erisim` iki derleyicide büyütülmüş PSF desenini, yüksek karşıtlığı, terminale yazmayı, odaksız ayar tuşunun etkisiz kalmasını ve 1x'e dönüşü doğruladı. F2'yi 1x'te bırakan mutasyon iki derleyicide derlendi ve 2x yazı piksel denetiminde yakalandı. Duvar kâğıdı ve lint yeniden geçti.
- VARSAYIM: Yazı büyütme pencere içeriğine uygulanır. Başlık ve görev çubuğu aynı çerçeve ölçülerini kullanır. Seçim, yazılabilir `/ayarlar/erisim` dosyası varsa saklanır. Günlükler `build/dalga42/bolum14-erisim.log` ile `bolum14-mut.log` altında.

## 15 — Süreç hatası ve bellek ölçümü

- Geçersiz buyrukla kapanan kullanıcı sürecinin penceresi kaldırılır. Diğer terminal odağı alıp komut çalıştırmaya devam eder. [QEMU örneği](dalga42_ekranlar/15_saglamlik.png)
- Spark x86_64 QEMU üzerinde tohum 42 ile iki ayrı 1.800 saniyelik koşum tamamlandı. Ölçümler 15 saniyede bir, konuk yeni girdi beklerken alındı. Terminalin 64 satırlık geçmişi hazırlık çıktısıyla dolduruldu. Sayaç, ölçümden önceki 64 rastgele girdiyi de içeriyor.

| Derleyici | Toplam girdi | Masaüstü canlı, bayt | Çekirdek canlı, bayt | Boş çerçeve |
| --- | ---: | ---: | ---: | ---: |
| C | 6.478 | 1.520.336 | 2.761.520 | 43.942 |
| Öz | 6.005 | 1.585.952 | 3.361.792 | 43.747 |

- Başlangıç ve bitişte tablodaki canlı bellek ve boş çerçeve değerleri eşitti. Kalıcı bölge kullanımı da aynı kaldı. Öz derleyicide kullanıcı yığınının ayrılmış alanı 2.371.072 bayttan 2.436.656 bayta çıktı. Kullanım değeri aynı kaldı. Çıkış sonrasında kabuk geri geldi. Ham ölçümler ve koşum günlüğü `build/dalga42/` altında.
- Hatalı pencereyi kapatmayı atlayan mutasyon piksel kâhininde, pano tahsisini geri getiren mutasyon bellek kâhininde yakalandı. İki mutasyon C ve öz derleyicide derlendi. Sürücü paketi, lint, PS/2 IRQ ve karma girdi regresyonları geçti. [C42-002 ve C42-003](codex42_bulgular.md)


## Ara tam takım 15

İlk `make -k -j10 --output-sync=target test_tumu_olcum` koşumu Spark'ta 22 dk 46 sn sürdü ve çıkış 2 verdi. Ölçülen 262 kapıdan yalnızca kapı-yüzey haritası kırmızıydı. Bildirim kâhininin ağ fikstürleri için kullandığı bağımlılıklar nedeniyle haritanın bir satırı yeniden üretildi. Disk denetiminde yeni geçici dizin yoktu. İlk raporlar `build/dalga42/ara15-ilk/` altında.

Aynı komut Spark'ta tekrar koştu ve 262 kapıda 22 dk 15 sn sonra çıkış 0 verdi. Başlangıçta ve bitişte üst düzey geçici dizin sayısı sıfırdı. Derleme ölçümü mevcut tavanlarla geçti. Son günlük `build/dalga42/ara15.log`, ham ölçümler ve zaman raporu `build/dalga42/ara15.*` altında.

## 16 — ARM64 masaüstü

- `baslat masaustu oturum` ARM64 QEMU virt üzerinde RAMFB’ye 640×400 masaüstü, iki pencere, duvar kâğıdı ve görev çubuğu çizer. Virtio-tablet odak, taşıma, kenar boyutlandırma, çift tıklama, küçültme ve kapatmayı yönetir. Q seri kabuğa döner. [QEMU örneği](dalga42_ekranlar/16_arm.png)
- `dalga42-arm` C ve öz derleyicide Spark KVM ile geçti. Kâhin iki derleyicide aynı pikselleri ve yalnız kapatılan pencerenin kalktığını doğruladı. Eski `baslat masaustu` ve yeniden açılış kapısı da iki derleyicide geçti.
- Pencere denetimlerini kapatan mutasyon iki derleyicide derlendi ve ilk RAMFB karesinin düğme piksellerinde yakalandı. Günlükler `build/dalga42/bolum16-gercek.log`, `bolum16-eski.log` ve `bolum16-mut-*.log` altında. Lint geçti.

## 17 — Masaüstü kullanıcı kılavuzu

- Kılavuza Masaüstü bölümü, dokuz satırlık kısayol tablosu ve her satır için çalışan QEMU kapısı eklendi. Eski konu kimlikleri üzerinden mevcut yardım ve arama komutları çalışır. [QEMU örneği](dalga42_ekranlar/17_kilavuz.png)
- `dalga42-kilavuz` ve `calistir_bm_x86_belge15` C ve öz derleyicide geçti. Kâhin 82 konuyu, ham ve kök aramasını, doğrudan Masaüstü konusunu ve bilinmeyen konunun reddini doğruladı. Başlık ve son tablo satırı konuk ekranında bağımsız PSF pikselleriyle eşleşti.
- Önyükleme kılavuzunda Masaüstü kimliğini değiştiren mutasyon iki derleyicide de derlendi. Seri kâhin beklenen konu içeriği yerine hata satırı aldı. Lint, 191 Markdown örneğinin kapı girdisi olduğunu doğruladı. Günlükler `build/dalga42/bolum17-kilavuz-son.log`, `bolum17-kilavuz-tam.log` ve `bolum17-mut.log` altında.

## 18 — Mutasyon envanteri ve teslim kapısı

- Envanter 18 kapı, deney ve beklenen hata kaydını 18 QEMU ekran örneğiyle eşleştirir. Bir satır çıkarıldığında envanter denetimi başarısız oldu. [Mutasyon envanteri](codex42_mutasyon.md)
- `dalga42-cizim` iki derleyicide 12 kareyi ölçtü. Her harekette 45.440 piksel sunuldu. Medyan C için 64,3 ms, öz derleyici için 193,9 ms. [QEMU örneği](dalga42_ekranlar/18_teslim.png)
- Dikdörtgen sunumunu atlayan mutasyon iki derleyicide derlendi ve ilk karede piksel kâhininde yakalandı. Lint ve kapsam haritası geçti. Günlükler `build/dalga42/bolum18-*.log` altında.
- İlk teslim takımı 23 dk 09 sn sürdü, 262 kapı ölçtü ve çıkış 2 verdi. 103 numaralı çağrının sarmalayıcısı masaüstü ELF'ine taşınınca süreç ABI, ARM dosya tanıtıcısı, boru, araç ve soket kapılarındaki ABI denetimi onu bulamadı. Sarmalayıcı `runtime/mimari/x86_64/kullanici/kem_surec_abi.kem` dosyasına alındı. Denetim 67 x86_64 ve 25 ARM64 çağrısını eşleştirdi. İlk günlük ve ölçümler `build/dalga42/son1.*`, soket tanısı `build/dalga42/tanilar/nic.Ny2gLS` altında.
- Düzeltmeden sonra x86 süreç ABI, ARM dosya tanıtıcısı, x86 soket ve masaüstü çizim kapıları geçti. Dikdörtgen sunumunu kaldıran kaynak iki derleyicide yeniden ELF üretti. İki denemede de ilk piksel `ffffff` yerine `101e30` kaldı. Günlükler `build/dalga42/son-abi-kapilar.log` ve `build/dalga42/son-abi-cizim-mut.log` altında.

### İki ardışık teslim takımı

Spark üzerinde aynı `947cdf18` kaynak durumunda iki kez `make -k -j10 --output-sync=target test_tumu_olcum` çalıştı. İkinci koşum birincinin çıkış 0 vermesinden sonra başladı. Derleme belleği mevcut tavanlarla geçti.

| Koşum | Duvar süresi | Kapı | Çıkış | Geçici dizin |
|---|---:|---:|---:|---:|
| 1 | 23 dk 15 sn | 262 | 0 | 0 → 0 |
| 2 | 22 dk 19 sn | 262 | 0 | 0 → 0 |

Ham günlükler, kapı ve zaman çizelgeleri `build/dalga42/son1-duzeltme.*` ve `build/dalga42/son2-duzeltme.*` altında.

## Ek 1 — Yarım ekran döşeme

- Super+Sol ve Super+Sağ, odaktaki pencereyi çalışma alanının ilgili yarısına döşer. Görev çubuğu görünür. Kılavuz ve kabuk yardımı kısayolu gösterir. [QEMU örneği](dalga42_ekranlar/ek01_doseme.png)
- `dalga42-dose` iki derleyicide Super olmadan okun pencereyi oynatmadığını, iki kısayolun 320×360 piksel yarılara ulaştığını doğruladı. Geçersiz kimliğe döşeyen mutasyon iki derleyicide de ELF üretti ve sol yarıda beklenen kenar pikselini veremedi. Günlükler `build/dalga42/ek1-kapi.log` ve `build/dalga42/ek1-mut.log` altında.

## Ek 2 — Aylık takvim

- Görev çubuğundaki saat aylık takvimi açar. RTC tarihi ayarlardaki UTC farkıyla güncellenir. Açılır pencere bugünü köşeli parantezle işaretler. Saate ikinci tıklama pencereyi kapatır. [QEMU örneği](dalga42_ekranlar/ek02_takvim.png)
- `dalga42-takvim` C ve öz derleyicide geçti. Kâhin Temmuz 2026'nın hafta ve gün yerleşimini Python ile üretti, 14 Temmuz işaretini ve ikinci tıklamayla kapanışı doğruladı. Tıklama eylemini kaldıran mutasyon iki derleyicide de derlendi ve ilk tarih satırında yakalandı. Günlükler `build/dalga42/ek2-kapi.log` ve `build/dalga42/ek2-mut.log` altında.

## Ek 3 — Hesap makinesi ve sistem izleyici

- Hesap makinesi tam sayı işlemlerini ve parantezleri değerlendirir. Sistem izleyici mevcut CPU ve fiziksel bellek sayaçlarını, PID, durum ve çalışma dilimleriyle gösterir. İki uygulama varsayılan menüde ve menü dosyasındaki `hesapla` ile `izleyici` adlarıyla açılır. [QEMU örneği](dalga42_ekranlar/ek03_uygulamalar.png)
- `dalga42-uygulamalar` iki derleyicide `2*3+4` sonucunu, sıfıra bölme hatasını, CPU yüzdesini, bağımsız fiziksel çerçeve sayımını ve `masaustu.elf` süreç satırını doğruladı. Sonuca 1 ekleyen mutasyon iki derleyicide de derlendi ve beklenen `= 10` piksel satırını veremedi. Menü yapılandırma birim kapısı ile QEMU menü ve erişilebilirlik kapıları da geçti. Günlükler `build/dalga42/ek3-kapi.log`, `build/dalga42/ek3-menu-birim.log` ve `build/dalga42/ek3-mut.log` altında.

## Ek 4 — PrintScreen ile PNG

- PrintScreen, 1280×800 GOP karesini yazılabilir `/ev` bölümünde ilk boş `ekran_NNN.png` adına kaydeder. Sonuç sağ altta görünür. Çekirdek çağrısı RGB satırını ön plandaki grafik sahibine verir. [QEMU örneği](dalga42_ekranlar/ek04_ekran_goruntusu.png)
- `dalga42-ekran-goruntusu` kurulu disk üzerinde C ve öz derleyiciyle iki PNG üretti ve önceki `ekran_001.png` dosyasını doğruladı. PNG pikselleri PSF yazı tipi, pencere düzeni, QMP RTC, FAT disk doluluğu ve fiziksel çerçeve sayımından bağımsız olarak üretildi. Satır sırasını tersine çeviren mutasyon iki derleyicide de kaydedilebilir PNG üretti. İlk dosyanın pencere ve duvar pikselleri bağımsız modelden saptı. Günlükler `build/dalga42/ek4-kapi.log` ve `build/dalga42/ek4-mut.log` altında.

## Yayın koşumunda eski pencere kipi

- Eklerden sonraki ilk Spark takımı 22 dk 53 sn sürdü ve 262 kapı ölçtü. C ve öz derleyicinin eski PS/2 masaüstü kapıları ikinci saat karesinde kırıldı. Eski `baslat masaustu` yolu uygulama oturum dizisini boş bırakır. Sistem izleyicisinin zamanlayıcısı ilk yenilemede bu diziye pencere kimliğiyle erişip süreci 134 koduyla sonlandırdı.
- İzleyici yenilemesi uygulama oturumu açıkken çalışır. Aynı QEMU tanı çekirdekleriyle eski pencere, görev çubuğu ve saat kapısı iki derleyicide geçti. İlk tam takım `build/dalga42/yayin-ilk/`, konuk tanıları `build/dalga42/tanilar/`, düzeltme günlükleri `build/dalga42/eski-kip/` altında.

## Yayımlanan sürümün doğrulaması

- Ekler `test-drivers` zincirine bağlandı. `make -k -j3 --output-sync=target -f tests/drivers/Makefile.drivers lint test-drivers dalga42-arm dalga42-imaj dalga42-saglamlik` çıkış 0 verdi. Sağlamlık hedefi bu tekrarda `DALGA42_SURE=180` kullandı. C derleyicisinde 709, öz derleyicide 657 girdi olayı işlendi. Canlı bellek ve boş fiziksel çerçeve sayıları her iki koşumda sabit kaldı. Ölçümler `build/dalga42/yayin-kapilari.log`, `saglamlik-kemgu.orliZ9.csv` ve `saglamlik-codegen.PMKpBx.csv` altında.
- UEFI imajı `build/dalga42/masaustu-uefi.img` olarak üretildi. GPT, iki FAT kopyası, Python okuyucu ve `fsck.fat` denetimleri geçti. ARM64 RAMFB kapısı C ve öz derleyicide yeniden geçti.
- Eklerden sonra Spark üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` yeniden geçti. Duvar süresi 22 dk 17 sn, ölçülen kapı sayısı 262, çıkış 0, geçici dizin sayısı başlangıçta ve bitişte 0. Günlük ve raporlar `build/dalga42/yayin-son.*` altında.
- İzinli yol denetimi, çalışma commit’lerini Claude görev commit’i `56c0d4dc` üzerinden karşılaştırdı. 64 dosya görev beyaz listesindedir.
