# Dalga 23 · ilerleme

Başlangıç 7 Aralık 2026, 07.40 TRT. Çalışma ağacı `codex/dalga23`.
Taban `e5a7902b`, görev metni `6cf36792`. Konak aarch64, 20 işlemci.
QEMU 8.2.2. ARM konukları için KVM erişimi doğrulandı. x86_64
konukları TCG ile çalışıyor.

`make -j10` ve ölçüm önkoşullarını hazırlayan ayrı derleme rc=0 verdi.

## Bölüm 1 · yük altında QEMU taraması

18 ayrı Python CPU işçisi altında ağ, USB, SMP ve zamanlama
grupları eşzamanlı çalışıyor. Grup içinde kapılar ve tekrarlar
ardışık. Seçilen 24 kapının her biri üç kez ölçülüyor.
Grup üst sınırları sırasıyla 8.088, 6.744, 7.164 ve 3.768 saniye.
Ham günlükler ve koşum başına işçi sayısı `build/dalga23/` altında.

**VARSAYIM** İlk tarama, ağdaki önceki iki aralıklı kapıyı ve
USB, SMP, zamanlama, QMP senaryolarını örnekliyor. Mevcut bütçe
tablosundaki ilgili kapıların tamamını seri olarak üçer kez
çalıştırmanın üst sınırı dört saati aşıyor.

- İlk tarama 72 tur, 70 yeşil karar ve dış sınırla kesilen iki
  açılış ölçümü. Ağ, USB, x86 SMP ve ARM KVM sonuçlarında
  sürücü kâhini kırmızısı görülmedi.
- Ayrık yük ölçümünde açılış C ve self-host için 3/3'er,
  IPv4 parça 3/3 yeşil. Olayı yoksayan sarmalayıcı
  sabotajı rc=1 ve `sakin_tekrar=0` ile yakalandı.
- Tekrar komutu `python3 tests/drivers/dalga23_yuk.py build/dalga23/son`.
  Planın üst sınırı 14.061 sn. Bölüm süresi yaklaşık 49 dk.

## Bölüm 2 · takım süresi

08.29 TRT'de üç ardışık taban koşumu başlatıldı.
Komut `make -k -j10 --output-sync=target test_tumu_olcum`.
Her tur için günlük, süre TSV'si ve rapor `build/dalga23/` altında.
Gereksiz ELF derlemeleri ile imaj yazma ve yeniden okuma işi
inceleniyor. Aday değişiklikler taban koşum alanından ayrı tutuluyor.

- İlk taban koşumu rc=0 verdi. 240 kapı, 20 dk 56 sn ölçülen duvar
  süresi, 18 atlama satırı, 0 bütçe aşımı, 6 bütçesiz kapı ve 0 geçici
  dizin kaydedildi. En uzun kapı TFTP teşhisi (373,8 sn). Kayıplı TCP
  907,1–1.188,6 sn aralığında, disk kapısı 1.148,9–1.256,2 sn
  aralığında koştu. Disk kapısı takımı kapatan son kapıydı.
- İkinci ve üçüncü taban sırasıyla 20 dk 43 sn ve 20 dk 42 sn.
  İki koşum da rc=0, 240 kapı ve 18 atlama satırı.
- Dokuz imaj bayt eşit. C ve self-host ELF isabetleri
  önbelleksiz çıktıyla eşit, bağımlılık değişikliği yeniden
  derleme üretti. Üç sabotaj rc=1 verdi.
- Disk, TFTP teşhisi, kayıplı TCP, USB ağ ve ağ dayanıklılığı
  QEMU kapıları rc=0. Kapı-yüzey, kayıt, seçici ve paylaşım
  denetimleri ile U045 tavanı geçti. Değişiklik sonrası üç
  tam takım koşumu 09.36 TRT'de başlatıldı.
