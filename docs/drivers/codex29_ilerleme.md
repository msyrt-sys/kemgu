# Dalga 29 ilerlemesi

## 1. IPv6 çerçeve ve komşu keşfi

- IPv6 Ethernet ayrıştırma, EUI-64 bağlantı-yerel adres, Neighbor Solicitation
  ve Neighbor Advertisement eklendi. x86 e1000 alıcısı IPv6 çoklu gönderim
  çerçevelerini kabul eder ve hedefi yazılımda denetler.
- C ve self-host konuklarının pcap kayıtlarında dört NS ve iki NA sayıldı.
  Yanlış hedef ve atlama sınırı reddedildi. DAD için NA, tüm düğümlere
  Solicited biti kapalı olarak gönderildi.
- NDP atlama sınırı denetimi kaldırılınca iki QEMU derlemesi de fazladan NA
  gönderdi ve kâhin DAD yanıtı denetiminde kırmızıya döndü. Kaynak geri alındı.

## 2. ping6 ve ICMPv6 Echo

- `ping6 <IPv6-adresi>` bağlantı-yerel eşi önce NDP ile çözer. Sıkıştırılmış
  ve büyük harfli IPv6 adreslerini ayrıştırır, sonucu kanonik biçimde yazar.
- İki QEMU konuğunda pcap, eşin Echo istek ve yanıtını ve tek sayıda bayt
  taşıyan konuk Echo yanıtının sağlamasını doğruladı. Yanlış Echo kimliği
  zaman aşımı verdi.
- Kimlik karşılaştırması çıkarıldığında iki QEMU konuğu yanlış yanıtı
  kabul etti. İki kapı da kırmızıya döndü. Kaynak geri alındı.

## 3. SLAAC ve ag adres

- Yerel Router Advertisement içindeki özerk /64 ön ek ve MAC'ten türetilen
  arayüz tanıtıcısı küresel adresi oluşturur. Adres, DAD geçene kadar
  kullanılmaz. `ag adres` IPv4, bağlantı-yerel IPv6 ve hazır SLAAC adresini
  gösterir.
- İki QEMU konuğunda /63 ilanı reddedildi, çakışan adres kaldırıldı ve
  sonraki geçerli /64 adresi Echo isteğine yanıt verdi.
- /64 denetimi çıkarıldığında iki konuğun pcap kaydında /63 adresi için
  DAD görüldü. İki kapı da kırmızıya döndü. Kaynak geri alındı.

## 4. IPv6 UDP, TCP ve indir

- IPv6 UDP ve TCP için 128 bit adresli sözde başlık sağlaması eklendi.
  `ag yanki` UDP/9000'de IPv6 paketlerini de yansıtır. `indir` köşeli
  ayraçlı IPv6 adresiyle yerel e1000 bağlantısı kurar ve mevcut HTTP
  okuma/yazma yolunu kullanır.
- İki QEMU konuğunda UDP yankısı, kullanılmayan portun sessizliği,
  TCP SYN/MSS, HTTP Host başlığı ve FAT'a yazılan dosya baytları ölçüldü.
  Hatalı IPv6 URL ve sıfır UDP sağlaması reddedildi.
- TCP sözde başlık boyundan bir bayt çıkarıldığında iki konuk da geçersiz
  SYN sağlaması üretti. Bağımsız pcap ayrıştırıcısı iki kapıyı kırmızıya
  döndürdü. Kaynak geri alındı.
- IPv6 TCP bağlantıları aynı Ethernet bağlantısındaki bağlantı-yerel
  adreslere ve edinilmiş /64 ön ekine açılır.

## 5. sirala, tekil ve say

- `sirala` metin ve taşmasız ondalık sayı sıralamasını, ters sıralamayı
  ve alan aralığı anahtarını destekler. `tekil -c` ardışık tekrarları
  sayar. `say -l -w -c` seçilen satır, sözcük ve bayt sayılarını yazar.
