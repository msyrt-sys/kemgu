# Dalga 112 · Gerçek programların CPU ve bellek maliyeti

| İş ve ölçülen neden | Örnek payı | CPU saniye K → D (azalma) | Tepe RSS KiB K → D | Değişecek yer ve risk |
|---|---|---|---|---|
| Sıkıştırma, 225.029.001 tek bayt okuması | Okuma yolu %13,45, okuma ve yazmanın ortak atomikleri %37,09 | 8,857 → 5,891 (%33,5) | 1.209.012 → 1.209.020 | `stdlib/dosya.kem:362` özel tutamacı bir kez edin, 16 KiB oku. Paylaşılan tutamaçta kilit ömrü değişir. |
| Zamanlayıcı, aday başına yeniden kip seçimi | `puan` %25,92, tüm sınır satırları %12,74 | 3,886 → 2,613 (%32,8) | 8.212 → 8.220 | `test/programlar110/zamanlayici.kem:125,138` puan dizisini başta seç. Döngüde dizi veya kip değişirse geçersiz. |
| Depo, ayraç konumları için ara diziler | Ayırma ve bırakma %15,38, eşleme %3,69 | 4,070 → 3,322 (%18,4) | 6.873.348 → 5.878.308 | `stdlib/metin.kem:247` tek boşluğu doğrudan tara. Çok baytlı ve boş ayraçta eski yolu koru. |
| İfade, kısa sayıyı art arda doğrulama ve dönüştürme | İki sayı işlevi %2,94, dış çağrıların gövdesi hariç | 5,056 → 4,647 (%8,1) | 2.122.564 → 2.122.628 | `runtime/kdl_runtime.c:635,647` işaretten sonra 1–9 ASCII rakam. Geri kalanında aynı taşma ve hata yolu. |
| Renk, bayt başına çıktı | `kdl_yaz_bayt` %2,32, bayt erişimi %9,87 | 2,188 → 1,807 (%17,4) | 341.336 → 341.344 | `test/programlar110/renk.kem:17` tam metni tek seferde yaz. Yalnız NUL içermeyen metin ve tek yazıcı. |
| Biçim, aynı çıktı deneyi | `kdl_yaz_bayt` %0,90, UTF-8 sayımı %0,93 | 3,602 → 3,413 (%5,2) | 3.823.260 → 3.823.268 | `test/programlar110/bicim.kem:20` aynı koşullarda `runtime/kdl_runtime.c:432` kullan. Yazıların iç içe geçme sırası değişebilir. |

## Ölçümün sınırları

H0 için üretilen program maliyetini, H4 için ayırmaları ölçtüm. H0'ın derleyici hızı kabulü ayrı. Linux AArch64 üzerinde clang -O2, aynı işin bütün sürümleri aynı mantıksal çekirdekte. Beş turda sıra bir ileri bir geri. `test/programlar110/sure.c` alt sürecin kullanıcı ve sistem CPU toplamını ve tepe RSS'ini wait4 ile alıyor. Karşılaştırma süre dışında. Her başarılı çıkışta standart çıktı, ayrıca depo ve sıkıştırmanın sonuç dosyası ilk C çıktısıyla bayt bayt aynı. Bellek sayıları beş tepenin ortancası. Birkaç KiB farkı kazanç saymadım. Boş main C'de 243–284 µs (ortanca 254), KEMGU'da 383–433 µs (390). Bu maliyeti çıkarmadım.

[Ham koşular](codex112_olcum.tsv) her sürümün beş değerini, [yayılım dökümü](codex112_yayilim.tsv) en küçük, ortanca ve en büyük CPU ve RSS değerlerini içeriyor. K özgün KEMGU, D tek etkenli geçici IR veya çalışma zamanı kopyası, P ayrı KEMGU kaynak deneyi. C özgün karşılık. C2 aynı girdide clang bounds ve object-size tuzakları, tanımlı tam sayı sarımı, metin işlerinde satırları önce belleğe alma, zamanlayıcıda alan ve sıra doğrulaması, sıkıştırmada bayt G/Ç ve hata kontrolü kullanıyor. C ve C2'nin ortanca saniyeleri sırasıyla ifade 1,257 / 1,573, biçim 1,367 / 1,654, depo 1,126 / 1,401, zamanlayıcı 1,410 / 1,667, sıkıştırma 1,267 / 1,945 ve renk 1,282 / 1,442. En büyük girdi 238.490.850 bayt. İfadede boşluk ve yorum yoğunluğu azaltıldı. Depoda son açık işlem tek kez eklendi.

