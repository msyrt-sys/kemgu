# Dalga 167 · Geniş takımın 60 kırmızı hedefi

## Koşum ve sınıflandırma

**59 hedef geçti, 1 hedef kaldı.** Tek açık sonuç `calistir_kural_sabotaj` (C167-001). Hiçbir hedef konak önkoşulu nedeniyle atlanmadı.

Taban `5d9cdc6d0`. Hedef adları ve ilk belirtiler salt okunur `~/k116g_kirmizi.txt` dosyasından, ilk dönüş kodları ve süreler `~/k116g_ara.log` sonundaki tarif tablosundan geldi. Her hedef için yerel komut `make -j1 -f Makefile -f tests/drivers/Makefile.drivers HEDEF`. Süre derleme ve önyüklemeyi de içerir. Yerel konak aarch64, x86_64 konukları TCG ile çalışıyor. İki makinenin duvar süreleri hız kıyaslaması için kullanılamaz.

Önce ve sonra sütunlarında sırasıyla dış koşucunun ve son yerel denemenin **dönüş kodu / saniye** değeri var. Sınıf, ilk başarısız denetimin açıklaması. Ekran sınıfı renk, odak ve diyalog sırasını da kapsıyor. İlk belirtiyi aşan her senaryoda kalan adımlar da izlenmiştir.

## Ekran denetimleri

[Bağımsız model](../../tests/qemu/gorunum139.py) ortak pencerelerde başlığı, metin alanını, durum satırını ve kapatma düğmesini ayrı hesaplıyor. Örneğin 1280×800 ekranda ilk terminal hücresi (104, 128), ikinci pencerenin ilk hücresi (120, 160). İkinci pencerenin durum satırı 608, onun hemen üzerindeki EFI açıklaması 592. Sınama, glifleri PSF yazı tipinden çiziyor. Konuk karesi karşılaştırma girdisi, beklenen konumların kaynağı hesap modeli. Sabit konum istisnaları yalnız kaldırılan çağrılar kadar azaltıldı.

Yazılan komutta ilk iki istem hücresinden sonra tek fiziksel satır çizgi var. Düzenle satır numarası ayracı, metnin altıncı hücresinden yalnız ilk piksel sütununu örter. Boşluk dışındaki karakterlerin kalan pikselleri de sınanır. Görünür ayar satırları hesaplanırken 3, 8 ve 13 öncesindeki grup aralıkları hesaba katılır.

## Araçlar ve kalıcı denetim

- [Senaryo kapısı](../../tests/drivers/senaryo167/denetle.py) disk güncelleme ve ses betiklerini ayrı, yalıtılmış Python süreçlerinde yükler. Diğer girişleri koşum yollarıyla yükler. Üst düzeyde konuk açan eski betiklerde tam dosyayı derleyip üst düzey içe aktarmaları yürütür. Make tariflerindeki adları kabuk dalları, dosya adları ve argparse seçenekleriyle eşleştirir. Dinamik ve keyfî kabuk kodu için genel amaçlı bir Make çözümleyicisi değildir.
- [Konak önkoşulları](../../tests/qemu/konak167.py) Java araçlarını PATH, JAVA_HOME ve JDK dizinlerinde, ARM aygıt yazılımını alternatif EFI dizinlerinde arar. Eksiklikte adı ve ATLANDI iletisi yazılır. Koşucu önkoşul yüzünden atlanan satırların sayısını ve her satırı özetler. Korpus içindeki koşullu RAM deneyi bu sayıya girmez. Beş birim sınamasından biri Java, keytool, xorriso ve iki EFI eksikliğini gerçek betik girişlerinde deniyor. Bu beş durumda da sıfır çıkışı, hedef adı ve tek ATLANDI kaydı doğrulandı.
- [Yerleşim karması](../../tools/kosucu/yerlesim167.py) yaş kaydının ayrıştırıcısını kullanır. Son ölçümün commit’indeki gorunum139.py, masaustu.kem ve pencere.kem ile çalışma ağacındaki aynı üç dosyayı SHA-256 ile karşılaştırır. İşlevlerin kullandığı sabit ve yardımcıları kaçırmamak için dosyalar bütün olarak alınır. Bunun bedeli yerleşim dışı değişikliklerde de uyarı olabilmesidir.
- [Make bağlantısı](../../tests/drivers/mk/167-senaryo.mk) yaş denetimiyle birlikte uyarır. Birleştirme öncesi zorunlu kontrol için `make yerlesim167_teslim` çalıştırılmalı. Kayıt yoksa, son sonuç başarısızsa, kayıtlı kaynak okunamazsa veya karma farklıysa bu hedef reddeder. Mevcut kayıt yalnız başlık içerdiğinden zorunlu kipte betik 1 döndü. Yaş kaydına geniş takım çalışmış gibi satır eklenmedi. Bu yerel hedefin zorunlu birleştirme kuralına bağlanması entegrasyona aittir.
- [Bozma deneyleri](../../tests/drivers/senaryo167/bozma.py) ayrı alt süreçlerin dönüş kodu ve iletisini birlikte doğrular. Eksik modül 1 ve “Senaryo yüklenemedi”, geçersiz ad 2 ve “Bilinmeyen QEMU senaryosu”, eski (72, 92) istemi 1 ve “modelle çelişen sabit konum”, başarılı dönüşü koruyup iletiyi susturma 1 ve “Sessiz atlama” verdi.