- İki QEMU konuğunun yedi çıktı dosyası GNU `sort`, `uniq`, `wc`
  ile bayt düzeyinde eşleşti. Sıfır başlangıç alanı hata verdi.
- Ters sıralama etkisiz bırakılınca iki derleyicide de `sr.txt`
  konak kâhininden ayrıldı. Kaynak geri alındı.

## Ara tam takım 5

- Çıkış 2, 241 kapı, 17 dk 49 sn. Kırmızı
  `calistir_bm_x86_belge15`, `calistir_bm_x86_kabuk14_1`,
  `calistir_bm_x86_kabuk14_6`, `calistir_bm_x86_smp_surec_kabuk14`.
- Dört kapı aynı kılavuz/yardım ayrışmasını ölçtü. Kılavuzdaki komut
  tablosu güncellendi ve yardım modülü yeniden üretildi.
- Tam takım loopback dışında arabirimi olmayan ağ ad alanında koştu. Dört kapı
  düzeltmeden sonra geçti. Sürücü testleri ve 40 C dosyasının sıfır uyarı
  denetimi de geçti.

## 6. bas, son, kes ve cevir

- `bas` ve `son` mevcut satır araçlarına kabuktan erişir. `kes` tek
  baytlık ayırıcı ve birden fazla alan/aralık seçimi, `cevir` basit
  bayt kümeleri ve aralıklar getirir.
- C ve self-host QEMU turlarında altı FAT dosyası GNU `head`, `tail`,
  `cut` ve `tr` ile eşleşti. Geçersiz, iki baytlık ayırıcı reddedildi.
- `cevir` eşlemesi etkisiz bırakılınca iki kapı da büyük harfe
  dönüşmeyen `cv.txt` içeriğini reddetti. Kaynak geri alındı.

## 7. fark ve ara

- `fark` üç bağlam satırlı birleşik çıktı verir. `diff -u` aynı
  biçimi seçer. `ara` satır numarası, ASCII büyük/küçük harf duyarsız
  eşleşme ve eşleşmeyi ters çevirme seçeneklerini destekler.
- İki QEMU konuğunun altı çıktısı GNU `diff -u` ve `grep -E` ile
  karşılaştırıldı. İki ayrı hunk, son satırda eksik yeni satır,
  eşit dosyalar, harf sınıfı ve eşleşmeyen desen sınandı.
- Ön bağlam üç satırdan ikiye indirildiğinde iki kapı da ikinci hunk
  aralığındaki farkı yakaladı. Kaynak geri alındı.

## 8. AC97 PCM çalma

- QEMU Intel AC97 denetleyicisine tek sahipli DMA alanı üzerinden
  PCM çıkışı eklendi. `ses dene` 48 kHz hızında 1 kHz tonu çalar.
- Her iki derleyicinin QEMU WAV kaydında FFT tepe noktası 1001,95 Hz,
  genlik 7000 ve hizalanmış örnek farkı sıfırdı. Negatif konak testleri
  geçersiz DMA boyları ve ses düzeylerini reddetti.
- Ton dizisi iki kat hızda okutulunca iki QEMU kaydında 1998,05 Hz
  ölçüldü. İki kapı kırmızıya döndü. Kaynak geri alındı.

## 9. WAV çalma

- `cal` FAT32 veya ext2 üzerindeki PCM WAV dosyasını AC97'ye aktarır
  ve 0–100 ses düzeyini kabul eder. Çalma yolunun dosya sınırı 2 MiB.
- C ve self-host QEMU kayıtlarında 1500 Hz tonunun genliği FAT32
  kaynağında 6000, ext2 kaynağında yüzde 75 düzeyinde 5248'di.
  İki turda da PCM dışı biçim başlığı anlamlı hata verdi.
- PCM biçim denetimi kaldırılınca iki kâhin bozuk dosyanın çalındığını
  gördü. Kaynak geri alındı.

## 10. Çerçeve tamponu çizimi

