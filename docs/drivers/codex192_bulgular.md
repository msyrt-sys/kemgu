# Dalga 192 · Uygulama ve dosya sistemi ölçümü

## Kullanıcıya etkisi

Günlük işlerde ilk öncelik 1.000 dosyalık dizin. Ardından ortak önekli metinde arama ve kaydetme geliyor. Tek uzun satırda en büyük mutlak fark aramada. Yazarken düz ve renkli çizim farklı maliyetlere sahip. Açılış, kopyalama ve kaydetmede disk beklenirken çalışan komutlar değiştiği için küçük farkları kalıcı hızlanma saymıyorum.

[Elek](codex192_elek.tsv) 306 kaydı kaynak işlevlerle eşler. 203 doğru, 66 önemsiz, 37 yanlış. Gerekçeler tarayıcının önerisinden bağımsız. Bir satırın doğru olması o yolun sık çalıştığını göstermez. Öncelik sırası sabit iş yükündeki komut sayısına dayanır. Gerçek kullanıcı sıklığı ölçülmedi. Tabloda farkın eksi olması daha az komut demektir. İlk dokuz satır günlük yolları, diğerleri alt işlemleri, sınırları ve hata durumlarını gösterir.

| İş yükü | Önce komut | Sonra komut | Fark % | Disk istekleri | Tepe öbek (bayt) |
|---|---:|---:|---:|---:|---:|
| 1.000 ad (`liste`) | 68.536.992 | 24.428.832 | -64,4 | 389 → 389 | 82.032 → 82.032 |
| 8 KiB katlamalı arama (`ara`) | 8.749.520 | 2.418.272 | -72,4 | 58 → 22 | 218.400 → 152.816 |
| 8 KiB kaydetme (`kaydet`) | 5.850.032 | 5.263.024 | -10,0 | 119 → 119 | 82.032 → 82.032 |
| bul başlatma ve bekleme (`acilis`) | 4.378.144 | 4.163.792 | -4,9 | 31 → 31 | 82.032 → 82.032 |
| 8 KiB kopyalama (`kopya`) | 2.880.672 | 2.684.000 | -6,8 | 49 → 49 | 82.032 → 82.032 |
| USTAR açma (`arsiv`) | 2.117.456 | 1.581.952 | -25,3 | 28 → 28 | 147.664 → 147.664 |
| 8 KiB yükleme (`ac`) | 1.377.264 | 1.057.888 | -23,2 | 22 → 22 | 82.032 → 82.032 |
| ş tuşu ve düz çizim (`tus`) | 456.480 | 120.336 | -73,6 | 0 → 0 | 82.032 → 82.032 |
| Aynı tuş, .ks çizimi (`renk`) | 1.164.752 | 829.088 | -28,8 | 0 → 0 | 82.032 → 82.032 |
| 4.093 bayt ve bölünmüş ikinci satır (`sinir`) | 69.575.472 | 1.442.672 | -97,9 | 40 → 22 | 152.816 → 152.816 |
| 4.096 bayt, son LF yok (`tam`) | 69.392.160 | 1.253.248 | -98,2 | 34 → 16 | 152.816 → 152.816 |
| 4.097 bayt reddi (`uzun`) | 1.760.944 | 860.992 | -51,1 | 35 → 17 | 87.184 → 87.184 |
| Glif ve yeniden eşleme (`glif`) | 8.018.800 | 1.182.112 | -85,3 | 0 → 0 | 82.032 → 82.032 |
| Satır içi CSS, 12 tur (`css`) | 2.704.544 | 560.880 | -79,3 | 0 → 0 | 213.200 → 82.032 |
| grep -i desen dönüşümü (`desen`) | 682.448 | 16.672 | -97,6 | 0 → 0 | 147.616 → 82.032 |
| daha, sayfa arama (`sayfa`) | 294.256 | 54.864 | -81,4 | 0 → 0 | 90.256 → 90.256 |
| NUL ve fazla boy reddi (`bozuk`) | 539.456 | 352.608 | -34,6 | 11 → 11 | 82.032 → 82.032 |
| Satır sil, geri al, ekle (`indeks`) | 577.280 | 594.576 | +3,0 | 0 → 0 | 82.032 → 82.032 |
| IŞIK ve ışık (`katla`) | 807.312 | 525.264 | -34,9 | 16 → 16 | 152.816 → 152.816 |
| NUL reddi (`gecersiz`) | 546.272 | 359.744 | -34,1 | 11 → 11 | 87.184 → 87.184 |
| Düzenli ifade (`regex`) | 828.096 | 547.680 | -33,9 | 16 → 16 | 213.296 → 213.296 |
| Tek eşleşen satır (`kisa`) | 810.208 | 528.928 | -34,7 | 16 → 16 | 152.816 → 152.816 |
| Bozuk UTF-8 son ek (`onar`) | 809.712 | 528.720 | -34,7 | 16 → 16 | 152.816 → 152.816 |
| Boş desen (`bos`) | 809.408 | 527.264 | -34,9 | 16 → 16 | 152.816 → 152.816 |

