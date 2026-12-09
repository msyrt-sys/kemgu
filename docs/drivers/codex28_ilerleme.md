# Dalga 28 ilerlemesi

## 1. ext2 dosya oluşturma ve üzerine yazma

- x86 QEMU'da `bagla ext2-rw` ile yeni dosya ve kısa veriyle üzerine yazma geçti.
  Olmayan üst dizin ve dizine dosya olarak yazma reddedildi.
- Ayrı C ve self-host konuklarında `e2fsck -fn` temiz, `debugfs cat` çıktısı
  beklenen baytlarla eşit.
- Sabotajda grup sayaçları sabit bırakıldı. İki turda da `e2fsck` grup 0
  boş blok ve inode sayısı farkını yakaladı. Kaynak geri alındı.
- Derleyici farkı C28-001 için G/Ç geri çağrıları doğrudan parametre.

## 2. ext2 dizin işlemleri ve çift dolaylı yazma

- x86 kabuğunda dizin oluşturma ve kaldırma, dosya silme, aynı ext2
  bağında inode'u koruyarak yeniden adlandırma ve taşıma.
- İki ayrı QEMU turunda dolu dizin ve kendi altına taşıma reddedildi.
  `e2fsck -fn` temiz. `debugfs stat` tek ve çift dolaylı blokları
  gösterdi. 16 MiB veri SHA-256
  `0782b057bf5251a2751ccbb4596cd558e93b998afa3e2e359573074fefc3d8b7`.
- Dizin taşındığında hedef üst dizinin bağ sayısını artırmayan sabotajı,
  iki turda da `e2fsck` inode 16 bağ sayısı farkıyla yakaladı.
- Büyük aktarım çerçevelerden blok aygıtına yapılır. C28-002 nedeniyle
  aktarım işlevini kabuk giriş noktası geçirir.

## 3. ext2 blok ve inode tükenmesi

- İki ayrı gerçek ext2 bölümünde blok ve inode sayaçlarının sıfıra
  ulaştığı ölçüldü. Kabuk ayrıntılı hatayı, kullanıcı ELF'i ENOSPC aldı.
- C ve self-host QEMU turlarında başarısız işlemlerin ardından iki bölüm
  de ilk imajla bayt düzeyinde eşitti ve `e2fsck -fn` temizdi.
- Blok tükenmesini ENOSPC'ye eşlemeyen sabotaj iki konukta da sınama
  ELF'inin çıkış kodunu 0'dan 4'e değiştirdi.

## 4. Kabuk iş denetimi

- `on N` işi ön plana alır. Ctrl+Z bekleme durumunu saklayarak işi
  duraklatır. `arka N` saklanan durumdan sürdürür. `isler` duran işi
  gösterir. Kendiliğinden biten arka plan işinin numarası ve çıkış kodu
  kabuk satırının içeriğini koruyarak bildirilir.
- `make calistir_bm_x86_cok_surec_arka` iki derleyiciyle geçti. QMP
  klavyesi, yerel UDP tetikleyicisi, seri çıktı ve konuk ekran pikselleri
  aynı senaryoda denetlendi. Çalışan işi ve geçersiz iş numarasını
  `arka` ile sürdürme reddedildi.
- Bitiş çağrısı kaldırılınca iki konuk da arka plan uygulamasının
  çıktısını verdi ancak bildirim gelmedi. Seri kâhini iki turda
  15 saniye sınırında kırmızıya döndü.
- Ara takım, Ctrl+Z'nin tam ekran düzenleyicide geri almayı engellediğini
  gösterdi. Ekranın sahibi olan süreç artık tuşu alıyor. Mevcut
  `calistir_bm_x86_duzenle` senaryosu iki derleyicide yeniden geçti.

## 5. Sekme tamamlama

- Yerleşik komutlar, çalıştırılabilir dosya adları, takmalar ve betik
  işlevleri komut konumunda tamamlanır. Göreli ve mutlak yolda dizin
  ekleri korunur, çoklu eşleşmeler listelenir. FAT ve RAM ad eşlemesi
  dosya sistemiyle aynı harf kurallarını kullanır.