## C167-001 · Kural sabotajında eski ölçüm tablosu

[Önceki bulgu C164-001](codex164_bulgular.md) sürüyor. `KURAL_IS=1 make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kural_sabotaj` ile 22.056 tanı/bağımlılık ve 2.519 IR bayt eşitliği geçti. 672 noktanın 652’sinden iz geldi. 142.445 tekil deneyde 538 yakalanan, 63 gizli, 20 izsiz, 17 aynı ve 34 değişen nokta ölçüldü. Ardından ilk tablo eşitliği hem dışarıda hem yerelde 475 farklı satır bildirdi.

En küçük denetim için [işaretleyicinin](../../tools/kural/isaretle.py) `isaretle(KAYNAK.read_text(encoding="utf-8"))` sonucunun ikinci öğesindeki kimliklerle [sabit nokta tablosunun](../../tests/kural/noktalar.tsv) ilk sütununu karşılaştır. Beklenti aynı küme ve aynı sayılar. Tabloda 641 kimlik, ölçümde 672 kimlik, kesişimde 594 kimlik var. Yalnız tabloda 47, yalnız ölçümde 78 kimlik bulunuyor. Örneğin 4902395, g003_deger içindeki yeni G003 noktası. Ortak 1011179658 için de sayı 354’ten 408’e çıktı. Beklenti dosyası bu görevin dışında. Derleyici davranışını veya referans çıktısını değiştirerek eşitlik sağlanmadı.

## Süre ve yük ölçümleri

### ARM açılışı

Sayaçlar çekirdek girişi, disk bağlama ve ilk istemde okunuyor. Karar, her açılışta frekans doğrulandıktan sonra girişten ilk isteme kadar geçen konuk süresinin ortancasına göre veriliyor. Konak sütunu QEMU’nun başlatılmasından isteme kadar geçen süre. Bütün değerler ms.

| Çalıştırma | Örnek | Konak | Konuk | Diskten isteme |
|---|---:|---:|---:|---:|
| Dış koşucu, TCG | 5 | 225,06 | 49,53 | 40,87 |
| Yerel, KVM | 5 | 636,24 | 39,36 | 16,50 |
| Yerel, zorlanmış TCG | 5 | 139,45 | 49,33 | 30,28 |
| TCG, hızlı yol kapalı | 7 | 228,42 | 146,15 | 26,80 |
| TCG, hızlı yol açık | 7 | 130,38 | 45,52 | 29,47 |
| KVM, hızlı yol kapalı | 7 | 265,20 | 136,58 | 6,26 |
| KVM, hızlı yol açık | 7 | 114,60 | 11,88 | 6,13 |
| Son tarif, TCG | 5 | 154,95 | 37,23 | 28,56 |
| Son tarif, KVM | 5 | 143,19 | 10,79 | 4,66 |