- İlk hızlandırma 17 dk 23 sn, 17 dk 20 sn ve 17 dk 26 sn.
  Üçünde rc=0, 240 kapı ve 18 atlama satırı. 16 dk hedefi için
  PS/2 tekrarları ve ek ağ kâhinleri eşzamanlı çalışacak biçimde
  ayrıldı. Hedefli kapılar geçti. Son üç tam takım ölçümü 10.34
  TRT'de başlatıldı.
- Son zamanlar 967.4, 970.8, 970.1 sn. Üçünde aynı 240 kapı, rc=0 ve 18 atlama satırı.
  Son medyan 970.1 sn, hedef farkı +10.1 sn.
  PS/2 tekrar sabotajı rc=1. Bölüm yaklaşık 2 sa 54 dk sürdü.

## Bölüm 3 · kapı bütçeleri

- Tam takımda eksik olan altı kapıya ve başarıyla ölçülen 28
  takım dışı kapıya bütçe eklendi. Son üç tam takım kaydında sıkı
  rapor rc=0, eksik bütçe ve aşım sıfır.
- Yapay yavaş tarif ölçümünde 1 sn bütçeye karşı 1,254 sn kaydedildi.
  Make rc=0, sıkı rapor rc=3, sağlam tarifin sıkı raporu rc=0.
- Takım dışı UART echo hedefi tek başına da rc=2 verdi. Bağlayıcı
  eski hedefin çekirdek başlangıç sembollerini çözemedi.
- Bütçe, kayıt, yüzey ve seçici kapıları geçti. Bölüm yaklaşık 3 dk.

## Bölüm 4 · yönlendirme ve boru çıkış kodu

- `>`, `>>`, `<` ve üç aşamalı boru tabanda çalıştı. Eksik
  girdi rc=-2, ESP'ye yazma rc=-30 verdi. `bul` ortada rc=2
  verdiğinde son aşama borunun çıkışını yanlışlıkla sıfırlıyordu.
- Kabuk, tüm aşamalar tamamlandıktan sonra sağdaki son başarısız
  aşamanın kodunu bildiriyor. Sonraki sağlıklı boru kodu sıfırlıyor.
- `calistir_bm_x86_boru` C ve self-host ile dört senaryoda
  yeşil. ESP'nin bölüm SHA-256 özeti eşleşti. U045 sıfır.
- Son aşamanın önceki hatayı örtmesi sabotajı derlendi (rc=0)
  ve QEMU kâhininde rc=1 verdi. Bölüm yaklaşık 4 dk.

## Bölüm 5 · betikler ve ortam

- `calistir [-e] betik.ks`, satır başı yorumları, CRLF ve
  son satırı satır sonu baytı olmadan işliyor. `-e`, kabuk
  ve kullanıcı programı hatalarında duruyor.
- `ayarla AD=deger`, `ortam`, `$AD`, `$?` ve yeniden açılışta
  `/ev/.kabukrc` C ve self-host QEMU kâhinlerinde geçti.
  Dosya adı ve boru argümanı genişletmesi de ölçüldü.
- Ortam, çıkış kodu, durma ve açılış profili sabotajları
  derlendi ve ilgili QEMU karşılaştırmasında rc=1 verdi.
  U045 sıfır.
- Ara takım 16 dk 21 sn, 240 kapı, rc=2. Tek kırmızı
  `calistir_bm_x86_belge15`, eksik yardım satırları düzeltildikten
  sonra C ve self-host ile 6 örnek ve 51 komutta geçti.
- Aynı commit'in temiz çalışma ağacındaki tam takım tekrarı
  17 dk 07 sn, rc=0, 241 ölçülen kapı, 18 atlama satırı ve
  sıfır geçici dizin. Ek kayıt, bu ağaçtaki UART merhaba derlemesinden geldi.

## Bölüm 6 · metin araçları

- `wc`, `head -n`, `tail -n`, `sort`, `uniq`, Thompson NFA
  ile `grep` ve satır LCS ile `diff` kullanıcı ELF'leri eklendi.
- Türkçe girdiyle 14 GNU karşılaştırması ve yedi araç hata
  senaryosu gerçek FAT32 diskte geçti. Her iki derleyicide
  tek ve dört vCPU ile altı boru senaryosu yeşil, U045 sıfır.
