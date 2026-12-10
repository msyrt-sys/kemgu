# Dalga 32 ilerlemesi

## 1. TCP pencere ölçeği ve zaman damgası

- Pencere ilanları sıra ve ACK numarasına göre kabul ediliyor. Ölçekleme
  yalnız iki uç da SYN'de teklif ettiğinde uygulanıyor. Zaman damgası
  anlaşmasında PAWS başlangıç damgasını hemen kullanıyor. Geçersiz ACK
  damgayı değiştiremiyor. Gecikmeli ACK kapsadığı ilk kesitin damgasını
  yankılıyor. Başlık hedefe sığmazsa gönderim durumu korunuyor.
- E1000 ile 64 MiB ölçekli aktarım, C derleyicisi, saniye: önce 4,556 ·
  4,631 · 4,558, sonra 4,716 · 4,781 · 4,720. Medyan 4,558 → 4,720 sn.
  Altı QEMU koşumu, kapatılmış pcap ve eş tarafında aynı SHA-256'yı verdi.
- `calistir_bm_x86_tcp_secenek` C ve öz derleyiciyle geçti. Her turda
  ölçek ve zaman damgası, toplu ACK gerilemesi ve VirtIO ağ üzerinden
  64 MiB aktarım doğrulandı. Üç TCP birim kapısı iki derleyiciyle geçti.
  `calistir_chatgpt_kopru` kart ile 200 testi doğruladı. T045 taraması
  960 dosyada 0 ihlal saydı.
- Son ACK'nin sıra denetimini kaldırınca TCP seçenek birim kapısı C'de
  çıkış 17 verdi. Eski çekirdekte yeni QEMU kâhini de ilk damga 814
  yerine 815 yankısını yakaladı. Kaynak geri alındı ve birim kapısı geçti.

## 2. TCP seçici onayı

- x86 TCP uçları SYN'de SACK izni sunuyor. Eş de izin verirse alıcı
  bellekte tuttuğu bir bitişik sıra dışı aralığı ilan ediyor. Gönderici
  en çok dört bloklu seçeneği okuyup hızlı yeniden iletimi geçerli ilk
  deliğe sınırlıyor. Birikimli onay gelene kadar veri halkada tutuluyor.
- Yerel Python eş 64 MiB aktarımın ilk 300 baytını bir defa attı.
  Kapanmış pcap, her iki derleyicide SACK'siz ve SACK'li birer yeniden
  iletim saydı. Yeniden yollanan yük 1.448 bayttan 300 bayta düştü.
  Dört akışın tamamı aynı SHA-256'yı verdi.
- `calistir_tcp_sack` ve `calistir_bm_x86_tcp_secenek` geçti. İkinci
  kapı telde SACK aralığının oluşmasını ve boşluk kapanınca silinmesini
  doğruladı. Birim kapısı bozuk seçeneği ve uçuş dışındaki aralığı
  sınadı. ChatGPT köprüsü 201 testle geçti.
- Hızlı yeniden iletimin SACK sınırı kaldırılınca birim kapısı C'de
  çıkış 5 verdi. Kaynak geri alındı ve iki derleyicide kapı geçti.

## 3. Reno ve bağlantı telemetrisi

- `ag tcp liste` ve `ag tcp <yuva>` portları, tıkanıklık penceresini,
  eşiği, uçuşu ve yeniden iletim sayısını gösteriyor. Yardım ve kullanıcı
  kılavuzu iki çağrıyı açıklıyor.
- Üç kopya ACK hızlı yeniden iletimi planlıyor. Pencere ve eşik,
  yeniden iletim gerçekten hazırlanırken değişiyor. Aynı gruptaki
  birikimli ACK planı iptal ederse yavaş başlangıç devam ediyor.
  Aynı kesitin sonraki zaman aşımlarında ilk eşik korunuyor.
- `calistir_bm_x86_tcp_secenek` iki derleyicide `cwnd` değerini
  14.600 → 16.060, eşiği 65.535 ve tekrar sayısını 0 ölçtü.
  Önceki davranışla iki konukta pencere ve eşik hatalı olarak 2.920
  bayta düşüyordu. Boş yuva hata verdi.
- Birim kapısı yavaş başlangıcı, 256 → 384 bayt toplamsal artışı,
  hızlı yeniden iletimi ve zaman aşımını doğruladı. Eşiği dördüncü
  kopya ACK'ye kaydıran sabotaj birim kapısını çıkış 5 ile durdurdu.
  Kaynak geri alındı. SACK pcap kapısı iki derleyicide yeniden geçti.

## 4. ext3 günlüğünün salt okunur oynatılması

- `bagla ext3 <bölüm> /mnt/<ad>` iç JBD günlüğünün kesinleşmiş
  işlemlerini bellekte uygular. Normal dosya okumaları, dizinler ve
  ELF yükleme aynı oynatılmış blok görünümünü kullanıyor.
- `mke2fs -t ext3` ve `debugfs journal_write` ile hazırlanan iki x86
  turunda dizin adı ve veri değişikliği göründü. İptal edilen blok ham
  içeriğini korudu, eksik işlem atıldı ve ELF oynatılmış dizgiyi bastı.
  Bozuk JBD imzası ve yazma denemesi reddedildi.