İlk beşli diziler sırasıyla 42,48 / 58,01 / 62,70 / 49,53 / 42,11, ardından 10,94 / 39,36 / 44,28 / 8,00 / 114,81 ve 69,43 / 72,39 / 45,22 / 49,33 / 41,42. [Dalga 28](codex28_ilerleme.md) 40 ms eşiğini KVM’de ölçmüş. TCG’de bu eşik hızlı yolu da reddetti. TCG bütçesini 75 ms seçtim. Bu, iki konaktaki ilk hızlı yol ortancalarının yaklaşık 1,5 katı ve yavaş yol ortancasının yaklaşık yarısı. KVM eşiği yine 40 ms. Süreden bağımsız olarak erken açılışta tam tanı dizisinin ikinci adımı görülürse hedef reddeder.

Tekrar için `build/kem_os_comb.kem` dosyasını `build/d167/yavas.kem` yoluna kopyala. Kopyada yalnız `değişken sistem: tam64 = vblk_bul();` başlangıcını sıfır yap. Her iki kipte `KEMGU_ARM_HIZ=tcg PYTHONPATH=tests/qemu:tools python3 -B tests/qemu/dalga28_arm_acilis_kahin.py --once build/d167/yavas.kem --tekrar 7` komutunu çalıştır. İkinci kip için `tcg` yerine `kvm` ver. Karşılaştırma kipi iki kez yedi açılış yapar ve 10 ms’den fazla fark arar. Yavaş kopyayı bu kez `--kaynak build/d167/yavas.kem --azami-konuk-ms 40 --azami-tcg-ms 75` ile doğrudan sınayınca TCG’de “Erken kabuk yerine tam tanı yolu” ve çıkış 1 geldi. Yeni TCG kapısında konuk ortancası 69,63 ms, diskten isteme 33,81 ms, konak 175,15 ms olarak ölçüldü. Aynı tarif KVM’de 9,93 ms konuk, 4,85 ms diskten isteme ve 138,56 ms konak süresiyle geçti.

### Masaüstü ve konuk derlemesi

- Görev geçmişi 100 Hz'de 6.100 tik istiyor. TCG altında ilk ölçümde 90 konak saniyesi doldu. İlerleme kaynağı artık konuk tiki. 90 sn ilerlememe ve 360 sn toplam tavanı korunuyor. Tamamlanan ölçümde 61,06 sn geçti. Süreç açılıp kapanırken boş çerçeve sayısı 43.788 → 40.194 → 43.788 oldu.
- Dört çekirdekte aralıksız ekran okumasında boşta [19, 9, 2, 5] gözlendi. 400 ms aralıkla boşta [18, 0, 0, 0], yükte [15, 1, 100, 0] ölçüldü. Ek çekirdekler için %4 boşta sınırı aynı kaldı.
- Sürükleme öncesi hareketsiz basışta çizim ve sunum sıfır. Basış ayrıldıktan sonra altışar karede boş ve yüklü konuk ortancaları 32,22 ve 65,92 ms, ekranda 29,36 ve 57,78 ms oldu. Profilde saat için iki kare arasında değişen ilk rakamı bulup 12×24 piksel hücrelerden alan hesapladım. 6. ve 11. karelerde sırasıyla 288 ve 576 ek piksel vardı. 12 sürüklemenin her birinde kalan alan 891.576 piksel, QMP ortancası 64,7 ms.
- Dalga 56 için dış ölçümde parça ve tam birim 17,73 ve 65,29 vCPU saniyesi, yerel x86_64 TCG’de ilk ölçüm 324,43 ve 1.143,41 vCPU saniyesi sürdü. T040 eksik modülü işaret ediyordu. Modülü ekleyince 307,89 ve 1.212,54 vCPU saniyesinde genel tahsis reddine ulaşıldı. [Çalışma zamanı](../../runtime/kem_heap.kem) genel tahsiste “bellek bitti”, dizi büyütmede ayrı bir ileti üretir. Tam birim için tam satır, çıkış 3, başarısız çıktı dosyalarının yokluğu ve iki bağımlılığın diskteki baytları denetleniyor. Süre bütçesi değişmedi. Son tam koşuda parça 342,64 ve tam birim 1.271,52 vCPU saniyesinde tamamlandı. Sonraki üç ölçüm 30 / 40 / 40 ms ve 1.296.608 bayt tepe bellek verdi. 64 KiB ve 131.073 bayt girdiler, bozuk ve aşırı büyük girdilerin reddi, simge sınırı ve FAT karşılaştırmaları geçti.
- [S3 kurulumu](../../runtime/mimari/x86_64/kem_guc_hw.kem) `guc_tcg_mi()` başarısızsa FACS vektörünü kaydetmeden dönüyor. Bu nedenle Dalga 44 ve 51’in S3 hedefleri TCG ister. S3 seçeneği kapalıyken vektörün ve menü seçeneğinin yokluğu, açıkken SUSPEND ve WAKEUP sırası denetleniyor.