- 4 KiB çıktı tamponu `wc` komutundaki heap artışını C için
  9.509.680'den 787.008 bayta, self-host için 10.952.528'den
  1.377.264 bayta indirdi. Her araç sabotajı derlendi, QEMU
  kâhini yedisinde rc=1 verdi.
- Kapı-yüzey, ChatGPT köprüsü ve hedefli kapılar geçti. Son
  tek ve dört vCPU kapıları paralel 143,59 sn, bölüm yaklaşık 13 dk.

## Bölüm 7 · dosya araçları

- `find`, `cp -r`, `rm -r`, `df` ve `du` eklendi. FAT32
  zincirleri ve küme sayıları bağımsız disk okuyucusuyla,
  yazma yasakları üç SHA-256 karşılaştırmasıyla sınandı.
- C ve self-host ile RAM sayfaları 0 → 2 → 0. Alanı aşan
  özyinelemeli kopya oluşturduğu hedefi kaldırdı. Kök, çalışma
  dizini, ESP ve yazılabilir yabancı NVMe silme girişimleri reddedildi.
- Altı sabotaj derlendi ve QEMU kâhininde rc=1 verdi. RAM disk
  kapısı 97,78 sn, 55 komutlu belge kapısı 78,86 sn. ARM FAT
  kabuğu TCG/KVM, kapı-yüzey, ChatGPT köprüsü ve U045 geçti.
  Bölüm yaklaşık 9 dk.

## Bölüm 8 · editör

- Esc ya da bir düzenleme hareketi kaydetmeden çıkış onayını
  temizliyor. QMP klavyesi ve GOP piksel kâhini iki yönlü arama,
  geçerli/geçersiz satıra gitme, tek adım geri alma ve kayıtsız
  çıkış uyarısını doğruladı. Son kaydedilen dosya baytları eşleşti.
- `calistir_bm_x86_arac16` C ve self-host ile 3/3 senaryo,
  50,01 sn. `calistir_bm_x86_duzenle` toplam 20/20 QEMU
  açılışı, 201,11 sn. Yedi sabotaj derlendi, her biri piksel
  karşılaştırmasında rc=1 verdi. Bölüm yaklaşık 5 dk.

## Bölüm 9 · iş denetimi

- ELF çağrısında `&`, `isler`, `sonlandir %N` ve `onplan %N`
  eklendi. Arka plan satırı çizilirken yazılan komut ve imleç
  korundu. Canlı ön plan işi QMP klavye olayını aldı.
- C ve self-host ile 20/20 arka plan regresyonu ve iki yeni
  iş denetimi turu geçti, 131,09 sn. C ile dört vCPU turu da yeşil.
- Altı sabotaj derlendi ve QEMU'da rc=1 verdi. Belge kapısı
  57 komut, U045 sıfır. Boru ölçümü 118,79 sn, yeni bütçe
  179 sn. Bölüm yaklaşık 10 dk.

## Bölüm 10 · FAT32 uzun adlar

- İki FAT32 yazıcısı görünen 8.3 biçimli adları ve ham kısa
  adları birlikte koruyor. Türkçe adlar UTF-16LE baytlarına,
  sağlama değerlerine ve küme sınırındaki sıraya kadar doğrulandı.
- Altı uzun ad ve bir kısa ad C ve self-host ile yeniden
  açılışta okundu. `fsck.fat -nl` temiz. `mdir` kurulu olmadığı
  için Linux listelemesi `fsck.fat` ile ölçüldü.
- Üç sabotaj derlendi ve QEMU'da rc=1 verdi. RAM disk, ARM FAT32,
  üç FAT sürücü testi, kapı-yüzey, ChatGPT köprüsü ve U045 geçti.
- RAM disk kapısı 111,48 sn. Sıkı hedefli raporda bütçe aşımı
  ve eksik bütçe sıfır. Ara takımın erken iki `kabuk14` hatası
  eski yardım beklentisinden geldi. Düzeltilen tek ve dört vCPU
  kapılarında iki derleyiciyle 22/22 tur geçti.