Üç temiz açılışın komut ve istek ortancaları ile en yüksek kullanıcı öbeği gösteriliyor. Aynı yolun her iki ölçümünde de aynı girdi ve sınamalar var. Bellek artışı yok. İndeksi değiştiren üç işlemde satır başlangıçlarını güncellemenin maliyeti de var. Bu durumu tek tuş çiziminden ayrı ölçtüm.

## Değişikliklerin dayanağı

| Yol ve elek numarası | Uygulanan değişiklikler |
|---|---|
| Dizin, ek bulgu | Her FAT zincir yürüyüşünde son sektör konumundan aramaya devam et. Her seferinde LBA’yı denetle ve gerekirse başa sar. Önceki en büyük kümeden büyük bir değer için ziyaret listesini tarama. Küçük veya eşit değerlerde döngü denetimi sürer. |
| Dizin ve dosya açma, ek bulgu | Uzun ad geçerliyse 8.3 adını biçimlendirme. ASCII uzun adları doğrudan düşük baytlardan oluştur. Diğerlerinde UTF-16 çözümünü koru. Ham kısa ad için tek 11 baytlık çalışma alanını yeniden kullan. NUL veya ASCII dışı baytta eski kod noktası dönüşümüne dön. Ad karşılaştırmasında uzunluğu bir kez hesapla. |
| Arama, 128 ve ek bulgular | İlk tam satırda deseni ve KMP öneklerini bir kez hazırla. ASCII bölümünü yerinde tara. İlk çok baytlı karakterde eşleşme durumunu koruyarak ortak UTF-8 çözücüsüne geç. Tam satırları yerinde sonlandır. Dosyada erken çıkış sınırı yoksa okuma boyunu 4 KiB’ye kadar çıkar. Yarım satır için aynı tamponu kullan. |
| Sayfalama ve grep, 214 ve 228–230 | Uzun önekten önce son baytı karşılaştır. Deseni bir bayt dizisine aç. Karakter sınıfını ve ters harfleri aynı çıkışa ekle. Kaçış ve kapanmamış sınıf davranışını koru. |
| Düzenleyici, 218, 220–224 ve ek bulgu | İlk okuma boyuna göre kapasite ayır. Boyu blok başına güncelle ve NUL hatasında geçerli öneki say. Satır başlangıçlarını yükleme sırasında topla. İlk görünür satırı indeksle bul. Satır numarasını doğrudan çizim alanına yaz. Durum iletisinde tekrar uzunluk arama. Renkli parçayı aynı alanda geçici sonlandırıcıyla göster. |
| Arşiv, 85 ve ek bulgu | Başlığın sekiz sağlama baytını boşluk olarak iki dilim arasında say. ASCII üye adını tek metne çevir. UTF-8 çözümünü, sağlama, uzunluk ve iki sıfır blok denetimlerini koru. |
| Tarayıcı, 273–275, 288 ve ek bulgu | Kaynağı bir kez baytlara dönüştür. Üst sınırı aşan ilk baytı koru. Dilimi UTF-8 birimleriyle tek tamponda biriktir. ASCII küçük harf dönüşümünde değişmeyen metni geri ver. Özellik adlarını her bildirim yerine her ayrıştırmada bir kez oluştur. İlk değeri boş metinle birleştirme. |
| Görüntüleyici, 226–227 ve ek bulgu | Yüzeyi piksel ve glif döngülerinin dışına al. Sarılan satıra bir satırlık kapasite ayır. Tek çağrıda aynı fontun en çok 128 ASCII eşlemesini tut. 60 karakterden kısa girdiler doğrudan eşleme kullanır. |