- Çizgi ve daire API'si mevcut dikdörtgen ve PSF metin çizimiyle
  birleşti. `baslat ciz` dört biçimi aynı ekranda gösterir.
- C ve self-host QEMU ekranının tüm RGB baytları bağımsız Python
  modeliyle eşleşti. Konak kapısı çerçevenin dışında kalan çizgileri,
  dolgu baytlarını, negatif ve sıfır yarıçapı da sınadı.
- Daire yarıçapı 17 yerine 16 piksel olunca iki ekran kapısı kırmızıya
  döndü. Kaynak geri alındı ve iki normal tur geçti.

## Ara tam takım 10

- `make -j10 --output-sync=target test_tumu_olcum` rc 2. 241 kapı,
  22 dk 32 sn. Kırmızı kapılar `calistir_kapi_yuzey` ve
  `calistir_kapi_secici`. Yeni ses sürücüsü için üretilen iki
  kapı haritası eskiydi.
- Haritalar güncellendi. İki kapı bir sonraki hedefli koşumda geçti.
  Tam takım sabit bir çalışma ağacında, erişimi yalnız yerel
  loopback olan ağ ad alanında koştu.

## 11. BMP görüntüleme

- `baslat goster dosya.bmp` BMP'yi satır satır okur. 24 ve 32 bit,
  üstten veya alttan sıralama ve 32 bit kanal maskeleri desteklenir.
- QMP ekranındaki RGB baytları C ve self-host turlarında Python modeliyle
  eşleşti. Kâhin 24 bit satır dolgusunu, 256 KiB üzerindeki 32 bit resmi,
  RGB maskelerini ve kesik dosyanın reddini denetledi.
- Alttan sıralama kaldırılınca iki kâhin de 24 bit ekranı reddetti.
  Kaynak geri alındı.

## 12. ext4 salt okunur

- `bagla ext4 bölüm /mnt/ad` x86'da ext4'ü salt okunur bağlar.
  Sürücü, extent düğümlerini gezer ve 64 bit grup tanımlayıcıları
  ile yüksek blok adreslerini okur.
- C ve self-host QEMU konukları derinliği 1 olan extent ağacındaki
  17.408 baytlık seyrek dosyayı `debugfs` ile aynı okudu. Yazma
  reddedildi ve disk özeti eşit kaldı. Sentetik kapı 32 bit üstündeki
  düğüm ve veri adreslerini ayrıca sınadı.
- İç düğümlere iniş kapatılınca iki kâhin de dosya karşılaştırmasında
  kırmızıya döndü. Kaynak geri alındı.

## 13. df ve du

- FAT32 sayaçları korundu. `df` ext2/ext4 süper bloğundan güncel
  toplam, dolu ve boş blok sayısını okur. `du` ayrılmış inode
  sektörlerini toplar ve sabit bağları bir kez sayar.
- C ve self-host QEMU'da FAT32, ext2 ve ext4 imaj ölçümleri eşleşti.
  Seyrek dosyalı ve sabit bağlı örnekte ayrılan boyutlar sırasıyla
  2560, 5120 ve 5120 bayttı.
- `du` için sektör çarpanı 512'den 1024'e çıkarılınca iki kâhin de
  beklenen 5120 yerine 10240 bayt gördü. Kaynak geri alındı.

## 14. Yönlendirme ve kabuk grupları

- x86 kabuğu `<`, `>>`, `2>` ve `2>&1` akışlarını bağlar.
  Dosyaya çoğaltılan stderr, stdout ile aynı yazma konumunu
  kullanır. Yönlendirmeler soldan sağa değerlendirilir.
- Parantezli grup ortamı ve çalışma dizinini geri yükler. Süslü
  parantezli grup çağıranın ortamını kullanır. İki derleyicide
  GNU Bash dosyalarıyla eşitlik, iç içe gruplar ve hatalı sözdizimi
  doğrulandı.
