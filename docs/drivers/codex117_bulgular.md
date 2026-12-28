# Dalga 117 bulguları

Altı uygulamanın sınanan işleri ARM64 RAMFB ile x86_64 GOP üzerinde aynı sonucu verdi, görev yöneticisinde aynı çalıştırılabilir dosyanın yolu farklı gösteriliyor.
x86_64 masaüstündeki 65.584 baytlık basamağın sahibi kalıcı RAM dosya adlarıydı, ARM64 HTTP sunucusunda ısınma sonrası büyüme tekrarlanmadı.
1 MiB dosyanın okuma ve doğrulama döngüsü parçalı okumayla son koşumda x86_64 üzerinde 3,01 kat, ARM64 üzerinde 1,93 kat hızlandı.

## H6 · Ortak masaüstü

[Başlangıç envanteri](codex117_uygulama.tsv) iki ekran ve iki girdi için önceki kâhinlerin sınırlarını gösterir. `make calistir_masa_eslik117` 1280×800 konuklarda aynı işlemleri yürütür. Her pencere için arka başlığın odağı kaybettiğini ve yeni başlığın PSF gliflerini denetler. Klavye ve fare tek başına açma, kapatma ve pencere yönetiminde sınandı. Komut ve metin girişi klavyeden yapıldı.

- Terminal Türkçe metni geri yazdı. Dosyalar F5 ile kopyaladı, F6 ile taşıdı, çöpe attı ve geri aldı. Düzenleyici kaydı yeniden açtı. Kapanmış diskte kaynak ve son kopya aynı baytları, metin ise Türkçe satırı ve LF'yi içerdi. Ara dosya kalmadı.
- Görüntüleyici PNG ve JPEG'i açtı, hatalı girdiyi bildirdi. Ayarlar karşıt temayı ikinci gerçek açılışa taşıdı. Görev yöneticisi yük programını gösterdi ve sonlandırdı. ARM64 hizmeti komut yolunu, x86_64 hizmeti son bileşeni bildiriyor. Önceki masa103 ve masa100 beklentileri de bu ayrımı ölçüyor. Pencere iki durumda da çekirdeğin verdiği adı gösteriyor.
- x86_64 üzerinde yük programı sinyal 15 ile durduğunda terminal çökme sanarak kapanıyordu. Artık terminal kalıyor. Ön plan kesmesi ve çekirdek süreç kapatma kodu aynı kaldı.
- İki girdiyle ayrı ayrı 18 pencereye ulaşıldı. Kenara sürükleme, klavye ile kenara taşıma, sağa döşeme, küçültme, yeniden odaklama, son pencere kapanınca duvar ve yeniden terminal açma denetlendi.
- x86_64 çıkışta `sistem durum` ile sıfır süreç, dosya ve soket, ayrıca başlangıçtaki boş çerçeve sayısını bekler. ARM64 kâhini QMP üzerinden ELF kayıtlarına ve her kaydın 3–15 numaralı tanıtıcılarına bakar. Oturumda bir süreç, sıfır ek dosya ve soket, çıkışta boş süreç tablosu ve 3.584 boş çerçeve bekler. Ağ aygıtı yoktur.

`masa117.py --sabotaj` yalnız deney ELF'inde ikinci yuvanın başlık çizimini bastırır. Yeni pencere oluşmadan zaman aşımını başarı saymamak için ilk başlığın odaksız ve ikincinin boş olduğu da aranır. Her uygulamayı sırayla ikinci yuvaya getirince 24 birleşimin tamamı kırmızı oldu. Bu sabotaj pencere seçimini sınar. İçerik denetimleri normal koşumda ayrı yapılır.

## H4 · 443. turdaki basamak

Ürün günlüğüne sayaç koymadan konuk belleğini QMP ile durdurup okudum. İlk üç gerçek masa turu sonunda global bölgenin 98. bloğu 44.360, 44.408, 44.456 bayt kullanıyordu. Sonunda sıfırla biten `a`, `c`, `r.png` kopyaları vardı. Her biri hizalamayla 16 bayt tuttu. İlk örnekten 441 tur sonra 65.528 bayt doluyor. Sıradaki 16 bayt sığmadığından 443. turda yeni blok gerekiyor. 65.536 bayt veri ile 24 bayt bölge başlığı, ayırıcı başlığı ve hizalama birlikte 65.584 bayt.