- İki derleyicinin OVMF kabuk14 kapısında yerleşik dışı `merhaba`,
  `NOTLAR/`, UTF-8 dosya adı, çoklu aday ve eşleşmesiz giriş
  QMP klavyesi ve ekran kâhiniyle doğrulandı.
- Dizin sonuna eğik çizgi eklenmeyen sabotaj iki turda da
  `echo NOTLAR/` ekran denetiminde yakalandı.

## Ara tam takım 5

- Çıkış 2, 241 kapı, 19 dk 06 sn. Kırmızılar
  `calistir_kapi_yuzey`, `calistir_bm_x86_duzenle` ve
  `calistir_bm_x86_arac16`.
- ext2 tükenme ELF'inin ölçüm zincirine taşınması 10. bölümün ara
  takımında yüzey kapısını yeşile döndürdü. İki düzenleyici kapısında
  Ctrl+Z uygulamanın kendi geri alma kısayoluna ulaşmıyordu.
  Ekranı devralan süreçler için tuş iletimi düzeltildi.

## 6. Betik döngüsü ve koşullar

- Tek satırlı ve çok satırlı `için … içinde … { … }`, iç içe
  döngüler ve başlıkta bir kez değerlendirilen değerler eklendi.
  `koşul` dosya türü, metin ve işaretli tam sayı karşılaştırmalarını
  betik çıkış durumuna yansıtır.
- x86 QEMU kapısında C ve self-host koşuları geçti. Hatalı döngü
  başlığı çalıştırma öncesinde, taşan sayı ve bilinmeyen işleç ayrı
  komutlarda reddedildi. ARM kabuk paritesi iki derleyiciyle KVM'de
  yeni döngü ve dosya koşulunu da geçti.
- `-lt` karşılaştırması tersine çevrilince iki x86 turu da
  `sayi-kucuk` satırının eksikliğini yakaladı.
- Ara takımdaki kapı kapsamı hatası için ext2 tükenme ELF'i mevcut
  kullanıcı ELF derleme zincirine taşındı.

## 7. Ortam değişkenleri

- `dışa` işaretli değişkenleri ELF başlangıç yığınındaki ortam
  vektörüne yazar. Alt süreç kendi çocuklarına aldığı ortamı aktarır.
  `ortam` kabuktaki değişkenleri gösterir.
- İki x86 QEMU turunda boş değer, UTF-8 ve boşluk içeren değer,
  yeniden atama, işaretlenmemiş değişken ve geçersiz ad sınandı.
- Çocuğa ortam aktarmayan sabotaj her iki turda da ikinci süreçten
  beklenen ortam satırlarını kaybettirdi.

## 8. USTAR okuma ve çıkarma

- `arsiv liste` USTAR üye türlerini, boylarını ve adlarını gösterir.
  `arsiv ac` çalışma dizinine çıkarır. Üye adları, bağlama noktası ve
  hedef çakışması yazma öncesinde denetlenir.
- x86 QEMU'da C ve self-host listeleri `tar -tvf` ile eşleşti.
  Çıkarılan metin ve ikili dosyalar `tar -xOf` ile bayt eşit,
  FAT denetimi temiz.
- USTAR başlık sağlama denetimi kaldırılınca bozuk arşivin
  reddedilmesini bekleyen iki konuk kapısı kırmızıya döndü.

## 9. gzip ve DEFLATE açma

- `gzip_ac` saklı, sabit Huffman ve dinamik Huffman bloklarını açar.
  Tek gzip üyesinde çıktı boyunu, ISIZE ve CRC32 değerlerini denetler.
- Konak zlib ile üretilen 1 MiB rastgele veri, 1 MiB metin ve
  16.256 bayt sabit Huffman örneği iki x86 turunda bayt eşit.
  Bozuk CRC ve saklı blok boyu ayrı ayrı reddedildi. FAT temiz.
- CRC32 karşılaştırması kaldırılınca bozuk dosya iki QEMU turunda da
  kabul edildi ve kapılar kırmızıya döndü.

## 10. tar.gz ve USTAR yazma

- `arsiv liste` ve `arsiv ac` tar.gz üyelerini doğrulanmış gzip
  çıktısından işler. `arsiv olustur` dosya ve dizinleri sıkıştırmasız
  USTAR olarak yazar.