- Konak `debugfs journal_run` ve `e2fsck -fn` temiz kopyayı doğruladı.
  Bağlama öncesi ve kapatma sonrası GPT disk SHA-256 değerleri eşitti.
  `calistir_dalga32_x86 DALGA32_X86=ext3`, `calistir_kem_os_arm` ve
  `ext2_buyuk_test.kem` geçti.
- İptal kayıtlarının uygulanması kaldırılınca hem C hem öz derleyiciyle
  QEMU yanlış `hata` içeriğini gördü. Kaynak geri alındı. ELF doğrulaması
  eklendikten sonra iki QEMU turu yeniden geçti.

## 5. VFS dosya kilitleri

- x86 `kilitle` sistem çağrısı açık tanıtıcıya paylaşımlı veya özel
  danışmalı kilit alıyor ve çakışmada `-11` dönüyor. FAT32 katalog
  yuvası ve ext inode'u dosyayı tanımlıyor. Süreç çıkınca veya
  tanıtıcı kapanınca ilgili kilitler bırakılıyor.
- `kilitle.elf` ile iki süreç aynı FAT32 dosyasını farklı büyük/küçük
  harfle açtı. Paylaşımlı kilitler birlikte çalıştı. Özel kilit her iki
  yönde çakışmayı yakaladı. Normal çıkış ve sonlandırmadan sonra yeni
  kilit alındı. C ve öz derleyici turları geçti.
- Süreç çıkışındaki kilit bırakma kaldırılınca iki QEMU turu da
  bırakılmış olması gereken dosyayı meşgul gördü. Kaynak geri alındı
  ve iki tur yeniden geçti. Birim kapısı ve 60 çağrılık ABI kapısı
  geçti. Boru ABI kâhini dosya kilidi senaryosunu da çalıştırıyor.

## Ara tam takım 5

- Kaynak `3633453d`, `make -k -j10 --output-sync=target
  test_tumu_olcum`, **241 kapı, 18 dk 41 sn, rc=2**. Koşumdan önce
  28 geçici yol `build` dışına taşındı. Ham kayıt `build/d32-ara5.log`,
  ölçüm `build/d32-ara5-rapor.txt` ve `build/d32-ara5-zaman.tsv`.
- `calistir_kapi_secici`, kaynak bağımlılıkları değiştiğinde üretilen
  sürücü haritası bayat kaldığı için kırmızıydı. Harita yenilendi ve
  kapı geçti. İki `kabuk14` parçası, kılavuzun tablo okuyucusu
  `kilitle` satırındaki seçim ayracını sütun ayracı saydığı için kırmızıydı.
  HTML karakter başvurusu ile düzeltildi. 133 kayıt eşleşti ve onarım
  sonrası C ve öz derleyici QEMU örnek turları geçti.
- `calistir_derleme_olcum`, öz derleyicide 364.124 KiB tepe RSS
  ölçtü. Tavan 360.816 KiB. Ortak VFS içe aktarmaları mimari girişlerine
  taşınıp x86 modül sırası ölçüme göre düzenlendi. Onarım kapısında
  **352.920 KiB**, aynı 313.046 LLVM IR satırı ölçüldü.
- Kırmızı kapılar yedi tanı dizini bıraktı. Sonraki tam koşumun
  başlangıcında bu dizinler `build` dışına taşınacak.
- Düzeltilmiş kaynak `d24cdf5a`, aynı komutla **240 kapı,
  19 dk 15 sn, rc=0**. Kırmızı kapı, bütçe aşımı veya yeni geçici
  dizin yok. Öz derleyici tepe RSS yük altında 353.076 KiB.
  `build/d32-ara5-geri.log`, `build/d32-ara5-geri-rapor.txt` ve
  `build/d32-ara5-geri-zaman.tsv` tam kaydı içerir.

## 6. FAT32 uzun adlarda Unicode eşleştirme

- Okuma, yazma ve VFS dosya kimliği uzun adları aynı karşılaştırmayla
  çözüyor. Tam yazım öncelikli. Noktalı ve noktasız Türkçe I çiftleri
  ayrı kalıyor. 8.3 kayıtlarında ASCII eşleştirmesi sürüyor.
- C ve öz derleyiciyle x86 QEMU, Kiril, Yunanca sigma, Almanca ß,
  Türkçe çiftler ve Deseret için altı olumlu ve iki olumsuz aramayı
  geçti. Salt okunur bölümün disk özeti aynı kaldı. Python FAT
  okuyucusu ve `fsck.fat` konak imajını doğruladı. Bu makinede mtools
  yok. Kâhin `mtype` bulunduğunda aynı dosyaları onunla da okuyor.
- Unicode eşlemesi kaldırılınca birim kapısı Kiril adında çıkış 1
  verdi. Kaynak geri alındı. Altı FAT32 birim kapısı iki derleyicide
  ve ortak kodu içeren ARM açılışı geçti.

## 7. x86 süreç sinyalleri

