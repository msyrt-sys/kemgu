# Dalga 30 ilerlemesi

## 1. DHCP sunucusu

- `ag dhcp sunucu <ilk-ip> <saniye>` statik IPv4 arayüzünde 16 adreslik
  havuz açar. Sunucu teklif, kira, yenileme ve bırakmayı işler. Havuzun
  alt ağda kalması, yayın adresini ve sunucuyu içermemesi denetlenir.
- `dhcp_sunucu_test.kem` kesik seçenekleri, yabancı sunucu kimliğini,
  adres çakışmasını ve kira bitiminde havuzun yeniden kullanımını sınadı.
- C ve self-host QEMU turları ayrı UNIX Ethernet hatlarında iki KEMGU
  konuğuyla DORA ve tekil adresli yenilemeyi doğruladı. Bağımsız Python
  istemcisi OFFER, NAK ve ACK alanlarını doğruladı.
- Tekil DHCPREQUEST kabulü kapatılınca iki QEMU kapısı üçüncü pakette
  ACK yerine NAK gördü ve kırmızıya döndü. Kaynak geri alındı.

## 2. Özyinelemesiz DNS sunucusu

- `ag dns sunucu <dosya>` her satırda `ad A IPv4` veya `ad AAAA IPv6`
  biçiminde en çok 16 kayıt yükler. Hatalı yenileme etkin tabloyu korur.
- İki derleyicinin QEMU konuğunda yerel Python istemcisi A, AAAA,
  büyük/küçük harf, EDNS, NODATA ve NXDOMAIN yanıtlarını doğruladı.
  Birim kapısı kesik ve çok sorulu istekleri de sınadı.
- Sabotajda RA biti açılınca iki QEMU turu da `0x8500` yerine
  `0x8580` gördü ve kırmızıya döndü. Kaynak geri alındı.

## 3. HTTP betik uçları

- `sunucu http <dizin> --cgi <betik-dizini>` etkinleştirildiğinde
  `/cgi/<ad>.ks` seçilen dizindeki betiğin `echo` ve `bekle` satırlarını
  işler. Betik girişi 8 KiB, çıktı 4 KiB ve yürütme bütçesi 1 saniyedir.
  CGI etkin sunucu yazma isteğini reddeder.
- Python HTTP istemcisi iki QEMU turunda betik çıktısını, statik dosyayı,
  eksik/geçersiz betiği ve 403, 413, 500, 504 yanıtlarını doğruladı.
- Çıktı sınırı 8 KiB'a çıkarılınca iki QEMU turu da uzun betiğin
  413 yerine 200 ve 4098 bayt döndürdüğünü yakaladı. Kaynak geri alındı.

## 4. ISO9660 salt okunur bağlama

- `bagla iso <AHCI-port> /mnt/<ad>` gerçek QEMU AHCI CD-ROM'unda ATAPI
  READ CAPACITY(10) ve READ(12) kullanır. ISO9660 birincil dizinlerini ve
  tek parçalı dosyaları okur. Joliet ve Rock Ridge bu bölümde kapalıdır.
- C ve self-host QEMU turları `xorriso` ile üretilen iki düzeyde dizin
  adlarını, birden çok bloktaki dosya baytlarını, olmayan yolu ve salt
  okunur bağlamayı doğruladı. Ortak VFS değişikliğinden sonra ARM açılış
  kapısı da geçti.
- Birim blok sayısının iki endian kopyasını karşılaştıran denetim
  kaldırılınca iki QEMU turu bozuk ISO'yu bağladı ve kâhin reddetti.
  Saf sürücü kapısı ayrıca kısa dizin kaydını reddetti. Kaynak geri alındı.

## 5. ZIP okuma

- `arsiv liste` ve `arsiv ac`, ZIP merkez dizininden saklı ve deflate
  girdileri okur. Dalga 28'in DEFLATE okuyucusu gzip ile paylaşılır.
  Yerel başlıklar, veri tanımlayıcıları, adlar, boyutlar ve CRC32 ilk
  dosya yazılmadan önce denetlenir.
- C ve self-host QEMU'da `unzip -l` dizini ve `unzip -p` baytları konuk
  FAT çıktısıyla eşleşti. Python'un konumsuz akışa yazdığı veri
  tanımlayıcılı arşiv de açıldı.
- Saklı dosya CRC32 denetimi kaldırılınca iki kapı da bozuk arşivin
  hata vermeden yazıldığını yakaladı. Kaynak geri alındı.

