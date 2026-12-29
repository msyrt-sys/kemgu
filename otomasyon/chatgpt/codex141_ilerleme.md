# Dalga 141 · masaüstü

Başlangıç 29.12.2026 01.50 TSİ, taban `59fc1a84`. Yerel Spark, TCG, tek QEMU, derleme öncesi en az 10 GiB kullanılabilir bellek. Paralel koşum eki uyarınca tam takım ve geniş takım çalıştırılmadı.

## A1 · 01.58

`tests/qemu/tus141.py --ham arm ps2 usb` gerçek masaüstünü F8 bırakışından sonra üç tam kare çizdirir. Arka arkaya A ve geri silme gönderir. Ana döngü sıra, yön ve tuş kodunu, uygulama her işlemden sonra imleci sayar. Aygıt sayıları QMP ile konuk belleğinden okunur. Tek QMP dizisi ile ayrı çağrılar farklı sayıda SYN üretir. Ham deney 103 gibi geçiş başına bir çağrı yapar.

| Yol | 20 bas/bırak | 200 | 2000 |
|---|---|---|---|
| ARM64 virtio-mmio | 16/15 | 129/137 | 976/1097 |
| x86_64 PS/2 | 20/20 | 198/199 | 996/1139 |
| x86_64 USB HID | 9/9 | 55 sn içinde boşalmadı | ilk tur tamamlanmadı |

PS/2 son turda kesme halkasında 1720 bayt düştü. ARM64 ilk turda 62 tanıtıcı (31 geçiş ve 31 SYN) eklendi, hepsi tüketildi. Taşma tüketiciden önce. x86 VirtIO PCI aygıt 18 için QMP başlatma durumu boştu. Kâhin PS/2 yedeğini PCI başarısı olarak kabul etmiyor.

## A2 · 02.07

ARM64 klavye tanıtıcılarını ön plan adımları arasında toplayıp 4096 geçişlik FIFO'da tutuyor. PS/2 klavye için 4095 baytlık ek halka var. ARM64 hatalı raporu ve SYN_DROPPED'ı izleyiciye taşır. Süre sınırı değiştirilmedi.

`make -j2 calistir_kem_os_arm` ve `python3 tests/qemu/tus141.py arm ps2 usb` TCG'de geçti. Üç yolda da basış, bırakış ve düzenleyici işlemi 20, 200, 2000 ve sıralama hatası 0. Aygıt yer açtıkça tek dizi gönderildi, tekrar yok. Beklemesiz ayrı ölçümde ARM64 ve PS/2 aynı sonucu verdi. USB'de 20 ve 200 turu tamamlanmadı, 2000 turunda yalnız 173 rapor ölçüldü. PCI klavye 18'in started alanı yanlış, durum listesi boş. Bu iki ham yolu yeşil saymıyorum.

`kapi_secici.py --taban 59fc1a84` tam takım seçtiği için paralel koşum eki gereği bölüm kapıları kullanıldı.

## B3 · 02.09

`tik139.py` altı uygulamada basış ve bırakmayı doğruladı. `masa141.py` kurulu ARM64 TCG'de klasör seçme ve vazgeçme, dosya panosu, aynı ad çakışması ve kirli belgeyle güç menüsünü iptal yollarını geçti. VM kapandıktan sonra FAT'ta kaynak ve hedef sekiz bayt, kaydedilen belge tek bayt. Boş çalışma alanı için onayı Sistem penceresine de bağladım. ABI 109/3 bekleyen düğme olayı istiyor.

## B4 · 02.11

Kurulu ARM64 yönetici oturumunda `masa141.py` 29.02.2025'i reddetti, 29.02.2028'i kabul etti ve panel 14.30 gösterdi. Ağ başlığı, kilit, Caps Lock geçişi, parolayla geri dönüş geçti. Saat masaüstü oturumuyla sınırlı. Giriş kabuğu kapsam dışında. Yanıt vermeme ölçütü, terminal çocuğunun bekleyen girdide beş saniye ilerlememesi. 499 ve 500 tik sınırı ayrı sahnede denetlenecek.