- İlk ara takım 16 dk 52 sn, 240 kapı, 18 atlama satırı.
  Yalnız bu iki kapı kırmızı, sıkı bütçe raporu rc=0.
  Düzeltilmiş commit'in ayrı ağaçtaki tam takım tekrarı 17 dk 19 sn,
  241 kapı, rc=0, 18 atlama satırı ve sıfır geçici dizin. Sıkı bütçe rc=0.
  Bölüm ilk ara takım dahil yaklaşık 26 dk.

## Bölüm 11 · HTTP istemcisi

- Beş yönlendirme izlendi, altıncı yönlendirme yanıtı reddedildi.
  Başlık ve gövde zaman aşımı `-110`. Yarım gövde önceden
  indirilen dosyayı değiştirmedi.
- Yerel Python HTTP/1.1 sunucusuyla 1.049.289 bayt sabit uzunluklu
  dosya ve 8 MiB parçalı aktarımın SHA-256 özetleri eşleşti.
  Parçalı gövde PCAP'ten de doğrulandı.
- C ve self-host HTTP kapısı 139,97 sn. Sıkı bütçe, kapı-yüzey
  ve U045 geçti. Beş sabotaj derlendi, QEMU'da rc=1 verdi.
  Bölüm yaklaşık 6 dk.

## Bölüm 12 · HTTP sunucusu

- `sunucu http /ev`, QEMU hostfwd üzerinden `curl` ile 8080
  portunda doğrulandı. Dizin listesi, Türkçe dosya, 404 ve
  bozuk yollara 403, 8 MiB gövde ve Ctrl+C iki derleyicide geçti.
- Sunucu yüzde kodlu yolu UTF-8 baytları olarak çözüyor.
  Bölümün beş sabotajı derlendi ve QEMU'da rc=1 verdi.
- HTTP kapısı 179,76 sn, belge kapısı 58,56 sn. Sıkı bütçe,
  ChatGPT köprüsü, kapı-yüzey ve U045 geçti. Bölüm yaklaşık 8 dk.

## Bölüm 13 · TCP verimi

- Ölçekli 64 MiB aktarım e1000'de 1,10–1,14'ten 4,42 MiB/s'ye,
  virtio-net'te 1,09'dan 4,25–4,33 MiB/s'ye çıktı. e1000 TX/RX
  bildirimleri yaklaşık 46 bin/46 binden 1.548/1.501'e düştü.
  TCP seçenekleri, pencere, PCAP SHA-256 ve ölçümde sabit heap geçti.
- C/self kayıp kapısı, üç tek başına tekrar ve düzeltmeden sonraki
  koşum geçti. Aynı grupta kopya ACK ve tam ACK sırası doğrulandı.
  Beş konuk sabotajı ve bir gerçek PCAP örtüşme sabotajı rc=1 verdi.
- NIC matrisi, USB ağ, temel TCP, IPv4 parçaları, HTTP ve U045 geçti.
  Paralel TCP seçenek kapısı 51,88 sn, HTTP tekrar kapısı 118,39 sn.
  Bölüm yaklaşık 31 dk.

## Bölüm 14 · DNS ve IPv4 sınırları

- TTL 4 ve 0, yedi bozuk DNS yanıtı, üç denemeli zaman aşımı
  ve yedek sunucu tel kaydıyla doğrulandı. IPv4 12.288 bayt sınırı,
  dört parçalama yuvası ve 128 tohumlu bozuk çerçeve C/self geçti.
- Ortak IPv4 başlığı artık ayrılmış bayrağı reddediyor.
  Altı gerçek QEMU sabotajı rc=1. Parça kapısı 57,39 sn,
  UDP/DNS kapısı 91,82 sn. U045 ve sıkı bütçe geçti.
  Bölüm yaklaşık 4 dk.

## Bölüm 15 · FAT32 güç kesintisi