## 6. FAT12 ve FAT16 okuma

- `bagla fat <aygıt-veya-bölüm> /mnt/<ad>` FAT12 veya FAT16 biçimini
  küme sayısından belirler. Sabit kök dizin, alt dizinler, küme zinciri
  ve boş alan hesabı VFS üzerinden okunur. Bağlama salt okunurdur.
- Python 1,44 MiB disket ve 8 MiB FAT16 bölüm imajı üretti.
  `fsck.fat -n` ikisini de kabul etti. Her iki derleyicinin QEMU
  konuğunda disket imajı USB blok aygıtında, FAT16 bölümü NVMe'de
  bağlandı. Alt dizin, birden çok kümeye yayılan içerik ve yazma reddi
  doğrulandı.
- FAT12'nin sektör sınırındaki tek numaralı girişinde bit kaydırma
  kaldırılınca iki QEMU kapısı dosya zincirini reddetti. Kaynak geri alındı.

## 7. USB CDC-ECM ağ aygıtı

- Mevcut CDC-ECM yolunda `ag ayarla` ile verilen statik IPv4 ayarı,
  aynı MAC adresli USB ağ aygıtı çıkarılıp takıldığında geri yüklenir.
  Sökülüyken IPv4 temizlenir ve statik kip DHCP başlatmaz.
- Gerçek `usb-net` ile iki derleyicide DHCP adresi, `ping` ve `indir`
  doğrulandı. Konak Ethernet eşi yereldi. Pcap paketleri ve konuk
  diskinin `fsck.fat` sonucu ile indirilen 8192 bayt eşleşti.
- Statik ayarı geri yükleyen koşul etkisiz bırakılınca iki konuk da
  yeniden takılan aygıtta 0.0.0.0 gösterdi. Kaynak geri alındı.

## 8. Dört sanal konsol

- Alt+F1–F4 ayrı ortam, çalışma dizini, işlevler, etkileşimli satır ve
  komut geçmişi ile ayrı ekran ve kaydırma konumu seçer. Yeni konsol
  ilk geçişte kurulur. İlk konsolun kalıcı geçmiş dosyası korunur.
- C ve self-host QEMU turlarında QMP tuşları dört konsolu açtı.
  Her konsolda farklı değişken ve geçmiş komutu çalıştı. Birinci
  konsola dönünce QMP ekranı kaydırılmış kareyle piksel piksel eşleşti.
- Geçişte önceki ortam taşınınca iki kapı da yeni konsolda `AD=bir`
  sızıntısı gördü. Kaynak geri alındı. Derleyici bulgusu C30-001.

## 9. Kabuk dizileri

- `d=(a b c)`, `${d[1]}`, `${#d[@]}` ve `${d[@]}` desteklenir.
  `için ... içinde ${d[@]}` öğeleri ayrı ayrı dolaşır. Boş dizi
  döngüye öğe vermez ve aralık dışı indeks boş metin döndürür.
- C ve self-host x86 QEMU turları geçerli betiği ve eksik kapanışlı
  atamanın hata kodunu doğruladı.
- Döngüde yalnız ilk öğe bırakılınca iki kapı da `b` ve `c` adımlarının
  eksildiğini gördü. Kaynak geri alındı.

## 10. İşlev dönüşü ve kabuk tuzakları

- `dön N` işlevin kalan adımlarını durdurur ve 0–255 durum kodunu
  `$?` ile çağırana bırakır. İç içe işlev çağrıları da sınandı.
- `tuzak INT <komut>` Ctrl+C anında, `tuzak CIKIS <komut>` kapanışta
  komutu çalıştırır. `-` mevcut tuzağı kaldırır. INT tuzağı kesilme
  durumunu görür ve işleyici çıkınca önceki durum geri yüklenir.
- C ve self-host QEMU turlarında INT, CIKIS, geçersiz tuzak türü ve
  işlev dışı `dön` doğrulandı. Erken dönüş bozularak iki kapıda da
  atlanması gereken satırların çalıştığı gösterildi. Kaynak geri alındı.

## 11. Dosyadan `oku` döngüsü

- `iken oku satir { ... } < dosya` 4 KiB parçalar halinde okur. Tek
  satırlık ve çok satırlı gövdeleri, boş satırı, CRLF'yi ve son LF'si
  olmayan satırı işler. Geçersiz yönlendirme ve 4096 baytı aşan satır
  hata verir.