- Yönlendirme sırası yok sayılınca `2>&1` çıktısı iki konuğun da
  konsoluna sızdı. İki kapı kırmızıya döndü. Kaynak geri alındı.

## 15. durum, oku ve kaynak

- `durum` ve `eşleş` seçenekli desenlerde ilk eşleşen kolu
  çalıştırır. `oku` klavyeden, yönlendirilen dosyadan veya
  burada-belgeden bir satır alır. `kaynak` değişkenleri, çalışma
  dizinini ve işlevleri çağıran kabuğa taşır.
- İki QEMU turu UTF-8 soru işareti desenini, yıldız desenini,
  boş girdiyi, hatalı adı, bozuk durum kolunu ve klavye girişini
  doğruladı.
- Desen eşleşmesi zorla kapatılınca iki kâhin ilk kolun beklenen
  çıktısını alamadı. Kaynak geri alındı.

## Ara tam takım 15

- `make -j10 --output-sync=target test_tumu_olcum` rc 2, 241 kapı, 39 dk 57 sn.
- Kırmızı kapılar `calistir_bm_x86_acilis_suresi`, `calistir_bm_x86_ntp`, `calistir_bm_x86_smp_bellek`, `calistir_kapi_yuzey`, `calistir_x86_erken_gop`.
- Yüzey kapısındaki işlem fikstürü kâhinin içinde üretilmeye taşındı.
  Hedefli yüzey ve seçici denetimleri geçti.

## 16. ARM ext2 yazma, gzip ve tar

- ARM'da `bagla ext2-rw` temiz ext2 bölümünde dosya ve dizin
  oluşturmayı, yazmayı ve silmeyi mevcut işlem planı ve VirtIO
  eşitlemesiyle yapar. Aynı bölüm eşzamanlı yazılabilir bağlanamaz.
- ARM `gzip`, `gzip_ac` ile USTAR ve tar.gz kabuk komutları eklendi.
  C ve self-host QEMU diskleri `e2fsck -fn`, `debugfs`, Python
  `gzip` ve `tarfile` ile doğrulandı. Bozuk CRC reddedildi.
- Sektör yazma hizası bozulunca iki tur dizin oluşturma adımında
  kırmızıya döndü. Kaynak geri alındı.

## 17. ARM izleme ve bağlantılar

- ARM `ag baglantilar` UDP dinleyicisini, TCP dinleyicisini ve bağlı
  TCP ucunu gösterir. Seri kabuk boşta iken VirtIO üzerinden gelen
  çerçeveler işlenir. Fiziksel arayüzde tek eşzamanlı TCP yankı
  bağlantısı desteklenir.
- C ve self-host QEMU'da yerel eş UDP yankısını, TCP el sıkışmasını,
  veri aktarımını ve kapanınca bağlantının kayıttan düşmesini doğruladı.
  Mevcut `top` ve `ag istatistik` kapıları da geçti. Beş alım ve
  beş gönderim için konuk sayaçları kaydedilen pcap ile eşleşti.
- Bağlı TCP ucu zorla dinleme durumuyla gösterilince iki kâhin gelen
  satırı reddetti. Kaynak geri alındı.

## 18. Kullanıcı kılavuzu

- IPv6, metin araçları, çalma ve ekran, ext4, kabuk dili ve ARM
  için 13 örnek bloğu doğrudan QEMU kâhinlerine bağlandı.
- `test_dalga29` 14 QEMU senaryosunu iki derleyiciyle ve örnek
  eşleme denetimiyle çalıştırır. Kılavuz kapısı toplam 33 örnek
  ve 30 kâhin eşleşmesi buldu.
- Kılavuzdaki gerçek WAV ses düzeyi 75 yerine 76 yazıldığında
  örnek eşleme kapısı kırmızıya döndü. Kılavuz geri alındı.

## 19. Sabotaj envanteri