- `oldur` dört sinyal alır. `ps` askı durumunu gösterir.
  Süreç SONLANDIR ve KULLANICI1 için işleyici kaydeder.
  Çekirdek kesilen yazmaçları ve bekleme durumunu saklar,
  işleyici bitince geri yükler. Çok çekirdekte çalışan
  sürecin çerçevesi zaman dilimi sonunda BSP'ye gelir.
- C ve öz derleyiciyle tek çekirdekli iş denetimi ve dört
  çekirdekli canlı QEMU sınamaları geçti. CPU döngüsüne
  teslim, askıda erteleme, 143 ve 138 varsayılan çıkışları,
  kayıt hataları, bilinmeyen sinyal ve kapanmış PID doğrulandı.
  ABI kapısı 62 çağrı, köprü 203 test ve T045 sıfır ihlal.
- Sinyal numarası aktarımı sıfırlanınca iki QEMU kâhini
  `SINYAL HATA` ile kırmızı oldu. Kaynak geri alındı.
  Ham kayıtlar `build/d32-7-is.log`, `build/d32-7-smp.log` ve
  `build/d32-7-sabotaj.log`. Öz derleyici kabuk tepe RSS
  ölçümü 357.400 KiB ve 314.210 IR satırı.

## 8. Ağırlıklı süreç zamanlaması

- `oncelik` x86 kullanıcı programlarına 1–16 arası
  dilim ağırlığı verir. Varsayılan 1 ve çocuklar ebeveynin
  ağırlığını devralır. Tek işlemcili yürütücü ve SMP yerel
  hazır kuyrukları aynı pay hesabını kullanır.
- 200 dilimde iki CPU yoğun süreç varsayılan ayarda C ve
  öz derleyicide 100/100 dilim aldı. Ağırlık 1/4 ile iki
  derleyicide de 40/160 dilim ve sırasıyla 3,988× ve 3,990×
  TSC farkı ölçüldü. 0, 17, −1 ve eksik program reddedildi.
- İlk kısa, bağlanma anını da içeren SMP örneğinde öz
  derleyici 23/77 dilimde kaldı. Kâhin iki işin bağlanmasını
  ve en az sekiz dilimi bekleyip 200 dilimlik ölçüm yapıyor.
  Üç izole dört çekirdekli tekrar, iki derleyicide 40/160
  ağırlıklı dilim ve 3,998×–4,002× TSC farkı verdi.
- Ağırlık 1'e sabitlenince iki kâhin 1:4 denetiminde
  kırmızı oldu. Kaynak geri alındı. Ham kayıtlar
  `build/d32-8-qemu-son.log`, `build/d32-8-smp-{1,2,3}.log`
  ve `build/d32-8-sabotaj.log`. Öz derleyici tepe RSS
  357.412 KiB, 314.439 IR satırı.

## 9. Bekleme kodu, süre ve süreç kaynakları

- `bekle` ve boru hattı aynı çıkış kodu dönüşümünü kullanıyor.
  `ps -kaynak` süreç başına dilim, kullanıcı süresi, ayrılan
  bellek, açık VFS tanıtıcısı ve ağırlık veriyor. `zaman`
  geçen süreyi ve doğrudan beklenen yeni süreçlerin kullanıcı
  süresini ölçerken komutun çıkış kodunu koruyor.
- x86 QEMU C ve öz derleyicide CPU işi sırasıyla
  3.047.750/2.950.938 ve 3.059.125/2.948.885 µs
  gerçek/kullanıcı sürdü. Uyuyan iş 1.299.901/340 ve
  1.282.935/415 µs sürdü. 0, 17, 148, 143 ve geçersiz PID
  için 1 kodları doğrulandı.
- Kullanıcı süresi sıfırlanınca iki kâhin CPU ölçümünde
  kırmızı oldu. Kaynak geri alındı. Ham kayıtlar
  `build/d32-9-qemu.log` ve `build/d32-9-sabotaj.log`.
  Öz derleyici tepe RSS 357.732 KiB, 314.887 IR satırı.

## 10. Kabuk betiği başarımı

- Eski çekirdek 10.000 satırlık betiği 64 KiB dosya sınırında
  iki derleyicide de reddetti. Karşılaştırma tabanı için
  dosya ve plan sınırları genişletildi ve VFS mevcut 64 KiB
  okuma aralığını koruyarak betiği parçalı okudu. 9.997
  atama iki kez çalıştı ve iki değişkenin son değeri doğrulandı.
- Dalga 26 RIP örnekleyicisi C turunda `bm_esit` (36/273),
  öz derleyicide `smp_heap_iade` (206/806) işlevlerini en çok
  örnekledi. Önkoşulu basit satırlar geçici zincir dizisi
  oluşturmadan yürütülüyor. Atama dispatch'te öne alındı.
  Genişletme boş metinleri birleştirirken kopya üretmiyor.
  Son profillerde `bm_esit` C'de ilk 12 dışında ve öz
  derleyicide 36/580, `smp_heap_iade` öz derleyicide 133/580.
- C önce 883.129/919.952/916.315 µs, sonra
  702.641/678.509/679.175 µs. Medyan **%25,9 daha kısa**.
  Öz derleyici önce 2.677.960/2.688.856/2.686.311 µs,
  sonra 1.933.824/1.934.075/1.935.380 µs.
  Medyan **%28,0 daha kısa**. Her ölçüm ayrı QEMU açılışında.