- C ve self-host QEMU turlarında bozuk gzip ve yinelenen arşiv üyesi
  reddedildi. Konuğun ürettiği arşivi GNU `tar -tvf` kabul etti.
  Listelenen adlar ve `tar -xOf` baytları konak referansıyla eşit.
- USTAR yazıcısındaki başlık sağlamasına bir eklenince GNU tar
  her iki turdaki arşivi çıkış 2 ile reddetti.

## Ara tam takım 10

- Çıkış 0, 241 kapı, 19 dk 20 sn. Kırmızı yok.
- İlk ara takımın kapı-yüzey, düzenleyici ve araç16 kapıları geçti.

## 11. Saat eşitleme

- `saat esitle [ipv4]` mevcut SNTP istemcisini çağırır. Sunucu
  verilmezse DHCP'deki NTP adresi kullanılır.
- İki QEMU turunda yerel Python Ethernet eşi, pcap ve QMP RTC
  ölçümü geçti. Hedef 2031-07-15 13:34:56 UTC iki konukta da
  doğrulandı. Ölçülen gidiş dönüş gecikmesi 130–131 ms.
- İstek damgası uyuşmayan yanıt RTC'yi değiştirmedi. Kabuk
  yönlendirmesi kaldırıldığında iki tur da beklenen zaman aşımı
  yerine kullanım hatası aldı ve kapı kırmızıya döndü.

## 12. HTTP dosya yükleme

- `sunucu http` belirlenen dizine 256 KiB'a kadar PUT kabul eder.
  Yeni dosya 201, değiştirme 204 döndürür. Sınır 413, eksik
  uzunluk 411, eksik gövde 400 döndürür. Tam gövde gelmeden
  hedef dosya değişmez.
- İki x86 QEMU turunda `curl -T` yalnız 127.0.0.1'e veri yükledi.
  GET ve konak FAT okuyucusu bayt eşitliğini doğruladı. Üç olumsuz
  şekil ve mevcut GET/keep-alive/eşzamanlı istemci testleri geçti.
- Yük sınırı 64 KiB'a indirilen sabotaj geçerli yaklaşık 70 KiB
  yüklemeye iki turda da 413 döndürdü.

## 13. TCP ve UDP uçları

- `ag baglantilar` 32 TCP akış yuvasını, kullanıcı dinleyicilerini,
  UDP uçlarını ve çekirdeğin yerleşik uçlarını tarar. Çıktıda
  protokol, yerel ve uzak adres/port, durum ve kuyruk bilgisi bulunur.
- İki QEMU turunda QMP ile TCP dinleyicisi, pcap ile aynı TCP
  akışı ve UDP 9000'den dönen sekiz datagram doğrulandı.
- UDP 9000 kaydı gizlendiğinde TCP satırı kaldı ancak iki turda da
  UDP satırı eksikliği kapıyı kırmızıya döndürdü.

## 14. ARM ext2 okuma

- ARM kabuğu GPT'deki ext2 bölümlerini mevcut ortak sürücüyle
  `/mnt` altında salt okunur bağlar.
- İki ARM KVM konuğunda göreli, mutlak ve blokta saklanan sembolik
  bağlantılar `debugfs` ile bayt eşit. Döngü, geçersiz süperblok
  ve yazma isteği reddedildi. Bağlanan bölüm değişmedi.
- Sembolik bağlantı çözümü kaldırılınca iki konuk da göreli
  bağlantıda dosya içeriği yerine hata üretti.

## 15. ARM açılış süresi

- Bölümlenmiş disk doğrulanınca kesmeler ve zamanlayıcı kurulur,
  ardından FAT kabuğuna geçilir. Bölümlenmemiş disk ve disksiz
  açılış mevcut tanı dizisini çalıştırır.
- Beşer KVM açılışında, çekirdek girişinden ilk isteme konuk
  medyanı C'de 112,75 → 10,77 ms, self-host'ta 115,05 → 12,96 ms.
  QEMU başlatılmasından ilk isteme konak medyanı sırasıyla
  213,47 → 111,68 ms ve 224,51 → 122,43 ms.
- Kapı konuk sayaç medyanını 40 ms ile sınırlar. Erken yol
  kapatılınca C 118,36 ms ve self-host 116,97 ms ile sınırı aştı.

## Ara tam takım 15