Kullanıcıya dönük altı uygulama bul, daha, grep, duzenle, goster ve tarayici. Tek tek satırların kazançları toplanamaz. Birkaç değişiklik aynı yolda birlikte ölçüldü. Yazma planı, disk biçimi, kapatma, kısa yazma hatası ve eşitleme sırası değişmedi. Arşiv üretiminde değişiklik yapmadım. Derleyici, çalışma zamanı ve diğer dalgaların masaüstü dosyası kapsam dışında kaldı.

## Geçerlilik ve bozma sınamaları

- Glif tablosu her çağrıda yeniden kurulur. Deney, iki çağrı arasında aynı kodun PSF indeksini değiştirir ve ikinci çizelgede yeni glifi arar.
- Düzenleyici 4.096 başlangıca kadar mevcut tampon indeksini kurar. Yüklemede bu sınır aşılırsa normal taramayı kullanır. Düzenleme sırasında indeks tamponun kendi ekleme, silme ve geri alma işlemleriyle güncellenir. Sabit belge sınırı 262.144 bayttır. Çok satırlı yorum durumunu elde etmek için .kem dosyalarının önceki satırları yine okunur.
- FAT yürüyüşünde veri çağrılar arasında tutulmaz. Çalışma alanları tek zincir veya dizin çözümüne aittir. Yedek kısa ad, sıra ve sağlama denetimleri geçerlidir.
- Konuk, 1.000 adın her karakterini ve sırasını, USTAR üyelerinin her baytını, bozuk sağlama ile ikinci bitiş bloğunun reddini sınar. Konak, ayrı FAT okuyucusuyla FSInfo ve üç dosyanın bütün içeriğini denetler. Sıfır istekli bir disk yolu, eksik işaret çifti veya başarısız VirtIO tamamlaması reddedilir.
- Son açılışta dizin iki kere listelenir ve sayfa araması yinelenir. Kapı, birincisini istek ve ikincisini komut sınırıyla reddetmek zorundadır. Eksik iz ve bellek sınırı için ayrıca yapay karşı örnekler vardır.

## Çekirdek ve kitaplıkta kalanlar