- 10.000 satırlık kapanışsız blok yan etki bırakmadan
  reddedildi. Hızlı yolda noktalı virgül denetimi
  kaldırılınca iki QEMU kâhini zincir sonucunu reddetti.
  Kaynak geri alındı. Ham kayıtlar `build/d32-10-eski.log`,
  `build/d32-10-once.log`, `build/d32-10-sonra.log` ve
  `build/d32-10-sabotaj.log`. Ölçüm kapısında öz derleyici
  357.720 KiB ve 315.299 IR satırı.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum`,
  kaynak `e97006f1`. **240 kapı, 18 dk 30 sn, rc=2**.
  Başlangıçta 31 geçici yol `build` dışına taşındı.
  Ham kayıt `build/d32-ara10.log`, rapor
  `build/d32-ara10-rapor.txt` ve `build/d32-ara10-zaman.tsv`.
- `calistir_bm_x86_surec` iki derleyicide `yazdene.elf`,
  `calistir_bm_x86_disk` ise `mv kopya.txt taşınan.txt`
  sırasında 15 saniyelik protokol sınırına takıldı.
  QMP, çalışan çekirdeği art arda dört kez
  `drivers.ortak.harf_veri.kayit_kodu` içinde örnekledi.
  Uzun Unicode tablosu her hane okumasında baştan
  taranıyordu ve FAT32 tam eşleşmeden önce katlama
  çalıştırıyordu.
- Arama tam eşleşmeye ayrı öncelik veriyor ve ASCII
  önekte ayrılan adları Unicode dönüşümüne sokmuyor.
  Üretilen Unicode tablo kodu artık doğrulanmış sabit
  kayıttan yedi baytı doğrudan okuyor. Birim kapılarının
  tüm Türkçe ve Unicode dönüşüm kâhinleri geçti.
- C ve öz derleyicide üçer `yazma` turu, GPT ve MBR
  yazma matrisleri, altı olumlu ve iki olumsuz FAT32 uzun
  ad araması geçti. Ham kayıtlar `build/d32-ara10-yazma-geri.log`,
  `build/d32-ara10-disk-geri.log` ve `build/d32-ara10-fat-geri.log`.
- Onarılan kaynak `2dbe23be` ile aynı tam takım **240 kapı,
  19 dk 12 sn, rc=0**. Kırmızı kapı, bütçe aşımı veya
  yeni geçici dizin yok. Yük altında öz derleyici tepe
  RSS 358.020 KiB. Ham kayıt `build/d32-ara10-geri.log`,
  rapor `build/d32-ara10-geri-rapor.txt` ve
  `build/d32-ara10-geri-zaman.tsv`.

## 11. ext2 ve ext4 sıralı okuma

- Eski doğrudan okuma C'de 4.079.616, öz derleyicide
  3.817.472 bayttan sonra −5 verdi. QMP'de çekirdek
  yığını yaklaşık 29,3 MB'a ulaşmıştı. Okuma başına geçici
  bölge ve DMA tamponlarının doğru ömrü bu hatayı düzeltti.
  Zaman tabanı bu düzeltmeyle, önbellek ve birleştirme
  eklenmeden alındı.
- Salt okunur x86 ext2/ext4 bağları 16 adet 4 KiB blok
  önbelleği kullanıyor. Bağ nesli değişince eski kayıtlar
  kullanılmıyor. Sıralı fiziksel bloklar tek okumada birleşiyor.
  Delik veya fiziksel kesinti yeni okumayı başlatıyor.

| Dosya sistemi | Derleyici | 64 MiB önce | 64 MiB sonra | NVMe okuma önce → sonra |
|---|---|---:|---:|---:|
| ext2 | C | 134,639 sn | 24,563 sn | 105.476 → 7.693 |
| ext2 | Öz | 217,128 sn | 98,233 sn | 105.476 → 7.693 |
| ext4 | C | 98,892 sn | 17,835 sn | 73.756 → 4.096 |
| ext4 | Öz | 176,401 sn | 79,266 sn | 73.756 → 4.096 |

- Kullanıcı programı 64 MiB'nin bütün baytlarını sınadı.
  `debugfs` SHA-256 ve `e2fsck -fn` konak imajıyla
  eşleşti. Seyrek dosya, EOF ve bulunmayan yol iki
  derleyicide doğrulandı. Okumada en fazla 459.088 bayt
  yığın büyümesi ölçüldü. ext3 regresyonu ve iki mimarinin
  bare-metal yapı paritesi geçti.
- Bitişik okumayı tekrar ayırınca iki birim kâhini
  çıkış 4 verdi. Kaynak geri alındı. Kayıtlar
  `build/d32-11-eski.log`, `build/d32-11-once.log`,
  `build/d32-11-sonra.log`, `build/d32-11-sabotaj.log`
  ve `build/d32-11-ext3-gerileme.log`.

## 12. Kılavuz dizini ve arama

- `kilavuz konular` 46 konu listeliyor. `kilavuz ara`
  başlıkları ve gövdeleri Türkçe harf katlamasıyla tarıyor.
  `kilavuz konu` seçilen başlığı ve Markdown gövdesini gösteriyor.
- Dizin kılavuzdan üretiliyor. UEFI çekirdeği UTF-8 veriyi
  salt okunur bölümden alıyor. Üretici, konu sayısını ve
  SHA-256 özetini doğruluyor. `belge15` kapısı aynı canlı
  arama kâhinini çalıştırıyor.
- C ve öz derleyici QEMU'da liste, büyük harfli arama,
  gövde eşleşmesi, konu atlama ve üç olumsuz komut geçti.
  Gövde araması kaldırılınca iki derleyici de `kilavuz ara pencere`
  adımında rc=1 verdi. Geri alınan kaynakta derleme kapısı
  öz derleyici için 359.972 KiB RSS ve 317.092 IR satırı ölçtü.
  Kayıtlar `build/d32-12-qemu.log`, `build/d32-12-sabotaj.log`
  ve `build/d32-12-olcum-son.log`.

## 13. Düzenleyicide sözdizimi renkleri

- `.kem` dosyaları anahtar sözcük, sayı, metin ve iç içe blok
  yorumlarını renklendiriyor. `.ks` ayrıca değişken başvurularını
  boyuyor. Yatay görünüm UTF-8 karakter sınırlarında kırpılıyor.
  Dikey görünüm satırlar arası yorum ve ham metin durumunu koruyor.
- C ve öz derleyiciyle QMP ekranındaki her piksel beklenen
  renkle karşılaştırıldı. Kaçışlı ve ham metin, Türkçe anahtar
  sözcük, yorum, değişken ve aynı içeriğin düz `.txt` hali geçti.
  Bayt aralıklarını sınayan iki derleyicili birim kapısı da geçti.
- Renk çıkışı beyaza sabitlenince iki konukta 1.286 piksel
  farklı bulundu ve kapı rc=1 verdi. Kaynak geri alındı.
  Kayıtlar `build/d32-13-birim.log`, `build/d32-13-qemu.log`
  ve `build/d32-13-sabotaj.log`.
- Birleşik `belge15` kapısı iki derleyicide 6 programı, 137
  yardım kaydını, kılavuz aramasını ve üç editör ekranını
  doğruladı. Kayıt `build/d32-13-belge.log`.

## 14. Resim döndürme ve aynalama

- `resim dondur` 90, 180 ve 270 derece saat yönünde çalışıyor.
  `resim aynala` yatay ve dikey dönüşümleri destekliyor.
  Kırpma ve küçültme aynı piksel örnekleyicisini kullanıyor.
- İki x86 QEMU çıktısında bağımsız Python matrisi PNG'nin
  RGBA baytlarını ve BMP'nin siyah zeminle birleşen RGB
  baytlarını doğruladı. Geçersiz açı ve yön çıkış 2 verdi
  ve hedef oluşturmadı. Dalga 31 kırpma ve küçültme
  kâhini ile iki derleyicili resim birim kapısı geçti.
- 90 derece eşlemesi 270 dereceyle değiştirilince
  `d90.png` karşılaştırması iki derleyicide rc=1 verdi.
  Kaynak geri alındı. Kayıtlar `build/d32-14-qemu.log`,
  `build/d32-14-sabotaj.log`, `build/d32-14-gerileme.log`
  ve `build/d32-14-birim.log`.

## 15. ARM hesap, PNG ve Yılan paritesi

- ARM `goster` PNG'yi RAMFB ekranına sığdırıyor. RGBA,
  paletli ve 16 bit renk, saydamlık ve 800 pikselden
  640 piksele görüntü küçültme bağımsız piksel modeliyle
  doğrulandı. Geçici çözme belleği çizimden sonra bırakılıyor.
- ARM `yilan` ortak oyun motorunu kullanıyor. Seri Enter,
  ANSI yön tuşları ve Q/Esc gerçek RAMFB pikselleriyle
  sınandı. FAT kâhini ada hesabında `1\n` rekorunu gördü.
  Bora hesabının başlangıç rekoru sıfırdı.
- İki derleyici yetkisiz ext2 PNG okumasını, hatalı CRC'yi,
  girişsiz oyunu ve aygıtsız iki komutu reddetti. Dalga 31
  hesap ve izin regresyonu, `e2fsck -fn`, x86 PNG/Yılan
  regresyonu ve T045 geçti. Öz derleyicinin yapı
  işaretçisi bulgusu C32-001 kaydına alındı.
- PNG piksellerini sıfırlamak ve Yılan yön değişimini
  kaldırmak ayrı sabotajlarda C ve öz derleyici kâhinlerini
  rc=1 ile düşürdü. Sabotajlar ayrı derleme kopyalarına
  uygulandı. Ham kayıtlar `build/d32-15-medya.log`,
  `build/d32-15-arm-kullanici.log`, `build/d32-15-sabotaj.log`
  ve `build/d32-15-x86-{png,rekor}.log`.

## Ara tam takım 15

- `make -k -j10 --output-sync=target test_tumu_olcum` tek
  koşumda **240 kapı, 19 dk 26 sn, rc=0**. Kırmızı kapı,
  bütçe aşımı veya yeni geçici dizin yok. Önce 46 geçici yol
  temizlendi. Derleme ölçümünde öz derleyici tepe RSS
  359.968 KiB. Kılavuz ve düzenleme ekranı kapıları iki
  derleyicide geçti.
- Ham kayıt `build/d32-ara15.log`, rapor
  `build/d32-ara15-rapor.txt` ve
  zaman çizelgesi `build/d32-ara15-zaman.tsv`.

## 16. ARM TCP paritesi

- Etkin bağlantı ve 9001 yankı dinleyicisi pencere ölçeği,
  zaman damgası ve SACK anlaşmasını ortak TCP motorunda
  yapıyor. Alım ve gönderim halkaları 128 KiB. `ag tcp liste`
  ve `ag tcp 1` Reno penceresini, eşiği, uçuşu ve tekrar
  sayısını gösteriyor. Ölçek teklifini kapatıp açmak sonraki
  bağlantılara uygulanıyor.
- İki ARM derlemesinde PAWS eski zaman damgasını reddetti,
  sıra dışı verinin SACK aralığı doğru ilan edildi ve 128 KiB
  pencere görüldü. Reno yavaş başlangıçta 14.600 → 14.602,
  hızlı tekrarda 8.874, kurtarma sonunda 4.494 ve
  kaçınmada 5.954 bayt ölçtü. Tek 300 bayt kayıpta
  SACK'siz tekrar 1.448, SACK'li tekrar 300 bayttı.
- 64 MiB yankının pcap SHA-256 değeri dört kipte eşitti.
  C'de ölçek açık 3,434, kapalı 3,525 sn. Öz derleyicide
  açık 58,969, kapalı 62,748 sn. Sekiz kesitlik konak
  darbeleriyle ölçülen bu senaryo zaman eşiği dayatmıyor.
  Önceki 1 MiB TCP/HTTP, ARM kabuk ve T045 kapıları geçti.
- SACK teklifi kapatıldığında her iki ARM kâhini SYN-ACK
  seçeneklerinde rc=1 verdi. Kaynak bağımsız kopyadaydı.
  Kayıtlar `build/d32-16-qemu-geri.log`, `build/d32-16-buyuk-son.log`,
  `build/d32-16-arm-gerileme.log` ve `build/d32-16-sabotaj.log`.

## 17. Kılavuz örneklerinin kapı kapsamı

- Kılavuzdaki 103 ayrılmış komut örneği 91 kâhine bağlandı.
  Kaynak denetçisi işaretsiz örneği, bozuk kapı yolunu ve
  kapının girdilerinde bulunmayan komutu reddediyor.
  Değişken PID alanında yalnız pozitif sayı eşleşiyor.
- C ve öz derleyicide `belge15`, ilk PID'den sinyal,
  ağırlık ve zaman ölçen süreç kapısı, düzenleyici, disk,
  seri, paket, fsck ve süreç izleme kapıları geçti.
  Yeni `kilavuz_kopya` kapısı 64 MiB USB → SATA kopyası
  için iki FAT32 SHA-256 kontrolünü ve profili yürüttü.
  Konukta C ile 460,2 ms, öz derleyiciyle 1.562,7 ms.
- Kopya kılavuzda örnek işareti silme, komutu değiştirme
  ve yanlış kâhine bağlama sabotajlarının üçü de rc=1
  verdi. Kayıtlar `build/d32-17-sabotaj.log`,
  `build/d32-17-kok.log`, `build/d32-17-ek.log`,
  `build/d32-17-eski.log` ve `build/d32-17-kopya.log`.

## 18. Sabotaj envanteri ve teslim kapıları

| Bölüm | Değiştirilen davranış | Kâhinin yakaladığı sonuç |
|---|---|---|
| 1 · TCP seçenekleri | Gecikmeli ACK'nin sıra koşulu kaldırıldı | C ve öz birim kapısı rc=17, tel kâhini hatalı damga 815 |
| 2 · SACK | Hızlı yeniden iletimde delik sınırı kaldırıldı | İki birim kapısı rc=5 |
| 3 · Reno | Hızlı tekrar dördüncü kopya ACK'ye taşındı | İki birim kapısı rc=5 |
| 4 · ext3 | Günlük geri çekmeleri yoksayıldı | İki QEMU turunda iptal edilmiş içerik göründü |
| 5 · VFS kilidi | Süreç çıkışında kilit bırakma kaldırıldı | İki QEMU turunda dosya meşgul kaldı |
| 6 · FAT32 Unicode | Unicode büyük ve küçük harf yolu kesildi | İki birim kapısı Kiril eşleşmesinde rc=1 |
| 7 · Sinyal | İşleyiciye iletilen numara sıfırlandı | İki QEMU turu SINYAL HATA gördü |
| 8 · Öncelik | Bütün süreçlerin ağırlığı bir oldu | İki QEMU turu 1:4 dilim denetiminde durdu |
| 9 · Süreç süresi | Kullanıcı TSC toplamı sıfırlandı | İki QEMU turu CPU süresini reddetti |
| 10 · Betik | Hızlı yolda noktalı virgül denetimi kaldırıldı | İki QEMU turu zincir çıktısını reddetti |
| 11 · ext okuma | Fiziksel olarak bitişik okumalar ayrıldı | İki birim kâhini rc=4 |
| 12 · Kılavuz | Gövde taraması kaldırıldı | İki QEMU turu gövde eşleşmesinde rc=1 |
| 13 · Düzenleyici | Renkler beyaza sabitlendi | İki QEMU turu 1.286 piksel farkıyla rc=1 |
| 14 · Resim | 90° çıktısı 270° olarak üretildi | İki QEMU turu PNG piksel karşılaştırmasında rc=1 |
| 15 · ARM medya | PNG pikselleri sıfırlandı, Yılan dönüşü ayrı olarak kesildi | İki derleyicide iki ekran kâhini rc=1 |
| 16 · ARM TCP | SYN-ACK SACK teklifi kaldırıldı | İki QEMU turu tel seçeneği denetiminde rc=1 |
| 17 · Kılavuz kapıları | Örnek bağı silindi, komut ve kapı yolu ayrı ayrı değiştirildi | Üç denetim de rc=1 |

Sabotaj kaynakları geri alındı. Bölüm 1, 2, 3 ve 6'nın
iki derleyicili tekrarında sabotajlar aynı çıkış kodunu
verdi. Temiz kaynakla dört birim kapısı tekrar geçti.
Ham kayıt `build/d32-18-birim-sabotaj.log`.

Ayrı sürücü Makefile'ındaki `test-drivers` ve `lint`
geçti. Kayıt `build/d32-18-surucu-lint.log`.

### Ardışık tam takımlar

Aynı `b0c8d50c` kaynak ağacında, geçici dizinler
temizlenerek `make -k -j10 --output-sync=target test_tumu_olcum`
iki kez sırayla çalıştırıldı.

| Koşum | Kapı | Raporlanan duvar süresi | Sonuç |
|---|---:|---:|---|
| 1 | 240 | 19 dk 18 sn | rc=0 |
| 2 | 240 | 18 dk 59 sn | rc=0 |

İki koşumda da bütçe aşımı, kırmızı kapı veya yeni geçici
dizin görülmedi. Öz derleyicinin x86 kabuk ölçümü 359.800
ve 359.940 KiB idi. Ham kayıtlar `build/d32-son18-{1,2}.log`,
raporlar `build/d32-son18-{1,2}-rapor.txt` ve zaman çizelgeleri
`build/d32-son18-{1,2}-zaman.tsv`.

## Ek 1. Nagle ve gecikmeli ACK

x86 `ag tcp nagle ac/kapat` ve `ag tcp gecikmeli ac/kapat`
yeni bağlantıların kipini bağımsız ayarlıyor. Varsayılan iki
kip de açık. İki derleyicinin QEMU pcap kayıtlarında sekiz
bir baytlık yazma ölçüldü. Nagle, yankı veri paketlerini
8'den 2'ye indirdi. Sessiz alıcıda gecikmeli ACK, saf
onayları 8'den 4'e indirdi. Gövde her kipte aynıydı.

Nagle kapatma yok sayılınca iki kâhin ikinci küçük yankıyı
beklediği yerde boş ACK gördü. Gecikmeli ACK zorla
kapatılınca iki kâhin erken onayı yakaladı. Kaynak geri
alındığında iki tur yeniden geçti. Derleme kapısı öz
derleyicide 359.808 KiB ölçtü. Kayıtlar
`build/d32-ek1-qemu-son.log`, `build/d32-ek1-sabotaj.log`
ve `build/d32-ek1-olcum-son.log`.
- Varsayılan TCP kipinde seçenekler, toplu Reno ACK ve
  64 MiB VirtIO aktarım kapısı iki derleyicide yeniden
  geçti. Kayıt `build/d32-ek1-gerileme.log`.

## Ek 2. Süreç ağacının kullanıcı süresi

`zaman` kök beklemesi bittiğinde biten alt süreçlerin ve
canlı alt süreçlerin birikmiş kullanıcı TSC değerlerini
topluyor. Yetimler kök kimliğini koruyor. Başka ağaçtaki
arka plan işi ve önceki ölçümler yeni toplama girmiyor.

C ve öz derleyicide doğrudan yaprak 590.681 ve 612.810 µs,
iki yapraklı ağaç 1.179.781 ve 1.233.764 µs ölçüldü.
Yetim kalan ve ölçüm bitiminde uyuyan alt süreçler de
yaklaşık birer yaprak süresi kattı. Dört vCPU'da iki
derleyici aynı oranları verdi. Her iki derleyicide biten
alt sürecin toplamı ve canlı alt süreç taraması ayrı
sabotajlarla rc=1 verdi. Derleme ve 969 dosyalı T045 geçti.
Kayıtlar `build/d32-ek2-{qemu,smp,sabotaj,olcum-son}.log`.

## Ek 3. ext3 meta veri günlüğü

x86 `bagla ext3-meta` temiz klasik iç JBD bölümlerinde
`kip` ve `sahiplik` için inode tablo blokunu günlüğe alıyor.
İşlem commit eşitlemesinden sonra ana bloka yazılıyor.
Dosya verisi salt okunuyor ve aynı bölümün ikinci bağlantısı
reddediliyor. İki derleyicide 1 ve 4 KiB bloklu NVMe
bölümlerinin sırası 1'den 3'e ilerledi. Ham JBD başlıkları,
inode kip ve sahipliği, dosya baytları ve `e2fsck -fn`
kontrolleri geçti.

Yazım commit öncesinde ve commit sonrasında, ana blok
yazılmadan önce ayrı ayrı kesildi. Her iki derleyicide
kesilince ham inode eski kipteydi. Konak `debugfs journal_run`
ilk kesintide eski kipi korudu, ikinci kesintide yeni kipi
uyguladı. İki imajda da `e2fsck -fn` geçti. Dalga 32'nin
salt okunur ext3 kapısı yeniden geçti. Kayıtlar
`build/d32-ek3-final-normal.log`, `build/d32-ek3-kesinti-{once,sonra}.log`
ve `build/d32-ek3-salt.log`.

İlk derleme ölçümü 362.212 KiB ile 360.816 KiB RSS sınırını
aştı. JBD süper blok doğrulaması paylaşıldı. Kılavuzdan
üretilen yardım kayıtları, aynı içerik ve komut sırasıyla
salt okunur veri bölümüne taşındı. `belge15` gerçek konukta
yardım tablosunu satır satır doğruluyor.
İki `belge15` turunda 137 yardım kaydı eşleşti. Son
derleme ölçümü 360.116 KiB ile geçti. Kayıtlar
`build/d32-ek3-belge.log` ve `build/d32-ek3-final-olcum.log`.

## Ek 4. Kılavuzda Türkçe kök araması

`kilavuz ara --kok` tek sözcük alıyor. İki ek kırpımı ve
Türkçe harf eşlemesiyle 46 başlık ve gövdeden üretilen
kök dizinini tam sözcük üzerinden arıyor. C ve öz derleyici
`pencere`, `pencerelerden` ve `PENCERELERİN` için aynı beş
konuyu buldu. `İşlemcİye` eşleşti ve noktasız I ile yazılan
karşılığı eşleşmedi. Eksik, çok sözcüklü ve parça sorgular
beklenen hatayı verdi. Düz arama ve konu açma geçti.

Ek kırpması kapatılınca iki konukta ilk ekli sorgu rc=1
verdi. Kaynak geri alınınca iki kapı yeniden geçti. Derleme
tepe RSS değeri 360.292 KiB. Kayıtlar
`build/d32-ek4-{sabotaj,son-qemu,olcum2}.log`.

## Ek 5. ARM virtio-sound ile ton

ARM `ton`, x86 ile aynı 48 kHz PCM sentezini kullanıp
virtio-sound çıkışına gönderiyor. QMP aygıt ağacında AC97
bulunmadığı doğrulandı. İki derleyicinin WAV kayıtlarında
750,00 Hz ve 1599,61 Hz ölçüldü. Süreler 249,98 ve
374,98 ms, tepe genlikleri 7.000 ve 6.952 idi. Aralık dışı
ve fazla argümanlar ile aygıtsız konuk beklenen hataları verdi.

PCM ses seviyesi sıfıra zorlandığında konuk başarılı komut
çıktısı verse de WAV kâhini iki derleyicide sessizliği yakaladı.
x86 AC97 ton ve sürücü birim sınaması ile ARM WAV oynatma
gerileme kapısı geçti. Derleme ölçümü 360.600 KiB.
Kayıtlar `build/d32-ek5-arm-son.log`, `build/d32-ek5-sabotaj.log`,
`build/d32-ek5-{x86,birim,arm-medya,olcum}.log`.

## PR dalında son tam takım

`drivers/dalga32-tcp-ext3` güncel `main` üzerinde yalnızca
Dalga 32 değişikliklerini taşıyor. Claude'un görev commit'i
`codex/dalga32` dalında. x86 kilit ve sinyal sarmalayıcıları
mimari çalışma zamanına taşındı. Statik ABI denetiminde 62
çağrı eşleşti. C ve öz derleyicide sinyal ve kilit kapıları
taşıma sonrasında yeniden geçti.

Son tam takımın ilk başlatması uzun çalışma ağacı yolunda
Unix soket sınırına takıldı. Kısa yerel yolda ilk başlatma,
mimari sarmalayıcıların taşınmasından sonra yüzey haritasının
yenilenmesi gerektiğini gösterdi. İki başlatma erken kesildi.
Kısa yolda harita yenilendi ve `calistir_kapi_yuzey` geçti.

`make -k -j10 --output-sync=target test_tumu_olcum` ile
**240 kapı, 19 dk 24 sn, rc=0**. Öz derleyici tepe RSS
360.612 KiB. Sürücü ve lint kapıları geçti, T045 971 dosyada
0 ihlal saydı. Kayıtlar `build/d32-son-ek.log`,
`build/d32-son-ek-rapor.txt`, `build/d32-son-ek-zaman.tsv`
ve `build/d32-son-ek-sonuc.txt`.