## B5 · 02.20

Saat farkını oturum, kayıp sayılarını pencere verisinde tuttum. Ürün iki mimariye derlendi. Yeni güvensiz blok yok (84 → 84). Ayarlar'ın alt satırları fare tekeriyle de seçilebiliyor. 139'un düğme beklentileri güncellendi. İlk günün üretim şablonu izinli alanın dışında. Kullanıcı başvurusuna güncel masaüstü adımlarını ekledim. Ayrı sayfa denemesinde envanter denetimi reddettiği için mevcut README içindeki bölüme bağladım.

`calistir_kapi_kayit`, `calistir_kapi_kapsam`, `calistir_belge_baglari` ve 137 belge denetimi geçti. Üç ardışık `calistir_arm_masa103` 02.11–02.14 arasında geçti. Bu ilk turda QMP göndermeden önce boş tanıtıcı denetimi vardı. Onarımın kendi etkisini ayırmak için 103 kâhinini dalga tabanındaki haline döndürdüm. Son teslimdeki üçlü ölçümü bununla alacağım.

## C6 · 02.33

- `calistir_bm_x86_ps2_irq` TCG'de 10/10, taşma 0. `lint`, `calistir_chatgpt_kopru` (322 test), kayıt, kapsam ve belge bağlantıları yeşil. `calistir_uretilenler` ön denetiminde yalnız `belgeler/KAPI_YUZEY_HARITASI.md` bayat.
- 141'in ilk denemesinde PS/2 ek halka 2820 bayt, ARM64 FIFO doruğu 2105 geçiş. Her üç aygıtta 2000/2000/2000, hata 0. Normal hesapta Güç düğmesi satırından aşağı okla doğrudan Yazı'ya dönüldü. Ekran denetimi ilk denemede arkadaki Terminal'in Kopyala düğmesine tıkladı. Düğme satırını odaklı pencere başlığına bağlayıp görev çubuğunu başlık aramasından çıkardım. 1024×768 iki ölçekte geçti. Sonraki denemede 1366×768 PPM boyutu GOP ile uyuşmadı. 135'in GOP okumasını canlı kareye de açtım.
- Önceki üçlü denemenin ikinci çalışması 143 ile kesildi. Yeni seri 02.30.11–02.32.59 arasında `KEMGU_HIZLANDIRICI=tcg make -j1 D84_ARM_HAZIR=1 calistir_arm_masa103` üç kez art arda 0 döndü. Tabandaki 103 kâhini değişmedi. Her koşuda açılış, klavye, dosya, izle, pencere geçti. Aynı çekirdek önce `calistir_kem_os_arm` ile üretildi.

## C7 · teslim denetimleri

Kapılar aynı çalışma ağacında, sırayla, `KEMGU_HIZLANDIRICI=tcg` ile çalıştı. `make -j1` kullanıldı. Kök hedefi olmayan kapılar için ek olarak `-f Makefile -f tests/drivers/mk/135-masa.mk -f tests/drivers/mk/137-kilavuz.mk -f tests/drivers/mk/139-masa.mk -f tests/drivers/mk/141-masa.mk` verildi. Yeniden derlemeyi önlemek için önceden üretilen çekirdekle `D84_ARM_HAZIR=1` ve `-o selfhost/konak.kem` kullanıldı.