C2 denetimleri derleyicinin boyunu bildiği nesnelerle sınırlı. C tarafında tüm dinamik sınırların ve hatalı girdideki paniklerin eşdeğerliği garanti edilmiyor. Satır bölmede iki taraf da tam UTF-8 doğrulaması yapmıyor. Geçerli metinlerde biçim işinin karakter sayımı ayrıca ölçüldü. D deneyinde erişim denetimlerini kapatan bir bayrak yok. Seçim `kdl.al.i32`, okuma `kdl_dizi_ekle_tam`, ayırma panikli ayırıcı kullanıyor. Okuma sonu −1, hata −2, kapatma ve hata dalları yerinde. Bölme deneyi yalnız programdaki tek boşluk ayraçları için hazırlanmış. Boş kaynak ve ardışık ayraçlar korunuyor. Tam metin yazarken indeks döngüsü kalmıyor. Derleyiciye, standart kitaplığa ve çalışma zamanına değişiklik yapılmadı.

## Örneklerden ne okunabilir?

[Sayaçlar ve örnek sayıları](codex112_profil.tsv) aynı büyük girdilerin ayrı koşularından. İlk dokuz sütun bölgeden ayırma denemeleri, istenen bayt, bölge bırakma çağrıları, dizi büyütme, metin ile dizi arasında kopyalanan bayt, kesme, metin baytı okuma, dosya baytı okuma ve IR dizi erişimi. Bırakma bir bölgeyi topluca işler. Erişim sayısı LLVM'in sonra elediği kontrolleri de içerir.

Ayrı bir ikilide 1 ms işlemci zamanlayıcısı ile program sayacını örnekledim. `nm` sembol aralığı, `objdump` çağrı ve dal komutu, `addr2line` ise IR satırına eklenen DWARF konumunu verir. Etiketler kod yerleşimini değiştirebildiği için bu ikiliyle hız ölçmedim. perf ayarı değişmedi. N'den sonraki yedi sütunun her birini N'ye bölmek örnek payını verir.

- Ayırma ve bırakma bölge oluşturma, deneme, serbest bırakma ve dizi oluşturma gövdelerini kapsıyor. Metin sütunu bayt dizisine ve geri dönüş, kesme, kırpma ve birleştirme gövdelerini kapsıyor. Bunlar makine düzeyinde salt kopya süresini ayıramıyor.
- UTF-8 karakter sayımı, sınır ise uzunluğu alma, karşılaştırma ve koşullu dallanma IR satırları. Büyütme yalnız büyütme işlevi. Okuma dosya baytı ve satır veya ikili okuma gövdeleri. Atomik4, dört baytlık iki AArch64 toplama yordamı. Sıkıştırmada okuma ve yazma payını bu ortak kodda ayırmadım.
- Kalan, bu yedi sınıfa girmeyen tüm örnekler. Dış bunun içinde sembole çözülemeyen örnekler. Çağrı sütunu makine kodunda kalan bl ve blr üzerindeki örnekler. Koşul, ekleme ve önek de ayrı bakışlar. Bunları toplama katma. Bir çağrının gövdesi ve kitaplık işi çağrı komutuna yazılmadı. Sıfır, örneğe rastlanmadığını gösterir. Pay ve deneyle ölçülen kazanç bu yüzden farklı olabilir.

## Program düzeyinde iki değişiklik

`tools/derleme/program112.py` ile üretilen kaynaklar ayrı ikili olarak ölçüldü. `test/programlar110/ifade.kem:89` rakam tararken dokuz basamağa kadar değeri de hesaplayınca dilimleme gerekmiyor. Uzun girişte eski doğrulama sürüyor. 5,035 → 4,242 sn (%15,8), 2.122.628 → 1.641.508 KiB. Zamanlayıcıda doğrudan KEMGU ile dizi seçimi 3,998 → 2,572 sn (%35,7), iki tarafta da 8.228 KiB. D ile P farklı deneyler, kazançları toplanamaz.

## Tekrar