- x86 `/ev`, ayrılmış sektörlere küçük yazımların meta veri
  günlüğünü kaydediyor ve geçerli günlüğü açılışta yeniden
  yürütüyor. Kapsam ve yazma sırası bulgular dosyasında.
- 23015 tohumuyla C ve self-host için 20'şer QEMU `SIGKILL`
  uygulandı. Son koşumda iki derlemede de 18 eski ve 2 yeni dosya bütünü
  doğrulandı, FAT kopyalarının ayrıştığı kesimde de `fsck.fat -n`
  rc=0 verdi. Döngüler sırasıyla 69,77 ve 73,97 sn sürdü.
- İlk ara takım 17 dk 48 sn, 240 kapı, rc=2. FAT32'nin
  yabancı kirli biti, IR paritesi (C23-001), e1000 DMA sayımı
  ve TCP küçük pencere bildirimi düzeltildi. Altı kırmızı kapı
  tekrar geçti. Disk ve U045 tekrarları da yeşil. Sıkı bütçe rc=0.
- İki QEMU sabotajı ve dört birim sabotajı rc=1 verdi.
  Bu oturumda Bölüm 15 yaklaşık 30 dk sürdü.
- İlk ayrı tekrar ağacı QMP soket yolu sınırını aştı. Kısa
  yolda TFTP aktarımı iki derleyicide geçti. Teşhis alt kapısının
  seri istemi bekleme yarışı düzeltildi ve C/self-host için
  ayrı komutla üçer tekrar geçti.
- Kısa yoldaki tam takım 18 dk, 240 kapı. İki kırmızıdan
  diğeri FAT kopyalarının ayrıştığı aralığı kaçıran kesinti
  kâhiniydi. Mevcut 20 tohumlu kesime, ayrışmayı imajdan
  görüp süreci öldüren bir kesim eklendi. C ve self-host
  üçer ayrı tekrarda temiz. Günlük sabotajı yeni kesimde rc=1.

## Bölüm 16 · büyük dosya ve çok aygıt

- x86 dosya akışı sınırı 64 MiB oldu. C ve self-host ile AHCI,
  NVMe ve USB BOT üzerinde 67.108.864 bayt yazıldı ve yeniden
  açılışta okundu. QMP sayaçları, SHA-256, FAT kopyaları,
  FSInfo ve `fsck.fat` üç diskte geçti.
- AHCI ve NVMe akışları aynı konukta birlikte açık tutuldu.
  16 KiB parçalar dönüşümlü işlendi. Yayım çağrıları sırayla
  tamamlandı. 64 MiB + 1 bayt isteği `-22` döndürdü.
- Eski 16 MiB tavanına dönüş ve NVMe içeriğine AHCI etiketi
  yazma sabotajları derlendi. İkisinde de gerçek QEMU kapısı rc=1.
- Birleşik disk kapısı 204,87 sn'de geçti. %20 payla bütçe
  246 sn. Bellek çerçevesi, C/self-host IR, belge, U045 ve
  kapı-yüzey denetimleri geçti. Bölüm yaklaşık 10 dk sürdü.

## Bölüm 17 · USB sıcak takma ve çıkarma

- QMP ile klavye, fare ve depo takma/çıkarma C ve self-host
  ile geçti. Konuk fare hareketinin `dx=12` olduğunu doğruladı.
- Depo sökülürken açık dosya `-5` verdi. Aynı medya yeniden
  bağlanınca eski tanımlayıcı yine `-5`, yeni tanımlayıcı
  beklenen baytları verdi. Etkin `READ(10)` sırasında çıkarma
  kapısı da ayrı açılışta geçti.
- İki sabotaj derlendi ve QEMU'da rc=1 verdi. Kapı 30,45 sn.
  Kapı-yüzey ve U045 geçti. Bölüm yaklaşık 12 dk sürdü.

## Bölüm 18 · USB hub topolojileri

- USB matrisine qemu-xhci ve nec-usb-xhci için iki seviyeli,
  iç hub'ın arkasında dört aygıtlı koşum eklendi. İki derleyici
  24/24 matris hücresini geçti.