## Hedeflerin önceki ve son sonuçları

Dağılım 8 test aracı, 46 ekran, 4 konak, 2 süre. Konak sınıfı eksik yardımcıları, aygıt yazılımını ve sanal aygıt desteğini içeriyor. Kesin kök nedeni yerelde üretilemeyen belirtiler ilgili satırda belirtilmiştir.

| Hedef | Önce | Sonra | Sınıf | Kanıt ve işlem |
|---|---:|---:|---|---|
| `dalga55-f5` | 2 / 147,203 | 0 / 108,74 | Ekran | Üçüncü simge, 16 başlangıç ve 72 piksel aralıkla y=160. Etiket y=192, eski y=200 iki duvar şeridini kesiyordu. |
| `dalga55-ornek` | 2 / 95,164 | 0 / 130,03 | Ekran | Düzenle çıktı satırında da altıncı hücrenin ilk piksel sütununu numara ayracı örtüyor. Türkiye satırının öteki pikselleri PSF ile karşılaştırılıyor. |
| `dalga41-ab` | 2 / 0,208 | 0 / 65,98 | Test aracı | Doğrudan başlatılan disk betiğinde gorunum139 yol eklemeden önce yükleniyordu. A/B, EFI ve FAT doğrulamaları geçti. |
| `dalga56-oz` | 2 / 101,718 | 0 / 1663,45 | Test aracı | Sade kaynak satır 807 runtime::kem_kesirli içe aktarıyor. Konuk paketinde yalnız drivers/ag/bayt.kem vardı. T040 ve ardından T002 geldi. |
| `dalga41-guncelle` | 2 / 0,325 | 0 / 59,16 | Test aracı | Aynı doğrudan girişte ModuleNotFoundError. Ortak yolu kurduktan sonra güncelleme akışı tamamlandı. |
| `dalga41-kanal` | 2 / 0,315 | 0 / 18,93 | Test aracı | Aynı disk betiği. Kanal sınaması artık paket kurulumu ve kanal denetimine ulaşıyor. |
| `calistir_dalga28_arm_acilis` | 2 / 47,236 | 0 / 82,20 | Süre | KVM’de ölçülmüş 40 ms, iki TCG koşusunda 49,53 ve 49,33 ms ile aşıldı. Yavaş yol ayrıca ölçüldü. |
| `calistir_dalga29_ciz` | 2 / 0,097 | 0 / 18,09 | Test aracı | Dışarıda ciz adı reddedildi. İzlenen dalga29_ciz_kahin.py var. Gerçek Bash seçicisi adı ve dosyayı ayrı doğruluyor. Yerelde ilk derlemede eksik kdl_runtime.o için önkoşul eklendi. |
| `dalga66-hibrit` | 1 / 0,115 | 0 / 24,31 | Konak | Dış günlükte keytool bulunamadı. Yerelde JDK 25 ile iki uç çalıştı. |
| `dalga42-bildirim` | 2 / 47,536 | 0 / 23,58 | Ekran | Bildirim sonrası istemin satırı doğruydu, sol kenar artık 72 yerine terminal tuvalinin x=104 sütunu. |
| `dalga42-guncel-bildirim` | 2 / 0,213 | 0 / 58,78 | Test aracı | Aynı disk betiğinin bildirimi de içe aktarma sırasında kesiliyordu. Yeni yolla bildirim sınandı. |
| `calistir_dalga31_arm` | 2 / 38,313 | 0 / 136,98 | Konak | Dışarıda ISO hazırlarken xorriso çalıştırılamadı. Yerelde ISO hazırlığı ve ARM paritesi geçti. |
| `dalga43-arama` | 2 / 46,255 | 0 / 42,10 | Ekran | Aramadan açılan Düzenle penceresinin sıra numarası ve satır numarası payı metin başlangıcını belirliyor. |
| `dalga43-bildirim` | 2 / 50,751 | 0 / 26,19 | Ekran | Dalga 42 ile aynı bildirim yardımcısı, terminal tuvali x=104. |
| `dalga43-baski` | 2 / 98,826 | 0 / 81,65 | Ekran | Program bulunamadı ve bellek yetersizliği için hem yeni terminal alanı hem hata kutusu gerekiyor. |
| `dalga43-cokme` | 2 / 53,073 | 0 / 200,61 | Ekran | İkinci terminal açma, sekiz satırlık başlangıç menüsünün ilk satırından hesaplanıyor. Çökme sonrası duvar artık büyük pencerenin dışında aranıyor. |
| `dalga43-cop` | 2 / 67,576 | 0 / 48,29 | Ekran | Dosyalar disk dolu hatasını durum satırı yerine hata kutusunda gösteriyor. |
| `dalga43-etkiler` | 2 / 41,769 | 0 / 17,35 | Ekran | Gölgenin ilk sütunu pencerenin değişen sağ kenarından türetildi. |
| `dalga43-gop` | 2 / 39,422 | 0 / 47,36 | Ekran | Başlat düğmesi BEYAZ ve SECIM. Kip seçimi ayrı önizleme onayı gerektiriyor. İkinci başlangıçta yüksek çözünürlük otomatik %200 ölçeğe geçiyor. |
| `calistir_kural_sabotaj` | 1 / 149,248 | 2 / 2618,51 | Test aracı | Kural sabotajının sabit nokta tablosu güncel işaretleme ile uyuşmuyor. C164-001 kaydıyla karşılaştırıldı. |
| `calistir_dalga36_fare` | 2 / 23,628 | 0 / 12,59 | Süre | Fare x için 236 beklenirken dışarıda 237 kaldı. Üç yerel koşumda SGR, klasik ve kapalı kip ile pano aynı 4 sn sınırlarıyla geçti. Dış hata tekrarlanmadı ve nedeni belirsiz. |
| `dalga43-gorev` | 2 / 24,756 | 0 / 90,98 | Ekran | CPU yüzdesi üç hanelik alanda sağa yaslı. Bunu doğruladıktan sonra 6100 tik bekleyişinde konak süre sınırı görüldü. |
| `dalga43-kisayol` | 2 / 52,954 | 0 / 16,94 | Ekran | Kısayol sonucundaki başlık rengi artık yalın pencerenin PNC_ODAK rengi değil. Odaklı büyük pencere için ODAK kullanılıyor. |
| `dalga43-kilit` | 2 / 63,328 | 0 / 53,89 | Ekran | Eski boş alan artık kullanıcı değiştirme panelinde. Kilit altında terminal çıktısının duvarla örtülmesini ve panelin alt satırlarını doğruladım. |
| `dalga44-guc` | 2 / 23,287 | 0 / 177,74 | Ekran | masa.dat ikinci pencere kaydında eski 338,250 bekleniyordu. Konum başlık eksi 8 piksel ve sürükleme farkıyla hesaplandı. |
| `dalga44-donanim` | 2 / 67,148 | 0 / 43,42 | Ekran | Sistem Bilgisi satırını güç menüsünün genişliği, satır yüksekliği ve S3 seçeneğinin varlığı belirliyor. |
| `dalga44-ekran` | 2 / 63,038 | 0 / 60,62 | Ekran | Parlaklık ve boşta ekran ayrı ad ve değer sütunlarında. 2× yazıda seçilen satırın görünmesi için liste kayıyor. |
| `dalga44-masa-ses` | 2 / 60,559 | 0 / 33,44 | Ekran | Ses göstergesinin boş ve sessiz renkleri GOSTERGE ve SES_KAPALI oldu. |
| `dalga44-pil` | 2 / 59,760 | 0 / 57,41 | Ekran | Klavye etiketi IPUCU, pilin boş hücreleri GOSTERGE rengini kullanıyor. |
| `dalga44-uyku` | 2 / 6,883 | 0 / 49,20 | Test aracı | Dışarıda iki açılışta da ACPI_S3 kaydı eksikti. guc_s3_kur yalnız TCG üzerinde vektör kuruyor. TCG ile açık ve kapalı deneyler iki derleyicide de geçti. |
| `dalga44-usb` | 2 / 60,491 | 0 / 100,99 | Ekran | Ses göstergesinin boş rengi ve Dosyalar içeriğinin başlangıcı değişti. USB güvenli çıkarma sonucu durum satırında. |
| `dalga44-yeniden` | 2 / 61,727 | 0 / 94,13 | Ekran | Yeniden başlat seçilmiş satırda beyaz yazı ve SECIM arka planı bekleniyor. |
| `dalga45-gri-yazi` | 2 / 58,645 | 0 / 16,75 | Ekran | 2× gri gliflerde üst çizgi tek fiziksel piksel. Ayarlar içindeki seçili yazı için seçim paleti kullanılıyor. |
| `dalga45-klavye` | 2 / 57,441 | 0 / 14,81 | Ekran | Klavye göstergesi IPUCU renginde. Ayar satırı grup aralıklarını içeriyor. |
| `dalga45-muzik` | 2 / 58,370 | 0 / 43,79 | Ekran | Yalın Müzik başlığı PNC_ODAK, seçili şarkı gövdesi masa_vurgu dönüşümünden sonra ODAK. |
| `dalga45-pano-gecmis` | 2 / 65,838 | 0 / 15,01 | Ekran | İstemden sonraki üst çizgi ve çıkışta kaydedilmemiş belge onayı ayrı ayrı denetleniyor. |
| `dalga45-pencere-gecisi` | 2 / 61,543 | 0 / 11,25 | Ekran | Geçiş panelinin altı duvar yerine terminal içi. Küçük resim örneklemesi görünür sütun ve satır sayısından türetiliyor. |
| `dalga45-profil` | 2 / 95,535 | 0 / 13,95 | Ekran | %150 ölçekte mantıksal ekran 1280×720. Saatin tamamı yerine değişen saniye basamakları yenileniyor. |
| `dalga45-sanal-masa` | 2 / 60,947 | 0 / 80,30 | Ekran | Görev çubuğu masa göstergelerinin rengi ve gizlenen pencerenin altında beklenen alan değişti. |
| `dalga45-secim` | 2 / 65,768 | 0 / 11,65 | Ekran | Terminal girdisinde, seçili ve temizlenen hücrelerde ilk piksel satırı CIZGI. Değişen belge kapanırken onay gerekiyor. |
| `dalga45-simge-dose` | 2 / 66,144 | 0 / 16,57 | Ekran | Simge 72 piksel ızgaraya oturuyor. Sürükleme sonrası etiket seçili, yeniden açılışta duvar üstünde. |
| `dalga45-takvim-not` | 2 / 62,762 | 0 / 64,72 | Ekran | Takvimde seçilen günün hücresi masa_vurgu ile ODAK rengine dönüyor. |
| `dalga48-dayanik-kisa` | 2 / 56,297 | 0 / 116,18 | Ekran | Eski kapatma noktası Ayarlar penceresini açık bırakıyordu. Modeldeki düğmeyle kapandı. Dört turda kabuk 2 blok ve 70.816 baytta kaldı. |
| `dalga47-guc` | 2 / 69,006 | 0 / 98,17 | Ekran | Güç işleminden sonraki devam metni için terminal tuvali esas alındı. |
| `dalga48-duzenle-buyuk` | 2 / 86,304 | 0 / 16,26 | Ekran | Görünür satır sayısı tuval ile durum satırı arasından hesaplanıyor. Belge çok büyük iletisi hata kutusunda. |
| `dalga49-ayarlar` | 2 / 52,001 | 0 / 18,69 | Ekran | F12 genel durum metni artık Sistem ayarları. AYAR.TXT açıklaması durum satırının bir üstünde, girdi araç çubuğunda. |
| `dalga50-ag-durum` | 2 / 54,906 | 0 / 32,56 | Ekran | Ağ göstergesinde üç bağlantı durumu için yeni palet ve görev çubuğu kullanıldı. Kabuk sonuçları ayrıca karşılaştırıldı. |
| `dalga49-zip-yaz` | 2 / 60,720 | 0 / 11,32 | Ekran | İlk ZIP oluşturuldu. İkinci açılıştan önce Hedef zaten var kutusu tıklamayı engelliyordu. İki olumsuz denemede de hata gözlenip kapatılıyor. |
| `dalga50-ag-ayar` | 2 / 64,984 | 0 / 26,31 | Ekran | Ağ sekmesi ortak tuvalin 16 piksel satırlarını kullanıyor. Geçersiz ağ ayarında hata kutusu kapatıldıktan sonra ESP karşılaştırılıyor. |
| `dalga51-arm` | 2 / 0,614 | 0 / 168,73 | Konak | Dışarıdaki tek sabit QEMU_EFI.fd yolu yoktu. Yerel aygıt yazılımı AAVMF_CODE.fd. |
| `dalga51-cpu` | 2 / 46,171 | 0 / 19,62 | Ekran | Çekirdek yüzdeleri izleyici tuvalinin 12. sütunundan itibaren dokuzar hücre. İlk sonuç -1, yeni okuyucu PSF rakamlarını çözüyor. |
| `dalga50-oturum-tercih` | 2 / 57,074 | 0 / 45,93 | Ekran | Oturum tercihlerinde klavye değeri sabit noktadan ayar listesinin değer sütununa taşındı. |
| `dalga51-cubuk` | 2 / 60,009 | 0 / 44,35 | Ekran | On bir CPU sütununun başlangıcı ekran genişliği eksi 400. Boş, yarım yük, düşüş ve yeniden boş ölçüldü. |
| `dalga50-izin` | 2 / 145,808 | 0 / 51,94 | Ekran | İzin alanı tuvalin son beş hücresinde. kilit/ adı ile aynı satırdaki 700 değeri de DIZIN renginde. |
| `dalga51-grafik` | 2 / 63,734 | 0 / 75,43 | Ekran | Güncelleme geçmişi yalın belge. Boş kayıt iletisi ilk satır yerine son satırda, mevcut kayıtlar ilk satırdan başlıyor. |
| `dalga51-guc-ayari` | 2 / 67,377 | 0 / 36,15 | Ekran | Güç düğmesi 17 numaralı ayar. Eski iki yardımcı satır çıkarılınca liste sırası 15. |
| `dalga51-kare` | 2 / 61,778 | 0 / 14,53 | Ekran | İlk sürükleme terminal tuvalinden ölçülüyor. Hareketsiz basışın iki sıfır sayacı sürükleme örneği sayılmıyor. |
| `dalga53-ilk-acilis` | 2 / 47,823 | 0 / 23,74 | Ekran | İlk açılışın Başlat düğmesinde BEYAZ ve SECIM, görev çubuğunda ekran yüksekliğine göre satır hizası. |
| `dalga53-m900` | 2 / 48,150 | 0 / 23,37 | Ekran | Aynı ilk açılış kâhini. 768 piksel ekranda son tam satır y=752. |
| `dalga53-arm` | 2 / 139,590 | 0 / 240,48 | Konak | Dışarıda ilk açılış iletisi gelmeden QEMU 1 döndü. Dalga 51 ile aynı EFI yolunu kullanıyor. AAVMF ile iptal ve kurulum geçti. Dış neden kesinleşmedi. |