| Kayıt ve yer | Ölçülen pay | Beklenen kazanç ve öneri |
|---|---|---|
| C192-001 · runtime/mimari/arm64/kem_fd_hw.kem, afd_dizin ve afd_liste | Dizin okuma çağrıları her üç açılışta da komutların %99,55’ini aldı. 4.095 ve 905 baytlık sonuçlar ile EOF için liste üç kez üretildi. | Aynı açık tanıtıcıda dizin sürümü değişmedikçe yürüyüşü sürdürmek iki tam çözümü önleyebilir. İlk çağrı dışındaki işin tamamı silinemez. Değişiklik, yeniden bağlama, hata ve kapatmada geçersiz kılma gerekir. |
| C192-002 · runtime/mimari/arm64/kem_vfs_hw.kem, kd_kopyala | 8 KiB kopyanın 49 isteğinin tümü tek sistem çağrısı içinde. | Kaynak okuma ile hedef yazma planındaki ortak üst dizin okumalarını ayırarak say. Değişmeyen sektörler için tek işlemle sınırlı paylaşım tekrarlanan okumaları azaltabilir. Ayrı iz olmadan sayısal hız vaadi yok. |
| C192-003 · runtime/kem_heap.kem, kdl_metin_bayt ve drivers/ortak/utf8.kem, utf8_coz | 4.096 baytlık satırda eski ve yeni tam arama arasındaki komut farkı %98,2. Bu fark desen hazırlama ve daha az okuma kazancını da içerir. | Her baytta uzunluğun baştan bulunmasını önlemek için ortak çözücüde önce sınırlı bayt dizisi elde et. Uzun satırda uzunluk için karesel tarama yerine tek geçiş beklenir. |
| C192-004 · drivers/duzenle/renk.kem, du_anahtar_esit | Aynı içerikte .ks çiziminin düz çizime göre ek maliyeti renkli yolun %85,5 kadarı. Tek işlevin kesin payı ölçülmedi. | Anahtar sözcük tablosunun sınırlarını bir kez çözmek tekrarlanan metin_bayt taramalarını azaltabilir. Sözcük rengi ve satır durumu aynı kalmalı. |
| C192-005 · ARM64 süreç yükleme ve bekleme | Açılıştan aynı tek satırlık aramayı çıkarınca %87,3 kalıyor. Fark ELF okuma, yükleme, görev değişimi ve beklemeyi birlikte kapsar. | ELF okuma ve görev kurulumunu ayrı ölç. Bitişik okumalar birleştirilebiliyorsa denetimleri koruyarak istek sayısını azalt. |

## Yeniden ölçme

```sh
SUREC_TUR_ISCISI=1 make -j1 -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192
```

Kapı mevcut ARM eşlik sınamasına bağlıdır. Her çalışmada ELF dosyaları yeniden derlenir. Tek vCPU ile QEMU TCG ve `-icount shift=0,sleep=on` kullanılır. Konuk CNTVCT farkı 1.000.000.000 / CNTFRQ ile çarpılır. Bu makinede bir tik 16 komuta karşılık gelir. Sayılar sanal zamandan türetilen yaklaşık komut sayılarıdır. Bağımsız kapı çekirdek derlemesiyle 51 saniyede geçti. Zamanlayıcı, kesme, disk yoklama ve vCPU beklemesi ölçümü etkileyebilir. Donanım performans sayacı veya duvar süresi kullanılmaz. Seri işaretleri arasında tamamlanan VirtIO istekleri sayılır. Ölçümü başlatan ELF’in yüklenmesi dışarıda, açılış deneyinin başlattığı gerçek bul ELF’i içeridedir.

Üç temiz imajda aynı sıra kullanılır. ELF içerikleri ile dolgu toplamı 640 sektördür. İlk denemede sabitlenmeyen FAT yerleşimi kaydetme ve kopyalamada dört ek istek göstermişti. Eşit yerleşimle bu fark kayboldu. Tavanlar komutlarda üç turun ortancasına, isteklerde ve bellekte her tura uygulanır. Ölçüm sınırları ve ham üçlüler tests/uyg192/kapi.py çıktısındadır. Taban 20d7ae3a3 için aynı sınama kaynaklarını kullanıp eski çekirdek ve uygulamaları birlikte derlemek gerekir. Eski sürümde yeni tavanların aşılması beklenir.

Tepe, ölçülen sürecin kem_bump ile kul_heap_alt arasındaki en geniş öbek alanıdır. Ayırıcıdaki bölge bloklarını, sınama tamponunu ve hazırlığı içerir. Bu sayaç geri sarılmaz. Canlı nesnelerin toplamını, yığını, çekirdek belleğini veya çocuk sürecin öbeğini vermez. Açılışta ebeveyn ölçülür. Aynı arama için kisa satırı ayrı bir süreç ölçümüdür.

Dizin ve kopyalama doğrudan sistem çağrılarıyla sınanır. 1.000 adın tümü okunur, grafik dosya yöneticisinin görünür satır sınırı ölçüme girmez. Girdi, çizim, CSS ve grep sonuçları ilgili uygulama işlevlerine aittir. Grafik pencerenin tamamı veya klavye donanımından ekrana geçen süre ölçülmedi. USTAR yolu yükleme, açma, doğrulama ve iki bozuk örneği içerir.