- C ve self-host QEMU kapıları parça sınırına denk gelen CRLF dahil
  bu durumları doğruladı. Son LF'si olmayan satırın yürütülmesi
  kaldırılınca iki konuk da son satırı atladı. Kaynak geri alındı.

## 12. SHA-256, MD5 ve Base64

- `ozet sha256|md5 <dosya>` özet satırı üretir. `base64 kodla|coz
  <dosya> [hedef]` baytlarla çalışır ve yazmadan önce dolguyu denetler.
  Komutlar mevcut kabuk dosya okuma sınırını kullanır (64 KiB).
- C ve self-host QEMU turlarında boş ve ikili dosya özetleri `sha256sum`
  ve `md5sum` ile eşleşti. Base64 çıktısı ve çözülen FAT dosyası GNU
  `base64` ile eşleşti. Hatalı dolguda hedef oluşmadı.
- İlk SHA-256 tur sabiti değişince iki kâhin de ilk özeti reddetti.
  Kaynak geri alındı.

## 13. Takvim ve tarih

- `takvim [ay yıl]` RTC'nin bugünü ile Pazartesi başlangıçlı ay
  görünümünü üretir. `tarih -I` ve `tarih +biçim` yıl, ay, gün, saat,
  dakika, saniye ve yüzde alanlarını destekler.
- C ve self-host QEMU turları Python `calendar` ile artık yıl 2024'ü,
  artık yıl olmayan 2100'ü, bugünün işaretini ve biçim hatasını doğruladı.
  İlk haftanın başlangıcı bir gün kaydırılınca iki kapı da kırmızıya
  döndü. Kaynak geri alındı.

## 14. `bul` dosya süzgeçleri

- `bul <yol> -tip f|d -boyut [+-]bayt -yeni <dosya>` seçenekleri
  birlikte veya ayrı çalışır. Karşılaştırma ext2 inode ve FAT dizin
  zamanını ortak saniye gösterimine çevirir.
- C ve self-host x86 QEMU turlarında ext2 ağacının sonuçları
  `debugfs` ile çıkarılan aynı ağaca uygulanan GNU `find` ile eşleşti.
  Geçersiz tür ve eksik referans reddedildi. `-yeni` karşılaştırması
  ters çevrilince iki kapı da eski dosyayı döndürerek kırmızı yandı.
  Kaynak geri alındı.

## 15. ARM IPv6

- ARM virtio-net üzerinden `ag adres` bağlantı-yerel adresi açar ve RS
  yollar. Geçerli /64 RA, DAD ve adres ömrü izlenir. `ping6` aynı
  bağlantıdaki komşuya ND ve Echo çalıştırır.
- C ve self-host AArch64 QEMU turları bağımsız Python eşi ve pcap ile
  RS, NS/NA, yanlış atlama sınırı, /63 reddi, DAD çakışması, SLAAC adresi
  ve hatalı yankı kimliğini doğruladı. Kimlik eşitliği tersine
  çevrilince iki geçerli yankı zaman aşımına uğradı. Kaynak geri alındı.

## 16. ARM ses ve çizim

- `cal` ARM'da modern virtio-sound MMIO çıkışından 8 veya 16 bit PCM
  WAV çalar. Çalma DMA'sı aygıt sıfırlanıp kuyruğu bırakınca iade edilir.
  `ekran ciz` RAMFB'ye x86 örneğiyle aynı çizim yordamını uygular.
- İki derleyicide RAMFB'nin 128×112 bölgesi bağımsız Python modeliyle
  piksel piksel eşleşti. QEMU WAV kaydı 1500 Hz ve %75 düzeyde 4500
  tepe genliği verdi. Bozuk WAV, geçersiz düzey ve aygıtsız açılış
  denetlendi. Ortak yordamın x86 çizim kapısı iki derleyicide yeşil.
- PCM örnekleri sıfırlanınca WAV çıkışı, çizgi rengi bir bit
  değişince piksel karşılaştırması iki derleyicide kırmızı oldu.
  Kaynaklar geri alındı. QEMU'nun WAV arka ucu giriş sesi açamadı
  uyarısı verdi. Kapı çıkış sinyalini ölçer.

## 17. Kullanıcı kılavuzu

- Ağ sunucuları, depolama, kabuk, araçlar ve ARM örnekleri kullanıcı
  kılavuzuna eklendi. İşaretli 15 Dalga 30 komut bloğu gerçek QEMU
  kâhini girdileriyle eşlendi. `yardim` tablosu kılavuzdan yeniden
  üretildi.