```sh
python3 -Bu tools/derleme/olcum112.py --cpu 18 bos ifade bicim depo zamanlayici sikistir renk
python3 -Bu tools/derleme/olcum112.py --cpu 16 dizi sozluk sirala birlesim akis
python3 -Bu tools/derleme/program112.py --cpu 18
python3 -Bu tools/derleme/sayac112.py --cpu 17 bicim ifade depo zamanlayici sikistir renk dizi sozluk sirala birlesim akis
make -j1 calistir_olcum112
```

Çekirdek numaralarını yerel izin kümesinden seç. Büyük deneyler Linux'ta elle çalışır. Geçici dosyalar `build/` altında. Kısa kapıda süre oranı yok.

## Beş küçük iş

Aşağıdaki sıralama C / C2 / K ortanca CPU saniyesi ve ardından aynı sırada tepe RSS KiB. Sayaçların ayrıntısı profil dosyasında.

- Akışta 250.000.000 baytlık aynı dosyayı dört kez okuma, toplam 1 GB. 2,163 / 2,172 / 14,775 sn ve 1.256 / 1.256 / 1.824 KiB. Okuma %34,88, atomikler %59,85. Dosya önbelleği temizlenmedi.
- 10 milyon elemanlı diziyi 900 kez toplama. 1,239 / 1,243 / 5,342 sn ve 39.912 / 39.804 / 40.856 KiB. 9.000.000.900 IR erişimine rağmen sınır satırında örnek yok. 5.417 örneğin hepsi main içinde. Süre farkını sınır denetimine bağlayamıyorum.
- 900 milyon tek baytlık parçayı birleştirip sonucun baytlarını toplama. 1,281 / 1,278 / 4,767 sn ve 879.912 / 879.912 / 2.808.216 KiB. K tarafında biriktirici ve son bayt dizisi dönüşümü birlikte %43,77. C sonucu doğrudan tarıyor.
- Doğrusal sözlüğe 75.000 anahtar ekleyip ters sırada arama. 1,580 / 1,589 / 3,040 sn ve 1.512 / 1.512 / 3.064 KiB. İndeks işlevinde 3.065/3.067 örnek. Sınır satırları toplamın %51,58'i. C kapasiteyi başta ayırıyor.
- 60 milyon sayıyı tabandan birleştirerek sıralama, sıra duyarlı ağırlıklı toplam. 1,505 / 1,964 / 3,361 sn ve 469.672 / 469.668 / 470.072 KiB. Sınır satırları %25,88. Bu oran tek başına güvenli biçimde kazanılabilecek süreyi vermez.

## H4 ve H6 · C111-001

**Kapanış başına büyüme görülmedi.** Ön planda tek bir komut devam ederken kabuk turunun geçici alanı büyüyor. Komut bittiğinde adresler serbest kalıyor. Kapanıştan sonra da ilk iki turda genel bölgeye yer ayrılıyor, sonraki kapanışların tabanı yükselmiyor. Bu sonuçla tekrarlı açılış sızıntısı kaydını kapatıyorum. Kesintisiz açık bırakılan tek komutun bellek üst sınırı bu deneyin dışında.