`kd_ram_yaz → kd_ram_sahip → kd_ram_bolge_cagir → kd_ram_uygula → ramfs_yaz / ramfs_tasi → metin_kes → kdl_metin_kes_r → kdl_bolge_ayir_dene` zinciri kabuğun uzun ömürlü bölgesine yazıyordu. Eski metne erişim kayboluyor, alan bölge kapanana dek kullanılamıyordu. Boş blok varken de aynı etkin bloğun içi büyüyor. 500'er turluk ölçümde eski kodun blok sayısı 99'dan 102'ye çıktı. Aynı yükte yinelenen bu artış sızıntıyı doğruluyor.

Yeni düğüm adı dizisi yuvanın gördüğü en uzun bileşen için büyür. Silme, yeniden adlandırma ve daha kısa bir ad aynı alanı kullanır. Listeleme eski adın bağımsız kopyasını verir. `make calistir_basamak117` üç adın yazma ve silme yolunu 500 tur ısıtır, ardından 5.000 turda hem blok sayısını hem blok içindeki kullanımı eşitlik ile sınar. Son koşumda 98 blok, 44.344 bayt. Bu hızlandırılmış deney 5.000 tam ekran turunu temsil etmez.

ARM64 izinde `av_http_sunucu_yurut → av_http_al → av_http_dosya → av_http_govde → av_http_baslik` yolunun yanıt metinleri tahliye edilen bölgedeydi. İlk üç istekte etkin blok kullanımı 25.992, 47.848, yeni blokta 4.792 bayttı. Global bölge 11 blok ve 40.792 baytta kaldı. Derlenmiş döngüde tahliye denetimi var. 300 ısınma isteği ve 5.000 doğrulanmış yanıt boyunca ölçüm bölümünde tahliye sayacı 23'ten 407'ye yükseldi, çekirdek tepesi 1.079.522.368'de kaldı. Bu tabanda G243 için geçmişteki artışı aynı nedene bağlayacak kanıt yok. ARM64 her yanıtta yeniden bağlanır, x86_64 yerel sunucuya toplu istek verir. İki durumda da kâhin yanıt gövdesini karşılaştırır.

## H5 · Dosya tutamacı ve ölçüm

`make calistir_dosya_parca117` konuk uyarlamasında 100.000 baytın ardından 9, 10, 11 baytlarını ekler. FAT ve /ram üzerinde dosyayı yazar, okur ve siler. Salt okunur ext4 için aynı dosyayı konak mke2fs ile hazırlar, debugfs ile okur, konuk yazma açılışının reddini ve tüm içeriği denetler. Üçünde de NUL, satır sonu, tutamaç konumu, büyüme, yanlış kip, taşan aralık ve dosya sonu sınanır. Okuma sonu -1, okuma hatası -2, yazma hatası -1. Satır sonrasındaki tamponu bayt okuyucu da kullanır. Büyük istekler çekirdeğin 16 KiB üst sınırında bölünür.

| Mimari | Bayt, ms | 16 KiB, ms | Oran | Okuma çağrısı | Dosya çağrısı |
|---|---:|---:|---:|---:|---:|
| ARM64 KVM | 11,07 | 5,73 | 1,93 | 65 / 65 | 69 / 69 |
| x86_64 TCG | 117,97 | 39,22 | 3,01 | 65 / 65 | 69 / 69 |

Süreler konakta iki UART işareti arasında monoton saatle alınan üçer ölçümün ortancasıdır. Her yol 0…255 dizisini 4.096 kez okur ve her baytı doğrular. ELF yükleme ve dosyayı açarken akışa alma süresi dışarıda. Deney ELF'inde 41, 42, 43, 46, 89 numaralı çağrılar sayıldı. İki yol da 64 veri okuması ve bir son okuması yaptı. Bayt okuyucu da tamponlu. Paylaşımlı makinede özellikle kısa ARM64 süreleri oynuyor. Birleşim öncesi iki denemede oran ARM64 için 1,01 ve 1,59, x86_64 için 2,57 ve 2,25 idi. Hız bir kabul eşiği değildir.

`kedi.kem` zaten 4 KiB blokları doğrudan okuyup yazıyor. Bu deney onun konsola aktarımında kazanç göstermiyor. `cp` ve `özet sha256` kabuğun kendi VFS yollarını kullanıyor. Bu nedenle üç komutun akışları ve hata yolları değişmedi. Büyük bir dosyaya yeni parça ekleme, mevcut akışın bütün dosyayı değiştirmesi nedeniyle önceki içeriği tekrar okur. ARM64 akış üst sınırı 1 MiB. ext4 yazma desteği yoktur.