| Kapı | Sonuç |
|---|---|
| `calistir_arm_masa100`, `calistir_x86_masa100` | İkisi de geçti. |
| `calistir_masa_eslik117` | ARM64 ve x86_64 geçti. |
| `calistir_masa_kabul120` | x86_64 geçti. ARM64 eşleştirmesi 139 içinde. |
| `calistir_gunluk_masa127` | ARM64 30 iş ve 806 olay, x86_64 30 iş ve 805 olay geçti. |
| `calistir_masa135` | x86_64 GOP'ta 36 sahne geçti. |
| `olc_masa135` | ARM64 dar pencere ve yeniden açma geçti. 22 olayın tamamında iki çizim yolunun RGB baytları eşit. |
| `calistir_masa139` | 02.59.53–03.02.20, geçti. ARM64'te altı uygulamada düğmeler, 120'nin 21 adımı ve 22 olayın bütçesi. x86_64'te 144 kare ve 68 sabotaj. |
| `calistir_kilavuz137` | 38,5 sn. Başlarken 7/7, iki kilit, menüden kabuğa dönüş, hem Ctrl+V hem F5 kopyaları geçti. |
| `calistir_masa141` | 02.55.32–02.59.50, 258 sn, geçti. 3 aygıt × 3 dizi, ARM64 yönetici ve normal hesap, x86_64 4 kip × 2 ölçek × 22 piksel sabotajı. |

İlk 139 çalışması, 135'in sabit saat yerleştirdiği çağrının yeni oturum parametresini tanımadığı için durdu. Sabit saati ve bütçe sınırlarını korudum. 137'nin ilk çalışması eski Terminal konumunu aradı. İki masaüstü kâhinini yeni pencere yerleşimi, menü ve kopyalama davranışına uyarladım.

141'in bir sonraki denemesinde 1280×800 %200 tarih girişi açıldı. İstemin ilk harfinde x=20–21, y=672–677 konumundaki 12 piksel imleç altında kalmıştı. Bırakış sonrası imleci üst kenara taşıdım. Piksel eşitliği ve 12 sn sınırı aynı kaldı. İlk koşum 1920×1080'e geçerken, 139 tekrarı da %200'e geçerken 143 ile kesildi.

02.55.32 tekrarı sırasında ARM64 FIFO doruğu 3071/4096, PS/2 ek halka geçişi 2871 bayt oldu. ARM64'te 4000 tuş geçişi ve 250 SYN için 4250 tanıtıcı, PS/2'de 4000 IRQ1 sayıldı. İki tüketici de tüm girdiyi aynı sırayla aldı. Önceki beklemesiz USB HID deneyinde 173 raporun 86'sı basış ve 87'si bırakıştı. Bu deneyde sıra ve imleç denetimi 226 hata saydı.

139'un çizim ölçümünde 5.731.185 yerine 4.976.113 piksel ve 1.698 yerine 1.537 glif işlendi. 1. ve 100. turlarda aynı 1.666.816 piksel ve 251 glif çizildi. 141'in ekran denetimi ile 139'un denetimi bağımsız çalıştı. Depoya ekran görüntüsü eklenmedi.

### Kayıt ve belgeler

`make -j1 -o selfhost/konak.kem uretilenler_yenile` bir kez çalıştı. Tek değişiklik `belgeler/KAPI_YUZEY_HARITASI.md` içindeki 377 → 378 kapı sayısı. Sonrasında aşağıdaki hedeflerin çıkış kodları sıfırdı.

| Kapı | Denetim |
|---|---|
| `calistir_kapi_kayit` | 949 kapı ve 94 gerekçeli istisna |
| `calistir_kapi_kapsam` | 631 çağrı kalıbı ve 631 giriş |
| `calistir_uretilenler` | 65 güncel dosya, 0 yenileme |
| `calistir_belge_baglari` | 137 belge |
| `lint` | Başarılı |

`calistir_chatgpt_kopru` C6'da kart ve 322 testle geçti. Paralel koşum ekine göre teslim takımını entegrasyon koşacak. 141 görev dosyasında ayrı ek havuz tanımlanmamış. Ek denetim olarak ARM64 çizim karşılaştırması ve x86_64 kesme kapıları seçildi.

03.08 TSİ · `calistir_bm_x86_ps2_karma` TCG'de 10/10 geçti. USB klavye, USB FAT32 imajı, IRQ12 fare, AUX eşzamanlama ve imleç altı piksel denetiminde on turda da kayıp sıfır. 141 görev dosyası korunuyor. Dalga tabanına göre 137'nin değişen iki Python dosyası masaüstü kâhinleridir. Şablona ve üretilen ilk gün sayfasına dokunulmadı.