- Geçici kılavuz kopyasındaki DHCP havuz adresi değiştirilince örnek
  eşleme denetimi kopyayı reddetti.

## 18. Sabotaj ve teslim

- 1–17. bölümün bozma sonuçları `belgeler/KEMGU_OS_Sabotaj_Envanteri.md`
  altında toplandı. Çalışma zamanı ve kâhin değişiklikleri bölümlere
  göre ayrı commitlerde tutuldu.
- `make -f tests/drivers/Makefile.drivers test_dalga30` bölüm
  kapılarını ve kılavuz eşlemesini toplar. Tam takımın ölçüm
  kaydı ve ek havuz sonuçları aşağıda tutulur.

## Ek 1. HTTP koşullu GET

- FAT zaman damgası olan statik dosyalarda `Last-Modified` GMT
  biçiminde yayınlanır. Geçerli `If-Modified-Since` güncel dosya için
  içeriksiz 304 üretir. Geçersiz tarih veya `If-None-Match` varlığında
  tarih koşulu uygulanmaz.
- C ve self-host x86 QEMU turlarında Python istemcisi aynı kalıcı
  bağlantıda 200 ve 304 geçişlerini, başlıkları ve yanıt baytlarını
  doğruladı. Eşit zaman damgası koşuldan çıkarılınca iki kapı 200 gördü.
  Kaynak geri alındı.

## Ara tam takım 5

- İlk uzun çalışma yolu UNIX soket sınırını aştı. 16 dk 42 sn
  sonra koşum durduruldu ve kısa yolda tekrarlandı.
- Kısa yol tekrarında rc=2, 241 kapı, 37 dk 10 sn. Kırmızılar
  `calistir_kapi_secici` ve `calistir_bm_x86_acilis_suresi`.
  İlkinde eski üretilmiş harita vardı, güncel harita ile hedef geçti.
  İkincisinde 1201 sn beklemeden sonra 26 eşzamanlı QEMU ve host
  medyanı 850,7 ms ölçüldü. Sınır 650 ms idi.

## Ek 2. ISO9660 Joliet

- Joliet ek birim tanımlayıcısında düzey 1–3 seçilir ve uzun UCS-2BE
  adları UTF-8'e çevrilir. Birincil ISO9660 ağacı, Joliet olmayan
  imajlarda kullanılmaya devam eder.
- C ve self-host x86 QEMU turları ATAPI üzerinden uzun ve Türkçe
  adları `xorriso -read_fs norock` ile karşılaştırdı. Bozuk
  UCS-2 adı bağlamada reddedildi. Ek birim seçimi kapatılınca
  iki kâhin birincil kısa adları gördü. Kaynak geri alındı.

## Ara tam takım 10

- rc=2, 241 kapı, 28 dk 03 sn. `calistir_bm_x86_belge15`
  eksik yardım tablosu nedeniyle kırmızıydı. 17. bölümde tablo
  üretildikten sonra aynı kapı iki derleyicide 114 komutla geçti.
- `calistir_x86_usb_cikar_tak` tuş tüketiminde zaman aşımına uğradı.
  `calistir_x86_erken_gop` geçmiş görseliyle eşleşmedi. Bu iki
  kapı ayrı tekrar ölçümüne alındı.

## Ek 3. ZIP yazma

- `arsiv olustur hedef.zip [--sakli|--deflate] kaynak...` ZIP
  yerel başlıklarını, merkez dizini ve CRC32 alanlarını yazar.
  Saklı kip varsayılandır. Deflate, gzip'in sabit Huffman
  kodlayıcısını paylaşır.
- C ve self-host x86 QEMU turlarında çıkan dosyalar `unzip`,
  Python `zipfile` ve ham `zlib` ile karşılaştırıldı. Boş üye
  ve yinelenen ad da sınandı. Yazılan CRC bir bit değişince
  `unzip` iki arşivi reddetti. Kaynak geri alındı.

## Ek 4. Sanal konsol panosu

- Ctrl+Shift+C giriş satırını ortak panoya alır. Ctrl+Shift+V,
  Alt+F1–F4 ile seçilen konsolda, komut çalıştırmadan imlece ekler.
  Ekleme satır sınırını ve Unicode kod noktalarını korur.