- QEMU ve konuk ağacı eşleşti. Fare çıkarılınca yalnız o port
  kayboldu. Kardeş depodaki FAT32 dosyası okunabildi.
- Alt aygıt temizliğini atlayan derleme QEMU'da rc=1 verdi.
  Matris 49,40 sn, hub kapısı 40,54 sn. Sıcak takma, U045,
  kapı-yüzey ve sıkı bütçe geçti. Bölüm yaklaşık 6 dk sürdü.

## Bölüm 19 · GOP renk biçimleri ve konsol geçmişi

- C ve self-host QEMU'da 800×600 ve 1280×800 BGRX ekran
  görüntülerini birebir doğruladı. Shift+PgUp/PgDn geçmişi
  dolaştı, 64 satırlık sınır korundu ve yazmaya başlayınca
  canlı istem geri geldi. Seri çıktı aynı baytları verdi.
- QEMU RAMFB 800×600 RGBX kipinde fiziksel piksel baytları,
  arka plan ve kırmızı hata satırı ekran kâhiniyle eşleşti.
  RGBX/BGRX denetimi ve geçmiş halkası birim testleri iki
  derleyicide geçti.
- Kayıtlı geçmiş tuşu, kırmızı etiket ve RGBX glif dönüşümü
  ayrı ayrı kaldırıldı. Üç QEMU koşumu rc=1 verdi. Erken GOP
  ve 42/42 bare-metal parite geçti. U045 artışı ve C uyarısı
  sıfır. Birleşik GOP kapısı 73 sn içinde tamamlandı.

## Bölüm 20 · Bölge bloğu büyümesinin kökü

- C ve self-host, üç ayırıcı/eşik birleşiminde 150 ve 300
  tur ölçüldü. Tembel ilk blok ve 512 KiB eşik 150 turda
  beş ek blok aldı. 300 turda C sekiz, self-host dokuz ek
  blok aldı. İlk tahliye sonrası etkin bölgede yaklaşık
  5–6 KiB veri yaşadı. Küresel bölge ve fiziksel çerçeve
  sayısı sabit kaldı.
- 128 KiB adayı 12 heap kapısı ve açılışı geçti. Geniş
  koşumda büyük ELF kapısı self-host'ta kırıldı. Üç tekil
  tekrarda aynı hata görüldü. Boştaki tahliye hedefi bir
  64 KiB blok daha istedi. Aday ayrı çalışma ağacında
  elendi, yalnız kök raporu eklendi.
- Üretim yapılandırmasıyla ara tam takım 240/240 geçti
  ve geçici dizin kalmadı. Eşzamanlı aday koşumu ilk açılış
  ölçümünde çekişme yarattı. 673 sn sonra sessiz yeniden
  ölçüm geçti. Toplam 25 dk 22 sn ve sıkı raporda açılış
  bütçesi aşıldı. Disk kapısı 232,38 sn, GOP 71,09 sn.

## Bölüm 21 · ARM kabuk envanteri

- ARM `virt`, KVM ve GICv3 üzerinde C ve self-host
  çekirdekleriyle aynı 38 komut koşuldu. Konuk süreleri
  1,108 sn ve 1,083 sn.
- 4–6, 8 ve 9'daki komut ailelerinin eksikleri ile 7'deki
  temel dosya işlemleri ve 10'daki FAT32 uzun ad desteği
  bulgu tablosunda kayıtlı. Türkçe iki dosya, çakışan
  8.3 takma adları ve `fsck.fat` iki imajda doğrulandı.

## Bölüm 22 · ARM kabuk paritesi

- ARM ve x86 artık ortam, boru ayrıştırma ve ağaç komutlarını
  paylaşıyor. ARM seri kabuğunda yönlendirme, üç aşamalı
  boru, betik ve yedi metin aracı doğrulandı. `/ev/.kabukrc`
  açılışta okundu. ARM dosya/boru sınırı 64 KiB.