| Bölüm | Bozulan davranış | Kâhinin yakaladığı fark |
|---|---|---|
| 1 | Neighbor Solicitation atlama sınırı kaldırıldı | Beklenmeyen Neighbor Advertisement |
| 2 | Echo Reply kimlik denetimi kaldırıldı | Yanlış kimliğe başarı |
| 3 | /63 Router Advertisement kabul edildi | Beklenmeyen SLAAC/DAD |
| 4 | TCP IPv6 sözde başlığında boy bir azaltıldı | Pcap SYN sağlaması geçersiz |
| 5 | Ters sıralama kapatıldı | GNU `sort` ile farklı baytlar |
| 6 | `cevir` eşlemesi etkisizleştirildi | GNU `tr` ile farklı baytlar |
| 7 | Ön bağlam üç yerine iki satır oldu | Birleşik hunk aralığı farklı |
| 8 | Sınama tonu iki kat hızlı okutuldu | 1001,95 Hz yerine 1998,05 Hz |
| 9 | WAV PCM biçim denetimi kaldırıldı | Bozuk başlıkla çalma |
| 10 | Çizilen daire yarıçapı küçültüldü | QMP ekran pikselleri farklı |
| 11 | Alttan üste BMP satır dönüşümü kaldırıldı | QMP 24 bit ekranı farklı |
| 12 | İç extent düğümlerine iniş kapatıldı | Seyrek dosya `debugfs` ile farklı |
| 13 | Inode sektörünün bayt çarpanı ikiye katlandı | 5120 yerine 10240 bayt |
| 14 | Stderr yönlendirme sırası yok sayıldı | Dosya yerine konsola yazılan bayt |
| 15 | Durum desen eşleşmesi kapatıldı | Seçilen kolun çıktısı eksik |
| 16 | VirtIO ext2 yazma hizası yanlış arandı | Dizin oluşturma ve geri alma başarısız |
| 17 | Bağlı TCP ucu dinlemede gösterildi | Seri bağlantı durumu pcap ile farklı |
| 18 | Kılavuzda sınanmayan ses düzeyi yazıldı | Kılavuz ile QEMU girdisi farklı |

Davranış sabotajları C ve self-host QEMU kâhinlerinde kırmızıya
döndü. Bölüm 18'de değişen kaynak kılavuzdu. Her denemeden sonra
kaynak geri alındı.

### Tam takım ve teslim denetimleri

- Bölüm 19'un ilk tam takımı rc 2, 241 kapı, 40 dk 06 sn. Kırmızı kapılar `calistir_arm_smp`, `calistir_bm_x86_kabuk_tahliye`, `calistir_bm_x86_ps2_irq_self`.
- `3be88bf22016` teslim kaynaklarında aynı test sırasıyla iki ardışık
  `SUREC_PARALEL=0 make -j8 --output-sync=target test_tumu_olcum` koştu.
  ARM ağ kâhininin RST beklemesi ayrı sürücü takımında `32e6c137`
  sürümüyle doğrulandı.
- Unicode tablosu düzenlemesinden önceki koşum rc 2, 241 kapı, 32 dk 10 sn. Kırmızı kapılar `calistir_derleme_olcum`.
- Birinci teslim koşumu rc 0, 241 kapı, 32 dk 06 sn. Kırmızı kapı yok.
  Zaman bütçesi uyarıları `calistir_bm_x86_cok_surec_cocuk` (472.923 sn > 408 sn), `calistir_bm_x86_boru` (199.215 sn > 179 sn), `calistir_bm_x86_belge15` (142.027 sn > 142 sn).
- İkinci teslim koşumu rc 0, 240 kapı, 31 dk 21 sn. Kırmızı kapı yok.
  Zaman bütçesi uyarıları `calistir_bm_x86_cok_surec_cocuk` (472.111 sn > 408 sn), `calistir_bm_x86_boru` (199.064 sn > 179 sn).
  Hazır `build/kernel.elf` nedeniyle Make UART derleme önkoşulunu
  yeniden çalıştırmadı. Aynı teslim çalışma ağacında ayrıca çalıştırılan
  `calistir_uart_merhaba_bare_metal` rc 0 verdi.