- C ve self-host QEMU turları boş panoyu, Türkçe karakterleri,
  imlecin iki yanında kalan metni ve Ctrl+C ayrımını doğruladı.
  Kopyalama kaldırılınca iki turda eklenen metin eksik kaldı.
  Kaynak geri alındı.

## Ek 5. CSV tablo süzgeci ve sütun toplamları

- `--suz N değer` belirtilen sütunda tam eşleşen satırları seçer.
  Birden çok `--toplam N` aynı seçim üzerinden hesaplanabilir.
  İşaretli ve üç basamağa kadar ondalık değerler sabit nokta ile
  toplanır. Geçersiz sütun veya sayısal alan hata verir.
- İki x86 QEMU derleyicisinde satırlar Python `csv` ve toplamlar
  `Decimal` ile eşleşti. Süzgecin koşulu ters çevrilince iki turda
  toplamlar yanlış satırdan geldi. Kaynak geri alındı.
- Kılavuz doğrulaması ana ve ek örneklerle 54 blok ve 51 kâhinde
  tamamlandı.

## Bölüm kapıları

- `DALGA30_DNSMASQ=1 SUREC_PARALEL=0 make -k -j6 --output-sync=target
  -f tests/drivers/Makefile.drivers test_dalga30` rc=0 verdi. 19 x86
  senaryosu ve 2 ARM senaryosu iki derleyicide geçti. 5 sürücü birim
  kâhini ve yardım/kılavuz eşlemesi geçti.
- `drivers_test` rc=0. `calistir_sifir_uyari` 40 dosyada sıfır uyarı.
  Kapı seçici ve 1732 kaynaklık kapı yüzey denetimi geçti.
- Önceki gzip yazma ve CSV sıralama kapıları C ve self-host ile geçti.
  Ara 10'daki USB çıkarma/takma kapısının üç ayrı tekrarında rc 0, 0, 0.

## Ara tam takım 15

- rc=2, 241 kapı, 41 dk 06 sn. Kırmızılar
  `calistir_bm_x86_belge15`, `calistir_bm_x86_smp_bellek` ve
  `calistir_x86_erken_gop`. Yardım tablosu 17. bölümde doğrulandı.
- GOP geçmişindeki çift tuş hatası `origin/main` üzerinde de
  tekrarlandı. Düzeltme iki derleyicide GOP ve PS/2/USB girdi
  kapılarından geçti. Ayrıntı bulgular dosyasında kayıtlı.
- Açılış süresi kapısı çekişme sonrası yeniden ölçümde geçti.
  C ve self-host host medyanı sırasıyla 448,0 ve 555,9 ms idi.

## Ara tam takım 20

- rc=2, 241 kapı, 45 dk 48 sn. Kırmızılar `calistir_arm_smp_kilit`,
  `calistir_bm_x86_ps2_irq_self` ve `calistir_bm_x86_ps2_karma_self`.
  ARM kilit kâhini sekiz TCG çekirdeğinde 16.384 yazım hedefi için
  13.483 yazım ölçtü. İki x86 kapısı kabuk ve ekran süre sınırına değdi.
- ARM kilit hedefinin üç ayrı tekrarında rc 0, 0, 0. Daha önceki
  x86 SMP bellek ve açılış süresi hedeflerinin üçer tekrarı da rc 0, 0, 0.
  İki PS/2 hedefinin ayrı tekrarları da üçer kez rc=0 verdi.

## Ardışık teslim takımı

- Kaynak commit'i `e535c411dc53`. İki tur aynı kısa çalışma
  ağacında `SUREC_PARALEL=0 make -j8 --output-sync=target
  test_tumu_olcum` ile sırayla çalışır. Her turun öncesinde geçici
  derleme yolları temizlendi.
- Birinci tur rc=0, 241 kapı, 34 dk 05 sn. Kırmızı kapı ve yeni
  geçici dizin yok.
- İkinci tur rc=0, 240 kapı, 31 dk 25 sn. Kırmızı kapı ve yeni
  geçici dizin yok. İlk koşumun hazır çekirdek önkoşulu nedeniyle
  ikinci rapora girmeyen `calistir_uart_merhaba_bare_metal` aynı
  çalışma ağacında ayrı çalıştırıldı ve rc=0 verdi.
- İki raporda da süre bütçesi uyarıları var. Deneylerin çıkış
  kodları yeşil. Ölçüm raporlarının yerel kopyaları
  `build/d30-takim-gunluk/son-1.rapor` ve
  `build/d30-takim-gunluk/son-2.rapor` altında.