- Seri düzenleyici ortak UTF-8 tamponu ve düzenleme
  işlemleriyle arama, satıra gitme, geri alma, kaydetme
  ve çıkış uyarısı verdi. Arka plan betikleri her satırda
  UART'a sıra verdi. Başlayan betik iptal edildi ve
  arka plan çıktısı `onplan` çağrısına kadar saklandı.
- C ve self-host KVM kabukları 1,06/1,11 sn sürdü.
  GNU araçları, FAT, FSInfo, `fsck.fat` ve ESP özeti
  eşleşti. Yedi sabotajın her biri rc=1. ARM ağ ve FAT
  kapıları, x86 borusu, 42/42 bare-metal parite, U045
  ve sıkı süre raporları geçti.

## Bölüm 23 · Kullanıcı kılavuzu

- `belgeler/KEMGU_OS_Kullanici_Kilavuzu.md` x86 ve ARM
  konsollarını, dosyaları, yönlendirmeyi, betikleri,
  düzenleyiciyi, iş denetimini ve yerel HTTP kullanımını
  anlatıyor. Kılavuzdaki 36 komut, yedi gerçek QEMU
  kapısındaki komutlarla ve kâhin bağlantılarıyla eşleştirildi.

## Bölüm 24 · Sabotaj envanteri

- Bulgularda 85 sabotaj ve karşı ölçüm tek tabloda toplandı.
  Her satırda bölüm, kapı, yapılan değişiklik, kâhinin
  yakaladığı sonuç ve çıkış durumu yer alıyor.

## Bölüm 25 · Regresyon

- İki ardışık sıkı tam takım 240/240 kapı geçti. 19 dk 24 sn
  ve 18 dk 56 sn. Takım ve bütçe raporları rc=0, geçici dizin yok.
- Bölüm 1 yük taraması, 18 CPU işçisiyle 75 karar verdi. 32 dk
  14 sn, 73 yeşil ve 2 kırmızı. Altı açılış ilk örnekte sınırın
  altında. ARM üst bellek alt senaryosunda 30 atlama satırı.
- Güç kâhini PS/2 tuş tüketimini bekliyor. Kayıplı TCP sürücüsü,
  önünde onaysız veri olan yeni kesitle RTT ölçmüyor. İki derleyiciyle
  üç TCP sürücü testi geçti. Eski RTT seçimi regresyon testinde rc=19.
- Her iki düzeltme de üçer tekil ve 18 işçiyle üçer tekrarda geçti.
  Güç tekil 36,67–37,06 sn, yüklü 45,25–50,64 sn. TCP tekil
  145,78–155,21 sn, yüklü 150,59–164,39 sn. U045 sıfır, C uyarısı
  sıfır, kapı bütçe, kayıt ve yüzey denetimleri geçti. Bölüm 90 dk sürdü.

## Bölüm 26 · Teslim

- Bölüm 1–25 ölçümleri, yeniden çalıştırma komutları ve bozma
  sonuçları ilerleme ile bulgular dosyalarında toplandı.
- C23-001 x86 yapı okuması ve C23-002 birleşik ARM boş dizi
  ataması, derleyici komutları ve sonuçlarıyla kayda geçirildi.
- `git diff --check origin/main` ve bağımsız sürücü alt makefile'ı
  geçti. Bu noktadaki 89 dosya yolu aşağıdaki teslim kapsamına uyuyor.
  Taslak PR ek havuz ve son doğrulama bittiğinde açılacak.

## Ek 1 · Yerel paket deposu

- `paket guncelle ./depo` ile ağ aygıtı olmadan listeleme,
  kurulum, çalıştırma ve kaldırma C ile self-host'ta geçti.
  Kurulu kayıt yeniden açılışta okundu. Kaynak dosyalar,
  SHA-256, geçici dosyalar ve `fsck.fat` doğrulandı.
- Aynı boyda, yanlış özetli paket reddedildi. Yerel özet
  denetimi kaldırılınca kâhin kurulumun gerçekleştiğini yakaladı
  ve rc=1 verdi. Birleşik çevrimdışı ve HTTP kapısı 52,18 sn.
  Kılavuza QEMU'da koşulan beş komut eklendi.