- Bir önyükleme, dört sanal işlemci, aynı kabuk ve aynı disk. İlk açılışta 60 kez terminal, betik ve yerel indirme. Sonraki 49 açılışta birer kez aynı iş. Her seferinde pencere kapanışı, kabuğa dönüş, açık dosya ve soket sayıları, sonunda FAT ve indirilen içerik denetlendi. İlk klavye ve altı uygulama hazırlığı yalnız bir kez yapıldı. [50 kapanışın dökümü](codex112_kapanis.tsv) her kapanıştan sonraki canlı baytları ve boş çerçeveleri içeriyor.
- x86_64 ilk, onuncu ve ellinci kapanışta 3.700.576, 3.766.160 ve 3.766.160 bayt. İkinci kapanıştan sonra en çok 3.831.744. Bütün kapanışlarda 40.629 boş çerçeve. ARM64 karşılıkları 3.336.304, 3.533.056 ve 3.467.472 bayt, 3.584 boş çerçeve. ARM64'te en düşük 3.270.720 değeri 19–21 ve 40–42 aralıklarında görüldü. 19. kapanışta etkin bölgenin 0x405579b0 ve 0x40577a10 blokları serbest listesine dönmüştü.
- x86_64 adres izinde ilk oturumun 1, 2 ve 10. indirmelerinde 3.644.800, 50. indirmede 3.775.968, 60. indirmede 3.841.552 canlı bayt. Kullanıcı 3.427.968 bayt, boş çerçeve 37.035. Dalga 111'deki 3.644.928 başlangıcını birebir tekrarlayamadım. Son değeri aynı olan 50. indirmedeki fark 131.168 bayt. Önceki 131.040 ile aradaki 128 baytın kaynağı belirlenmedi.
- QMP ile durdurulmuş konuğun yığınını `runtime/kem_heap.kem:131` düzeninde yürüdüm. Serbest listeyi çıkarıp köklerden blok zincirlerini izledim. Bir 65.536 baytlık kapasite, 24 bayt blok başlığı ve 16 bayt ayırıcı başlığı ile hizalanınca 65.584 bayt. 50. indirmedeki net iki ek blok böyle açıklanıyor. 0x25407a0 adresi ilk örnekte 0x23aeed0 bölgesindeyken 50. örnekte 0x259e2a0 ile birlikte `kabuk_tur_bolge` zincirinde. Eski bölgenin yeni bloğu 0x275bd50. 60. turda 0x25cbd10 da kabuk zincirine girdi. İlk kapanışta üç kabuk adresi de serbest kaldı. Genel bölge 60 indirme boyunca 1.313.552 bayt kullanım gösterdi. İlk kapanışta 0x279be10'da 121.408 baytlık genel blok, ikinci açılışta 0x25cbd10'da yalnız 40 baytı kullanılmış genel blok görüldü. Adres tek başına sahipliği belirlemiyor.
- ARM64'te ilk 60 turdaki beş açık örnek de 3.514.512 bayt. Örnekler arasında görülemeyen geçici değişimler olabilir. İlk bölümdeki artışı doğrudan çekirdek sızıntısı saymadım. Çekirdek veya derleyici değişikliği gerekmedi.

Yeniden ölçüm için `make -j1 omur112` iki mimariyi sırayla açar. Uzun oturumun mevcut tek konuk bütçesini kullanır. Ölçer, kapanışların hepsinde boş çerçeve sayısını ve son on kapanışta ikinci kapanış düzeyine dönüşü arar. İlk turda gözlenen ek kabuk blokları sürekli canlı kalırsa sınama başarısız olur.

## H6 · Yük altındaki kapılar

- `calistir_hizmet111` bekletilen bağlantıdan okumadan diğer bağlantıya 400 isteği ardışık gönderiyor. İlk kuyruğun sayacı bu arada değişemiyor. İki bağlantıda da durum, boy, gövde ve her yanıtın ilk yanıtla bayt eşitliği zorunlu. 15.000 isteğin 10.602, 10.588 ve 10.599'uncusunda duraklama gözlendi. Önceki 400 ayrı gidiş dönüş 30 saniyelik boş bağlantı süresini tüketebiliyordu. Sunucunun süresi değişmedi.
- `calistir_girdi98` zaten wait4 ile kullanıcı ve sistem CPU toplamını alıyordu. Paylaşımlı konakta serbest çekirdek seçiminde generic LLVM oranı 5,099–13,314, tek çekirdekte 6,982–7,772 oldu. Yardımcı, izinli çekirdeklerin bildirilen en yüksek frekanslısını seçiyor. Frekans bilgisi yoksa izinli ilk çekirdek. Aynı kalıtılan CPU kümesinde n ve 4n çalışıyor. 9 kat sınırı, dört deneme ve girişler değişmedi.
- `calistir_x86_surucu_seri` aynı altı saniyelik bütçeyle engellemesiz soketten bayt sayısını izliyor. Tam açılış satırı, bölüm, iki yönlü veri, UTF-8, boş okuma ve bozuk komut denetimleri korundu.
- [Önceki döküm](codex111_sureler.tsv) içinde ölçülen payı 3'ün altındaki 11 satırın yedisi açılış, disk, klavye, çocuk toplama ve erken GOP. Zaten `wait_for` veya `bekle` ile süreç ve ilerleme izleniyor. Dört satır, PS/2 ve ekranın amaçlanan sekiz saniyelik boşta gözlemi. Süre sabitinden ibaret satırlara ölçülmemiş bir pay atamadım. Ortak yardımcının izlenen tek beklemede mutlak duvar sınırı 55 sn. Bu, bütün hizmet kapısının çalışma süresi değil.

## 1.0 sonrası

Bu koşuda ölçütler dışında bir özellik uygulanmadı. Yeni derleyici kusuru gözlenmediği için C112 kaydı açılmadı.