- Çıkış 0, 241 kapı, 19 dk 47 sn. Kırmızı yok.
- Bu takım `cfc6cc65` ağacında çalıştı.

## 16. Daha

- `daha` bir metin dosyasını 20 satırlık sayfalarda gösterir.
  Boşluk ve Enter ileri gider, `b` geri döner. `/` arar,
  `n` sonraki eşleşmeye gider, `q` kapatır.
- İki x86 QEMU konuğunda QMP klavyesi ve konak satır dilimleri,
  UTF-8 sayfaları, son satır, arama ve olmayan dosyayı doğruladı.
- Geri tuşu mevcut sayfayı tekrar yazınca iki tur da seri
  çıktı karşılaştırmasında kırmızıya döndü.

## 17. Tablo

- `tablo` CSV başlığını ve satırlarını sütun genişliğine göre
  hizalar. `--sirala N` başlığı koruyan, eşit değerlerin
  sırasını değiştirmeyen metin sıralaması uygular.
- İki x86 QEMU konuğunun çıktısı Python `csv.reader` kâhiniyle
  eşit. CRLF, Türkçe harf, alıntılanmış virgül, çift tırnak ve
  gömülü satır sonu sınandı. Kapanmayan alan ve yanlış sütun
  reddedildi.
- Karşılaştırma yönü tersine çevrilince iki kapı da sıralanmış
  seri çıktıyı reddetti.

## 18. Kullanıcı kılavuzu

- ext2 bağları, iş denetimi, döngü/ortam, arşiv, yerel ağ ve
  uygulama örnekleri kâhin kaynaklarına bağlandı.
- Kılavuz denetimi toplam 20 örnek ve 17 kâhin eşleştirdi.
  Üretilen `yardim daha` metni iki x86 QEMU konuğunda doğrulandı.
- Kılavuzdaki sayfalayıcı örneğinde dosya adı değiştirilince eşleme
  denetimi komutu kendi kâhininde bulamadı ve kırmızıya döndü.

## 19. Sabotaj ve kapı envanteri

- Dalga 28 sabotajları ve gözlenen sonuçlar
  `belgeler/KEMGU_OS_Sabotaj_Envanteri.md` içinde.
- Kapı-yüzey denetimi 1.686 KEMGU dosyasını kapsadı. Uyarı kapısı
  40 C dosyasında sıfır uyarı, T045 taraması 900 dosyada sıfır
  alan gizliliği ihlali verdi.

## Ek 1. gzip sıkıştırma

- `gzip dosya [hedef]` tek bir sabit Huffman bloğu yazar,
  yinelenen baytları mesafe 1 ile kodlar ve CRC32 ile ISIZE
  ekler. Kaynak dosya korunur.
- İki x86 QEMU konuğunun gzip dosyaları `gunzip -t` ile
  kabul edildi, 1 MiB rastgele, yinelenen ve boş girdi
  konakta bayt eşit açıldı. Aynı hedef ve olmayan kaynak
  reddedildi. FAT denetimi temiz.
- Çıktı CRC32'sinin tek biti değiştirilince `gunzip -t`
  iki konuğun dosyasını çıkış 1 ile reddetti.

## Ek 2. Ctrl+R

- İkinci Ctrl+R, boş sorguda en yeni geçmiş kaydını seçer.
  Sonraki Ctrl+R, eşleşen eski kayıtlara gider. UTF-8 sorguda
  son karakter silindiğinde eşleşme yeniden hesaplanır.
- USB ve PS/2 klavyeli x86 QEMU turlarında iki derleyiciyle
  piksel kâhini, Türkçe arama, eşleşmesiz sorgu, Esc ile
  taslağa dönüş ve Enter ile yürütme geçti.
- Boş sorguda geçmiş seçimi kapatılınca piksel kâhini iki
  derleyicide de son komutu 8 saniye içinde göremedi.

## Ek 3. Salt okunur ext2 fsck

- `fsck /mnt/ad` blok ve inode bit eşlemlerini sayar. Grup
  tanımlayıcıları ve birincil süperblok için kayıtlı ve
  sayılan değerleri karşılaştırır. `--onar` reddedilir.