## Ek 2 · SNTP ve RTC

- Konaktaki Python eşiyle açılış ve elle eşitleme C ve
  self-host'ta geçti. Yanlış eşleştirme damgası `-110` verdi,
  RTC olağan ilerledi. Geçerli yanıt CMOS'u ayarladı. QMP RTC,
  `saat.elf` ve tel damgaları aynı sonucu verdi.
- RTC yazımını atlayan çekirdek kâhinde rc=1 verdi. İki
  derleyicinin kapısı 20,36 sn, sıkı süre raporu yeşil.

## Ek 3 · Çok çekirdekli kullanıcı süreçleri

- Dört canlı kullanıcı süreci QMP ile tek ve dört vCPU'da
  ölçüldü. Jain 0,9991 ve 1,0000. Dört vCPU hızlanması C'de
  3,753×, self-host'ta 3,790×. Sonuçlar ve CPL3/CR3 geçti.
- Bir sürece dört sırada bir dilim veren gerçek çekirdek
  sabotajı 0,8622 ile rc=1. İki kapı parçası toplam 100,71 sn.

## Ek 4 · Satır düzenleme ve geçmiş arama

- Ctrl+A/E/K ve artımlı ters Ctrl+R araması artık x86 kabuğunda
  var. USB ve PS/2'yle C ve self-host dört pozitif koşumu
  geçti. QMP ekranı yeni/eski eşleşmeyi ve eşleşme yok satırını
  doğruladı. Esc taslağı geri verir, eşleşmesiz Enter bekler.
- Türkçe UTF-8 birim testi ve geçmiş kalıcılığı geçti. Dört
  kısayolun ayrı sabotajı QEMU kâhininde rc=1. Kapı 55,89 sn.
- Erken GOP 60,60 sn, bare-metal IR paritesi 42/42, U045 sıfır.

## Ek 5 · Self-host açılış süresi

- Beşer OVMF açılışından üç sessiz host medyanı 643,7 / 644,7 /
  646,2 ms. 650 ms kapısı ve sıkı süre raporu üçünde de rc=0.
  Tabanın ortanca medyanı 724,0 ms, teslimde 644,7 ms.
- Ağ tamponlarını toplu sıfırlama, hizalı DMA kopyalama,
  FAT32 ön okuması, GOP dolgusu ve xHCI beklerken sabit disk
  hazırlığı ölçüldü. USB2'nin 100 ms bağlantı koşulu sürüyor.
  Örtüşme kaldırıldığında 664,7 ms ve rc=1.
- C23-003 C bootstrap referans çağrısında T001 verdi. Ön
  okumaya başlangıç LBA'sı geçirilince bare-metal parite 42/42.
- QMP ilk FAT32 günlük başlığını AÇIK, açılış kaydı bittiğinde
  TEMİZ gördü. Erken TEMİZ sabotajı rc=1. Son kodla 21'er
  SIGKILL, yeniden açılış ve `fsck.fat` C ve self-host'ta geçti.
  USB matrisi, GOP, NTP, blok ve RAM disk kapıları da geçti.

## Son regresyon

- İlk teslim koşumunda iki bağımsız beklenti güncellendi.
  Mimari belgesindeki paket yardımı yerel dizin seçeneğini
  içeriyor. MMIO denetimi xHCI'nin gerçek bekleme döngüsünü
  taşıyan `bd_xsur_ortak` işlevini izliyor.
- Belge yeniden C ve self-host ile altı kaynak ve 57 komutu,
  MMIO kapısı iki derleyicide dokuz bekleme döngüsünü geçti.
  Süreler 72 ve 11 sn, sıkı süre raporu rc=0.
- Son `ZAMAN_BUTCE_SIKI=1 make -k -j10 --output-sync=target test_tumu_olcum`
  koşumu 18 dk 55 sn'de 240 kapıyla geçti. Takım ve bütçe rc=0.
  Platforma bağlı 18 atlama satırı kaydedildi. Geçici dizin sıfır.