- Ayrı `test_dalga29` takımı 18 çift derleyicili QEMU kapısını ve
  kılavuz denetimini kapsadı. 36 örnek 33 kâhine eşlendi.
- Derleme ölçeği kapısı kabuk için self-host tepe RSS
  değerini 309.080 KiB ölçtü. Sınır 360.816 KiB.
- Sürücü takımı, kapı haritası ve seçici denetimi geçti. 40 C
  dosyasında sıfır uyarı, 928 kaynakta sıfır T045 ihlali ölçüldü.

## Ek 1 ve 20. bölüm — IPv6 DNS

- `cozumle6 ad DNS-adresi` bağlantı-yerel IPv6 DNS eşine AAAA
  sorgusu gönderir. AAAA ve IPv4 A aynı DNS ad ve CNAME
  ayrıştırmasını kullanır.
- C ve self-host QEMU, AAAA yanıtını ve NXDOMAIN sonucunu
  doğruladı. Kâhin UDP sağlamasını pcap'ten okudu.
- İşlem kimliği denetimi kaldırılınca iki konuk yanlış kimlikle
  gönderilen `2001:db8::dead` yanıtını kabul etti. Kaynak geri alındı.

## Ara tam takım 20

- `make -j10 --output-sync=target test_tumu_olcum` rc 2, 241 kapı, 35 dk 05 sn.
- Kırmızı kapılar `calistir_arm_smp`, `calistir_arm_smp_kilit`, `calistir_arm_zaman_orani`, `calistir_bm_x86_ps2_irq_self`.
- Kırmızı ölçüm kapıları tek hedefli olarak yeniden sınandı.
  Tekrar sonuçları bulgular dosyasındadır.

## Ek 2. USB fare ile ciz

- `ciz` USB fare olaylarından konumu alır ve çizim alanında
  imleci gösterir. Hareketten önceki pikseller çizimden geri yüklenir.
- C ve self-host ekranları iki hareketten sonra QMP üzerinden piksel
  piksel eşleşti. Q ile çıkış korundu.
- Sarı imleç eflatuna çevrilince iki kâhin ilk fare konumunda ekranı
  reddetti. Kaynak geri alındı.

## Ek 3. ext4 HTree

- `dir_index` dizinleri kök ve iç dx düğümlerinden yapraklara
  doğru okunur. Düğüm ve yaprak ofsetleri, sayaçlar ve döngüler
  denetlenir. Ad aramasında eşleşmeyen kayıtlar metne çevrilmez.
- C ve self-host QEMU'da `debugfs` ile 370 dizin girdisi ve dört
  dosya karşılaştırıldı. Dosyalardan biri iç düğümlü ikinci indeks
  ağacından geldi. Eksik ad hata verdi.
- İlk indeks girdisi atlanınca her iki konuk 370 yerine 329 ad
  listeledi. Kaynak geri alındı.

## Ek 4. Dizin farkı

- `fark -r` alt dizinleri ad sırasıyla gezer ve değişen
  dosyalar için birleşik çıktı üretir.
- C ve self-host QEMU'da iki düzeyli dosya ağacı GNU
  `diff -ru` ile karşılaştırıldı. Tek taraftaki adlar,
  dosya/dizin tür farkı ve 0, 1, 2 çıkış kodları doğrulandı.
- Alt dizine iniş kapatılınca her iki kâhinde birleşik hunk
  eksik kaldı. Kaynak geri alındı.

## Ek 5. WAV kaynaklı ses girişi

- QEMU 8.2.2, `-audiodev wav` için `in.path` parametresini
  reddetti. Intel HDA ve `hda-duplex` ile WAV arka ucu denenince
  QEMU ADC giriş sesi için arka uç oluşturamadığını bildirdi.
- WAV kaynaklı giriş koşulu sağlanmadığı için HDA kayıt
  sürücüsü ve `kaydet` kapsamı atlandı.