- İki x86 konuğunda temiz bölüm geçti. Dört sayaç farkının
  grubu, türü, kayıtlı ve hesaplanan değeri `e2fsck -fn`
  ile eşit. Her iki imajın baytları değişmedi.
- Fark kaydetme kapatılınca iki konuk da bozuk bölümün
  sayaçlarını temiz bildirdi.

## Ek 4. ARM top ve ağ istatistikleri

- `top` ARM seri kabuğunun arka plan işlerinde 100 ms'lik
  pencerede CPU payı, çıktı tamponu baytı ve durum gösterir.
  `ag istatistik`, x86 ile aynı başlıkta lo ve varsa eth0
  sayaçlarını verir.
- C ve self-host KVM'de işin durumu ve çıktı boyu, NIC'siz
  tablo ve iki arabirimden ping ölçüldü. Fiziksel arayüz
  5 RX / 5 TX paket ve 858 RX / 892 TX bayt pcap ile eşit.
- Lo RX sayımına bir bayt eklenince iki konuk da beklenen
  296 yerine 298 bildirdi ve kapı kırmızıya döndü.

## Ek 5. Çıplak metal ve kullanıcı ELF metin sembolleri

- x86 ve ARM çalışma zamanında kırpma, sonucu verilen bölgeye
  yazar. Kabuk ortak ayrıştırıcısı `metin_kirp` kullanır.
  x86 kullanıcı ELF'i kendi `metin_kes` simgesini sağlar.
  Düzenleyicide numara sütunu ve satıra gitme bu simgeyi kullanır.
- x86 komut ikamesinde boşlukla çevrili Türkçe metin iki
  derleyicide doğrulandı. ARM betik ve ağ yolları da çalıştı.
  x86 düzenleyici kapısı iki derleyicide onar QEMU açılışını
  tamamladı.
- Kırpma özgün metni döndürdüğünde iki x86 konuk da komut
  hatası verdi. ELF dilimi son baytı kopyalamadığında
  iki düzenleyici numara sütununda piksel kâhinini geçemedi.

- Birleşik çıplak metal kapısı, kullanıcı ELF'i metin
  birimini x86 çekirdek kaynakları arasında sınıflandırdı.
  Birim `runtime/mimari/x86_64/kullanici` altına taşındı.
  Kullanıcı ELF kapıları birimi ölçüyor. Çekirdek yapısal
  paritesi yeniden 42/42 geçti.

## Son takımın ilk denemesi

- `6881674d` ağacında çıkış 2, 241 kapı, 19 dk 21 sn.
  Tek kırmızı `calistir_baremetal_diff` idi. Kullanıcı ELF
  birimi çekirdek kaynak dizininden kullanıcı çalışma zamanı
  dizinine taşındı. Düzeltilen parite ve düzenleyici kapıları
  yeniden geçti. Ardışık tam takımlar `4f20a9f7` ağacında
  tekrar başlatıldı.

- `4f20a9f7` ağacındaki ilk takım 18 dk 39 sn, 240 ölçülen kapı
  ve çıkış 0 verdi. Sonraki koşumda ağ PC matrisi, karşılama
  mesajı öncesindeki QMP olayını yanlış sınıflandırdı. QMP
  okuyucu olayı saklayıp karşılama mesajını okumaya devam eder.
  Olay, karşılama ve komut yanıtının ayrılması host kapısında
  doğrulandı. Bekleme kaldırılınca aynı kapı kırmızıya döndü.

## Ardışık son tam takımlar

Her iki takım `250330aa` kod ağacında çalıştı.

- Tam takım 1, çıkış 0, 240 kapı, 18 dk 34 sn. Kırmızı yok.
- Tam takım 2, çıkış 0, 240 kapı, 18 dk 32 sn. Kırmızı yok.
- Ağ PC matrisi, QMP düzeltmesinden sonra diğer kapılar
  çalışmadan üç kez tek başına koştu. Üçü de çıkış 0 verdi.
- Önbellekteki ARM UART örnek ELF’i her tam takımda kullanıldı.
  Örnek ELF’in derleme hedefi ayrıca çalıştırıldı ve geçti.
- Son kod ağacında 17 özel hedef, sürücü testleri, 1.688 dosyalık yüzey
  denetimi, seçici, T045 ve sıfır C uyarısı denetimi geçti.
