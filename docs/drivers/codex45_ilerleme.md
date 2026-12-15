# Dalga 45 ilerleme kaydı

Konağın adı `spark-3be1`. x86_64 konuklar ARM64 Spark üzerinde QEMU TCG ve OVMF ile çalışıyor. Test imajları `build/` altında.

## 1 — Türkçe Q ve Türkçe F

- PS/2 ve USB HID aynı set 1 düzen ve ölü tuş çözümleyicisini kullanıyor. Türkçe F fiziksel eşleşmeleri konağın XKB `tr(f)` tanımından alındı. Üç ölü tuş Unicode NFC’de tek karakterli karşılığı olan birleşimleri kullanıyor. Backspace/Esc bekleyen aksanı iptal ediyor.
- Ayarlar ve Ctrl+Alt+Boşluk, kurulu masaüstünde Türkçe Q → US → Türkçe F sırasıyla düzeni değiştiriyor ve kaydediyor. Görev çubuğu aktif düzeni gösteriyor. [QEMU ekranı](dalga45_ekranlar/01_turkce_f.png)
- C ve öz derleyicide PS/2 ve USB ile QMP dizileri AltGr karakterlerini, Türkçe Caps Lock çiftlerini, üç aksanı ve iptali doğruladı. Kurulu masaüstü kapısı iki derleyicide ayar, kısayol, piksel, FAT ve yeniden açılışı ölçtü. İki derleyicide birim kapıları da geçti.
- F düzeninde Caps davranışı kaldırılınca iki derlenen birim kapısı 6 ile döndü. Kısayola fazladan Shift şartı eklenince iki derleyicide ELF üretildi ve QMP piksel kapısı TR-F göstergesini bulamadı. Mutasyonlar `build/` altındaki kopyalarda uygulandı.
- Ham günlükler `build/dalga45/01-*.log`. Lint, önceki envanterin Dalga 45 görev dosyası için başlangıç commit’ine bağlı içerik denetimi eklendikten sonra geçti.

## 2 — Tuş tekrarı ve kilit göstergeleri

- Gecikme ve hız kurulu sistem ayarına bağlandı. Ayarlar penceresinde F7 gecikmeyi, F8 hızı değiştiriyor. Caps Lock ve Num Lock göstergeleri klavye LED durumuyla aynı kaynaktan besleniyor. [QEMU ekranı](dalga45_ekranlar/02_tus_tekrari.png)
- Her iki derleyicide 350 ms ve 25 Hz ile 17, 63 ve 91 konuk tiklik girdiler sırasıyla 1, 9 ve 16 karakter üretti. QMP pikselleri, PS/2 LED izi `4, 6, 2, 0` ve FAT ayar kaydı eşleşti. Bölüm 1 kapısı USB SET_REPORT LED baytlarını da iki derleyicide doğruladı.
- F8’i gecikme işlemine yönlendiren iki mutasyon ELF üretti ve 25 Hz satırı görünmediğinde QMP kapısına takıldı. Geçersiz hız ve gecikme biçimleri birim kapısında reddedildi. Lint geçti.
- Ham günlükler `build/dalga45/02-*.log`. Bölüm 1’in köprü koşumunda dil kartı ve 228 sürücü testi geçti.

## 3 — Metin seçimi

- Çift tıklama sözcük, üçlü tıklama satır seçiyor. Düzenleyici, terminal giriş satırı ve adres çubuğu ortak tıklama ve sözcük kurallarını kullanıyor. Shift+Ok karakter, Ctrl+Shift+Sol/Sağ sözcük sınırına ilerliyor. [QEMU ekranı](dalga45_ekranlar/03_metin_secimi.png)
- C ve öz derleyicide QMP üç arayüzde seçim piksellerini ve seçili metnin silinmesini doğruladı. Birim kapısı Türkçe sözcük, boş giriş ve sınır dışı kısayol örneklerini ölçtü.
- Üçüncü terminal tıklamasını ikinci tıklamayla aynı işleme yönlendiren mutasyon iki derleyicide çalıştı. İki koşum da tam satırın seçilmesini bekleyen piksel kâhinine takıldı. Lint geçti. Ham günlükler `build/dalga45/03-*.log`.

## 4 — Gri tonlu yazı

- Ayarlarda F9, PSF gliflerinin 2× gri tonlu çizimini açar veya kapatır. Alt piksel kapsamı dört komşu PSF örneğinden hesaplanır ve mevcut arka plan rengiyle karıştırılır. [QEMU ekranı](dalga45_ekranlar/04_gri_yazi.png)
- İki derleyicide 14 Türkçe küçük ve büyük harfin normal 2× PSF ve gri tonlu pikselleri Python’da üretilen iki beklentiyle eşleşti. FAT kaydı ve yeniden açılışta gri yazı da doğrulandı. Birim kapısı kapsam uçlarını ve kanal karışımını ölçtü.
- Çizim kipi koşulu tersine çevrildiğinde iki derleyici ELF üretti ve QMP kâhini normal PSF beklediği yerde gri piksel gördü. Lint geçti. Ham günlükler `build/dalga45/04-*.log`.

## 5 — Arayüz ölçeği

- Ayarlarda F10, %100, %150 ve %200 arasında geçiş yapıyor. Pencere, menü, görev çubuğu ve simgeler aynı mantıksal koordinatlarla çiziliyor. Fare koordinatları ters dönüşümden geçiyor. Çözünürlük geçişi açık pencereleri çalışma alanına sığdırıyor. [QEMU ekranı](dalga45_ekranlar/05_arayuz_olcegi.png)
- C ve öz derleyicide üç ölçeğin başlık, görev çubuğu ve simge pikselleri; %150’de fareyle açılan menü; %200’de 1280×800’den 1920×1080’e geçiş ve FAT ayar kaydı doğrulandı. %125 ayarı birim kapısında reddedildi.
- %150 adımını %200’e çeviren mutasyonda iki derleyici ELF üretti. İki QMP koşumu da %150 başlık piksellerini bulamadı. Lint geçti. Günlükler `build/dalga45/05-*.log`.

## Ara tam takım 5

İlk Spark koşumu `make -k -j10 --output-sync=target test_tumu_olcum` ile 17 dk 38 sn sürdü ve çıkış 2 verdi. Zaman raporunda 263 çalıştırılmış kapı ve başarısız tarifler tablosunda 57 hata var. Eski terminal kipinin görev çubuğu kâhini yeni düzen etiketine takıldı. Diğer başarısız tarifler, öz derleyicide aynı adlı iki sözcük işlevinin arite çakışmasına ulaştı. Derleme belleği kapısı mevcut tavanlarla geçti. Tanılar `build/dalga45/ara5-tanilar/` altında, ham raporlar `build/dalga45/ara5.*` altında.

Klavye ve kilit göstergeleri masaüstü oturumuyla sınırlandı. Eski görev çubuğu kâhini iki derleyicide geçti. Yeni sözcük işlevi, modül içindeki renklendirme işlevinden farklı bir ada taşındı ve öz derleyici Düzenle ELF’ini üretti. [C45-001](codex45_bulgular.md#c45-001--öz-derleyicide-modüller-arası-aynı-ad-farklı-ariteye-bağlanıyor)

İkinci Spark koşumu 21 dk 09 sn sürdü ve çıkış 0 verdi. Zaman raporunda 263 çalıştırılmış kapı, kapı tablosunda 264 başarılı sonuç var. Çekirdek önbelleği bütçe uyarısıyla başarıyla tamamlandı. Derleme belleği mevcut tavanlarda geçti. Geçici dizin sayısı 0 → 0. Ham raporlar `build/dalga45/ara5-tekrar.*` altında.

## 6 — Uzun oturum belleği

- Kopyalama ve Düzenle çizimlerinin geçici verileri çizimden sonra iade ediliyor. Dosya listeleri değiştirildiğinde önceki listenin bölgesi bırakılıyor. Uygulama yuvası yeniden açıldığında oturuma ait diziler ve metinler yeni bölgeye taşınıyor.
- Terminalin girdi sırası ve alternatif ekranı yeniden kullanılıyor. CSI ve OSC ayrıştırıcıları sınırlı dizilerini tekrar kullanıyor. Kaydırma geçmişinin kapasitesi terminal açılışında ayrılıyor. Bu kapasite, ilk çıktı turlarındaki büyümenin bellek eğimine karışmasını önlüyor.
- VT, fare ve yapıştırma, Dosyalar, Çöp, düzenleyici ve metin seçimi kapıları iki derleyicide geçti. Kısa karma yükün işlem başına kalıcı bölge tavanı 420 bayt. Uzun koşumda ilk 10 dakikadan sonraki doğrusal eğimin tavanı 50.000 bayt/saat.
- Spark'ta dört saatlik C ve öz derleyici koşumu 21.04'te başladı. İki konuk ayrı `build/` imajlarından açıldı. Ham çıktı `build/dalga45/06-bellek-uzun.log`; canlı CSV'ler `build/dalga43/yuk-kemgu.BUIRmw.csv` ve `build/dalga43/yuk-codegen.Moitxa.csv`. Çekirdek ölçümleri [C45-002](codex45_bulgular.md#c45-002--alt-süreç-yükünde-çekirdeğin-canlı-yığını-büyüyor) kaydında.
- 155 saniyelik kısa kapı C ile 133,1 ve öz derleyiciyle 149,7 bayt/olay ölçtü. Dosya çizimini kalıcı bölgeye döndüren mutasyon sırasıyla 2.615,9 ve 4.115,8 bayt/olay ölçtü ve iki derleyicide 420 bayt tavanına takıldı. Günlükler `build/dalga45/06-bellek-son-kisa.log` ve `build/dalga45/06-bellek-son-mutasyon.log`. Son yuva hata yolu düzeltmesinden sonra Dosyalar, VT ve lint yeniden geçti.
- İki dört saatlik koşum çıkış 0 ile bitti. Her konuk 49 örnek ve 464 iş olayı kaydetti. İlk 10 dakika dışındaki 47 örnekte kalıcı bölge eğimi C'de **14.862,9**, öz derleyicide **16.723,1 bayt/saat**. İki sonuç da 50.000 bayt/saat tavanını sağladı. Boş fiziksel çerçeve C'de 41.524, öz derleyicide 41.463 olarak sabit kaldı. Ölçüm Bölüm 6'nın `1ebf9c0c` SHA-256 önekli kaynak kopyasıyla başladı. Bölümün son yuva hata yolu düzeltmesi başladıktan sonra kısa regresyonla ayrıca doğrulandı.

## 7 — Sanal masaüstleri

- Ctrl+Alt+Ok dört masaüstü arasında dolaşır. Shift de basılıysa odaktaki pencere taşınır ve etkin masa değişmez. Görev çubuğundaki dört çizgi etkin masayı gösterir. Pencere sahipliği ve etkin masa mevcut CRC'li oturum kaydına yazılır. Eski kayıtlar ilk masaüstünde açılır. [QEMU ekranı](dalga45_ekranlar/07_sanal_masa.png)
- C ve öz derleyicide QMP dört göstergenin ve önceki/sonraki geçişlerin piksellerini, gizli pencerenin tıklama almamasını, taşıma sonrası odağı ve yeniden açılışı doğruladı. FAT kaydındaki masa ve CRC alanları eşleşti. Eski görev çubuğu ve oturum kapıları iki derleyicide geçti.
- Hedef olarak etkin masayı veren taşıma mutasyonu iki derleyicide ELF üretti ve taşınan pencerenin altında beklenen terminal başlığı görünmediği için QMP kapısına takıldı. Pencere birim kapısı ve lint geçti. Günlükler `build/dalga45/07-*.log`.

## 8 — Pencere döşeme

- Başlığı kenara veya köşeye bırakmak pencereyi yarıya ya da çeyreğe döşer. Başlığı tekrar içe çekmek pencereyi döşeme öncesindeki boyutuna getirir. Super+Ok yarım ekrana döşer. Ardışık yatay ve dikey oklar çeyrek seçer. Çözünürlük değişince döşemenin sınırları yeniden hesaplanır. [QEMU ekranı](dalga45_ekranlar/08_pencere_doseme.png)
- C ve öz derleyicide QMP serbest pencereyi, kenar ve köşe sürüklemesini, çeyreklerin her birini ve 1280×800 → 1920×1080 geçişinden sonraki sınırları ölçtü. Eski yarım ekran ve pencere işlemleri kapıları geçti. Tek sayılı çalışma alanındaki bölme birim testinde doğrulandı.
- Super+Yukarı tuşunu alt yarıya yönlendiren mutasyon iki derleyicide ELF üretti ve üst yarı çerçevesi bekleyen piksel kapısına takıldı. Lint geçti. Günlükler `build/dalga45/08-*.log`.

## 9 — Pencere geçişi ve kısayolları

- Alt+Tab etkin masadaki uygulamaların başlıklarını ve canlı terminal hücrelerinden örneklenen küçük önizlemelerini gösterir. Alt bırakıldığında panel kapanır. Alt+F4 odaktaki pencereyi kapatır. Super+D etkin masanın pencerelerini küçültür. [QEMU ekranı](dalga45_ekranlar/09_pencere_gecisi.png)
- C ve öz derleyicide QMP iki farklı terminal çıktısının önizleme piksellerini, seçim çerçevesini, panelin açılıp kapanmasını, Alt+F4 ile kapanışı ve Super+D sonrasında geri açmayı doğruladı. Eski odak kapısı ve pencere birim testleri geçti.
- Önizleme panelinin açılmasını engelleyen mutasyon iki derleyicide ELF üretti ve Terminal 2 başlığının önizlemesini bekleyen piksel kapısına takıldı. Lint geçti. Günlükler `build/dalga45/09-*.log`.

## 10 — Takvim ve günlük notlar

- Takvim RTC gününü köşeli parantezle işaretler ve seçilen günü ayrı renkle gösterir. Türkçe ay ve gün adı, klavye ve fareyle gün seçimi, önceki/sonraki ay ve bugüne dönüş eklendi. Kurulu oturumda Enter bir notu `/ev/takvim/YYYY-AA-GG.txt` dosyasına ekler. Seçili tarihin son notu takvimde görünür. [QEMU ekranı](dalga45_ekranlar/10_takvim.png)
- C ve öz derleyicide QMP RTC işaretini, ay geçişini, fareyle seçilen tarihi, Esc ile iptali ve iki UTF-8 notu doğruladı. FAT'ta yalnız seçilen tarihin dosyası yazıldı ve iki satır birebir eşleşti. Yeniden açılış son notu gösterdi. Eski takvim kapısı, Gregoryen sınır testleri ve lint geçti.
- Bugün işaretini kaldıran mutasyon iki derleyicide ELF üretti ve `[14]` bekleyen piksel kapısına takıldı. Günlükler `build/dalga45/10-*.log`.

## Ara tam takım 10

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum` 22 dk 45 sn sürdü ve çıkış 0 verdi. Zaman raporunda 263 kapı, kapı tablosunda 264 başarılı sonuç var. Derleme belleği mevcut tavanlarda geçti. Geçici dizin sayısı 0 → 0. Süre raporu SMP kilidi, SMP dayanıklılık ve MSI kapılarında geçmiş medyana göre uyarı verdi. Üç kapı da başarılı tamamlandı. Ham çıktı ve ölçümler `build/dalga45/ara10.*` altında.

## 11 — Saat, kronometre ve alarm

- Görev çubuğundaki saate sağ tıklama dijital saati ve analog kadranı açar. Kronometre ve geri sayım artan konuk tiklerini kullanır. Saat alarmı RTC'ye göre bir kez tetiklenir. Geri sayım bitişi ve alarm aynı masaüstü ses kuyruğuna ayrı ayrı bildirilir. [QEMU ekranı](dalga45_ekranlar/11_saat_alarm.png)
- C ve öz derleyicide kadran, kronometreyi duraklatma ve sıfırlama, geçersiz alarm saatini reddetme ve RTC alarmı QMP ile doğrulandı. HDA ve AC97'nin QEMU WAV kayıtları her derleyicide iki ses içerdi. Her iki backend'in stereo örnekleri Python'da hesaplanan 800 Hz sinüs ile eşleşti. AC97 yakalamasında aygıt dururken kare eklenmediğinden iki ton dosyada bitişik kalıyor.
- Yalnız RTC alarmının ses isteğini kaldıran mutasyonda C ve öz derleyici ELF üretti. HDA PCM kapısı iki ton yerine yalnız geri sayım tonunu buldu. Sayaç birim testleri, eski takvim kapısı ve lint geçti. Günlükler `build/dalga45/11-*.log`.

## 12 — Müzik çalar

- Ctrl+Alt+M müzik penceresini açar. Ctrl+L klasör seçer ve yalnız WAV dosyaları listelenir. Enter seçili parçayı çalar. Boşluk duraklatır veya sürdürür, N sonraki parçaya geçer ve +/− sesi değiştirir. Çekirdek, ses tamponunu DMA ile çalarken masaüstü girdi almaya devam eder. [QEMU ekranı](dalga45_ekranlar/12_muzik.png)
- C ve öz derleyicide HDA ve AC97 üzerinden üç bağımsız stereo WAV'ın sırası, ses düzeyi, duraklatma ve sonraki parçaya geçiş doğrulandı. Çalma sırasında terminalde girilen komut iki saniyelik piksel kapısını geçti. QEMU WAV kaydında her parçanın iki kanal frekansı Python beklentisiyle eşleşti.
- Duraklatma çağrısını yalnız durum sorgusuna çeviren mutasyon iki derleyicide ELF üretti ve duraklatılmış durumun piksel kapısına takıldı. Negatif hata kodlu küresel tür uyuşmazlığı [C45-003](codex45_bulgular.md#c45-003--öz-derleyicide-negatif-sabitin-64-bit-küresele-yazılması) kaydında. Günlükler `build/dalga45/12-*.log`.
- Eski HDA PCM kapısı iki derleyicide 23.968 stereo çerçeveyi sıfır RMS farkıyla doğruladı. Dosyalar'dan WAV çalma ve ses göstergesi kâhini iki derleyicide geçti. Lint geçti.

## 13 — Ekran görüntüsü

- PrtSc tam ekranı, Alt+PrtSc etkin pencereyi ve Shift+PrtSc fareyle çizilen alanı yakalar. Kurulu masaüstü numaralı PNG dosyalarını `/ev/Resimler` altında saklar. Galeri büyük ekran PNG'lerinin satırlarını doğrulayarak küçük bir önizleme üretir. [QEMU ekranı](dalga45_ekranlar/13_ekran_goruntusu.png)
- QMP iki derleyicide tam ekranın 1280×800, pencerenin 272×160 ve seçili alanın 220×111 piksellerini PNG'den çözerek fiziksel ekranla karşılaştırdı. Hareketsiz tıklama dördüncü dosya oluşturmadı. Galerideki küçük resim, tam ekranın Python'da örneklenen pikselleriyle eşleşti.
- Etkin pencereyi 16 piksel daraltan mutasyon iki derleyicide ELF üretti ve PNG boyutu kâhinine takıldı. Eski tam ekran kaydı, PNG/JPEG galerisi ve lint geçti. Günlükler `build/dalga45/13-*.log`.

## 14 — Pano geçmişi

- Super+V, oturumda açıkça kopyalanan son 20 metni en yeniden en eskiye gösterir. Oklarla seçim yapılır. Enter seçilen metni Ctrl+V için panoya alır, Esc önceki panoyu korur. Seçimsiz Ctrl+C ve orta düğmenin birincil seçimi kayıt eklemez. [QEMU ekranı](dalga45_ekranlar/14_pano_gecmisi.png)
- C ve öz derleyicide boş geçmiş, Terminal → Düzenle aktarımı, yinelenen seçimsiz Ctrl+C, 21 kopya sonrası en eski kaydın atılması, Esc ile iptal ve Türkçe metnin Düzenle → Terminal aktarımı doğrulandı. Eski pano kapısı, Super+Ok döşeme kapısı ve lint geçti.
- Geçmiş kapasitesini 19'a indiren mutasyon iki derleyicide ELF üretti ve 20. kayıtta `çev 01` bekleyen piksel kapısına takıldı. Günlükler `build/dalga45/14-*.log`.

## 15 — Kullanıcı kılavuzu ve Yardım penceresi

- Super+F1 kılavuzdaki Türkçe klavye, masaüstü kısayolları ve günlük uygulamaları salt okunur pencerede açar. Menü yapılandırmasında `yardim` da aynı pencereyi açar. İçerik Markdown kaynağından üretilir ve lint eşitliği denetler. [QEMU ekranı](dalga45_ekranlar/15_masaustu_yardim.png)
- İki derleyicide QMP Türkçe düzen satırlarını, AltGr karakterlerini, sayfa geçişinde Super+V ve takvim açıklamasını, salt okumayı, tek pencereyi, Esc ile kapanışı ve menüden yeniden açılışı doğruladı. Yeniden kullanılan yuvaların konsol ölçüsü eşitlendi. Eski kabuk kılavuzu QMP ve seri çıktı kapısı iki derleyicide geçti.
- Yardım metnini boş gösteren mutasyon iki derleyicide ELF üretti ve Türkçe klavye başlığının piksel kapısına takıldı. Günlükler `build/dalga45/15-*.log`.

## Ara tam takım 15

İlk Spark koşumu `make -k -j10 --output-sync=target test_tumu_olcum` ile 22 dk 13 sn sürdü ve çıkış 2 verdi. Zaman raporu 263 kapı bildirdi. Kapı tablosunda 259 başarılı sonuç ve aynı ses ABI denetimine takılan 5 hedef var. Çağrı 108, bildirim ve müzik için iki sarmalayıcıda tanımlıydı. Üç argüman tek sarmalayıcıya alındı, ABI tablosuna kipler yazıldı ve ortak doğrulayıcı x86_64'te 77, ARM64'te 25 çağrıyı doğruladı. İlk koşumun derleme belleği kapısı mevcut tavanlarda geçti. Ham raporlar `build/dalga45/ara15.*`, saklanan tanı `build/dalga45/ara15-tanilar/` altında.

Tek sarmalayıcıyla HDA ve AC97 müzik ve alarm kapıları iki derleyicide yeniden geçti. Aynı tam takım komutunun ikinci Spark koşumu 24 dk 58 sn sürdü ve çıkış 0 verdi. Zaman raporunda 263 kapı, kapı tablosunda 264 başarılı sonuç var. Derleme belleği kapısı geçti ve geçici dizin sayısı 0 → 0 kaldı. ARM SMP ve bazı başka tarifler süre uyarısıyla başarılı tamamlandı. Ham raporlar `build/dalga45/ara15-tekrar.*` altında.

## 16 — ARM64 Türkçe giriş ve gri tonlu yazı

- ARM64 RAMFB, x86 ile aynı PSF gri kapsamı ve renk karışımını kullanıyor. Ayarlar'da F9 2× gri yazıyı değiştirir. Ctrl+Alt+Boşluk virtio klavyede Türkçe Q, US ve Türkçe F arasında geçer. [QEMU ekranı](dalga45_ekranlar/16_arm_turkce.png)
- C ve öz derleyicide QMP, 14 Türkçe glifin normal 2× ve gri tonlu piksellerini, Türkçe F dizisini ve AltGr ile `@` girişini doğruladı. FAT üzerinde `klavye=tr-f` ve gri yazı biti eşleşti. İki ayar yeniden açılan konukta etkindi. Dalga 43 ARM ayar ve oturum kapısı, x86 gri yazı kapısı ve lint geçti.
- Gri çizim yolunu kapatan mutasyonda iki derleyici ARM imajı üretti. İkisinde de QMP aynı pikselde `345e89` yerine düz arka plan `285482` buldu. Günlükler `build/dalga45/16-*.log`.
- `origin/main` dalı D-958'e ilerledi. Kapsam denetimi, PR farkını çalışma dalıyla ana dalın ortak atasından ölçüyor. Yasak yolları reddeden kontrol geçti. Çalışma dalı `codex/dalga45` olarak kaldı.

## 17 — Kare profili ve ölçekleme maliyeti

- Spark'ta sekiz terminali 12 kez sürükleyen Dalga 43 senaryosu 1280×800 ve %100'de tekrarlandı. %150 ve gri 2× yazı da 1920×1080'de ayrı ölçüldü. Ölçekli koşumda her kare 102.240 piksel sundu. QMP gri glifi bağımsız örnekledi. [QEMU ekranı](dalga45_ekranlar/17_olcekli_profil.png)
- %150 yolunda kaynak piksellerini sırayla okuyup çift ve tek sütunda ikişer ve birer yazıyoruz. %200'de her sütun iki kez yazılıyor. Aynı kaynak satırına düşen ardışık çıktı satırları topluca kopyalanıyor. Ölçekleme sayacı GOP çağrısından önce duruyor.
- Karşılaştırılan %150 koşumlarında C derleyicisinin ölçekleme medyanı 2.570.167 → 1.414.800 TSC çevrimi, öz derleyicininki 2.422.654 → 1.389.960 çevrim oldu. QMP kare medyanı C'de 32,6 → 30,5 ms, öz derleyicide 34,9 → 33,1 ms oldu. TSC ve duvar saati değerleri konuk koşumları arasında dalgalandığı için seri karşılaştırmalar da saklandı. Günlükler `build/dalga45/17-*.log`.
- Tek mantıksal sütunda başlayan hasar da iki derleyicide gri glif kâhiniyle doğrulandı. İlk sütunun daima iki kez yazıldığı mutasyon iki derleyicide (513, 236) pikselinde yakalandı. %100/%150/%200 geçişi, Dalga 43 açık ve kapalı profil kapıları ve lint geçti.

## 18 — İki ardışık tam takım

Spark'ta `make -k -j10 --output-sync=target test_tumu_olcum`, `24c9b40c` üzerinde sırayla iki kez çalıştı. İkisi de çıkış 0 verdi. Zaman raporlarında 263 kapı ve kapı tablolarında 264 başarılı sonuç var. Derleme belleği tavanları iki koşumda da sağlandı. Geçici dizinler iki koşumda 0 → 0 kaldı. Ölçüm altyapısı ilk koşumda 5, ikincide 10 make işi raporladı.

| Koşum | Süre | Ham rapor |
| --- | --- | --- |
| 1 | 38 dk 54 sn | `build/dalga45/18-tam-1.*` |
| 2 | 21 dk 00 sn | `build/dalga45/18-tam-2.*` |

Çekirdek önbelleği, bazı SMP ve şemsiye tarifleri süre uyarısıyla tamamlandı. Eski pencere alanını yeniden çizimden çıkaran mutasyon, iki derleyicide ilk sürükleme karesinde (176, 120) pikselinde beklenen arka plan yerine önceki kenarı bıraktı. Ham tanı `build/dalga45/18-mutasyon.log`.

## Ek 1 — Bilimsel hesap makinesi ve geçmiş

- F2 temel ve bilimsel kip arasında geçer. Bilimsel kip `kok`, dereceyle `sin` ve `cos`, ve `us` işlevlerini üç ondalık basamağa kadar hesaplar. Yukarı ve Aşağı son 16 ifadeyi geri çağırır. Önceki sonuçlar sayfa tuşlarıyla kaydırılabilir. [QEMU ekranı](dalga45_ekranlar/ek01_bilimsel_hesap.png)
- C ve öz derleyicide birim kapısı karekök, trigonometrik değerler, üs sınırları ve sıfıra bölmeyi sınadı. QMP sayısal sonuçları, negatif karekök hatasını ve geçmişten getirilen ifadeyi etkin girdi satırında doğruladı. Eski uygulama, kabuk kılavuzu ve Yardım penceresi kapıları ile lint geçti.
- Bilimsel değerlendirmeyi temel hesapla değiştiren mutasyon iki derleyicide ELF üretti ve `= 1.414` piksel kapısına takıldı. Kullanıcı ELF'inin metin eşitliği bağlantısı [C45-004](codex45_bulgular.md#c45-004--x86-kullanıcı-elfi-metin-eşitliği-yardımcısını-bulamıyor) kaydında. Günlükler `build/dalga45/ek01-*.log`.

## Ek 2 — Notlar için Markdown görünümü

- `notlar listele --markdown [etiket]` başlıkları, liste maddelerini ve kalın vurguyu terminalde biçimlendirir. Eşleşmeyen yıldızlar metinde korunur. [QEMU ekranı](dalga45_ekranlar/ek02_notlar_markdown.png)
- C ve öz derleyicide QMP düz listeyi, başlık rengini, liste işaretini, terminalin kalın vurgu rengini ve kapanmayan işareti doğruladı. FAT'ta not defterinin baytları eşleşti. Eski ext2 not arama ve dizin kapısı ile lint geçti.
- Markdown seçeneğini düz listeye yönlendiren mutasyon iki derleyicide ELF üretti ve renkli başlığın piksel kapısına takıldı. Günlükler `build/dalga45/ek02-*.log`.

## Ek 3 — Masaüstü simgelerini yerleştirme

- Simgeler fareyle taşınır ve 72 piksellik ızgaraya hizalanır. Dolu hücre taşımayı reddeder, Esc sürüklemeyi iptal eder. Kurulu sistem koordinatları `/ev/.masa_simgeleri` dosyasında saklar. [QEMU ekranı](dalga45_ekranlar/ek03_simge_dose.png)
- C ve öz derleyicide QMP yeni simgenin gövde ve etiketini, eski alanın temizlenmesini, dolu hedefi, iptali, yeni konumdan çift tıklamayla açılışı ve yeniden başlatmayı doğruladı. FAT kaydı dört koordinatla birebir eşleşti. Ölçek, çözünürlük ve oturum gerileme kapıları iki derleyicide geçti.
- Izgara hizalamasını atlayan mutasyon iki derleyicide ELF üretti ve beklenen simge sınırının (464, 240) pikselinde yakalandı. Günlükler `build/dalga45/ek03-*.log`.

## Ek 4 — Yerel saate bağlı otomatik tema

- x86 Ayarlar penceresinde F11 otomatik temayı açar veya kapatır. Yerel saat 07:00 dahil ve 19:00 hariç açık tema kullanılır. Diğer saatlerde koyu tema uygulanır. RTC okunamadığında veya özellik kapatıldığında elle seçili tema kullanılır. [QEMU ekranı](dalga45_ekranlar/ek04_otomatik_tema.png)
- C ve öz derleyicide QMP, UTC+03:00 ayarıyla yerel 07:00'de açık uygulama ve görev çubuğu piksellerine canlı geçişi, 19:00'da koyu açılışı, F11 ile değişiklikleri ve yeniden açılışta elle seçili temanın korunmasını doğruladı. FAT incelemesi otomatik kip ayarını ve elle seçilen temanın ayrı kaydını doğruladı. Birim kapısı yinelenen ve geçersiz tema ayarlarını reddetti.
- Sabah sınırını 08:00'e alan mutasyon iki derleyicide ELF üretti ve açık tema piksel kapısına takıldı. Dalga 43 ayarlar kapısı ve lint geçti. Günlükler `build/dalga45/ek04-*.log`.

## Son sürücü takımı düzeltmeleri

- İlk teslim koşumunda Dalga 42 kılavuzunun başlığı yeni kısayol satırları yüzünden ekran dışına kaydı. Kâhin artık tüm görünür kabuğu aynı Markdown çıktısından üretilen piksel modeliyle karşılaştırıyor. Eski seri çıktı denetimi korunuyor. İki derleyicide düzeltilen kapı geçti.
- Dalga 44 pil kâhini, yeni klavye etiketinin pil gövdesini örttüğünü gösterdi. Pil ağ ve güç göstergelerinin arasına taşındı. QMP, TR-Q etiketiyle birlikte %65 şarj piksellerini ve pil olmayan konukta boş alanı iki derleyicide doğruladı. Türkçe Q/F ayar ve yeniden açılış kapısı da tekrar geçti. Günlükler `build/dalga45/son-kilavuz-tekrar.log` ve `build/dalga45/son-pil-tekrar.log`.
- Karma bellek yükü, Dosyalar'dan boşalan yuvada açılan terminalin eski başlığını Alt+Tab sırasında okuyabildiğini gösterdi. İki derleyicide tek başına koşulan yük de masaüstünün sayfa hatasıyla kapanmasını tekrarladı. Yuva başlığı, yuvanın yeni bölgesinde her açılışta başlatılıyor. QMP iki derleyicide Dosyalar → Terminal geçişinden sonra `Terminal 2` önizlemesini doğruladı. Eski başlığı koruyan mutasyon iki derleyicide bu piksel kapısına takıldı. Günlükler `build/dalga45/son-gecis-*.log`. Boş dizi atamasının öz derleyici davranışı [C45-005](codex45_bulgular.md#c45-005--öz-derleyicide-işaretçi-alanına-boş-dizi-ataması) kaydında.
- Yuva düzeltmesinden sonra 155 saniyelik karma yük C'de 80,0, öz derleyicide 96,7 bayt/olay ölçtü. İki sonuç 420 bayt/olay tavanını sağladı. Günlük `build/dalga45/son-bellek-kisa-duzeltme.log`.
- Son takım tekrarında AC97'nin art arda yazdığı iki parça bir 960 çerçevelik ölçüm bloğunu paylaştı. Kâhin ortak sınır bloğunu tanır ve iki kanalın frekansını, üç parçanın sırasını ve örnek sayısını denetler. Önceki kayıt kabul edildi. Ters PCM mutasyonu reddedildi.
- Aynı koşumda %150 sürükleme ölçümüne 2.304 piksellik saat yenilemesi denk geldi. Kâhin sayaç farkından bu alanı ancak QMP'de ayrı saat dikdörtgeninin içeriği değiştiğinde düşer. Her sürükleme karesi için 102.240 piksel koşulu korunur. Müzik ve profil kapıları tek başına üçer kez iki derleyicide geçti. Dört profil turu saat yenilemesini doğruladı. Günlükler `build/dalga45/son-kahin-izole-*.log`.
- Ardından müzik ve profil tam sürücü koşumunda geçti. Alarm kâhini, 3.853 çerçeveli ve 3.724 etkin örnekli geçerli bir AC97 kaydını reddetti. AC97 süresi etkin ilk ve son çerçeveyle ölçülüyor. 800 Hz sinüsün sıfır geçişleri etkin örnek denetimine katılıyor. İki ayrı sinüs kesitinin dalga biçimi karşılaştırması korundu. Önceki kayıt geçti ve 2.160 çerçeveli tek ton reddedildi. HDA ve AC97 alarm kapısı üç tekil koşumda iki derleyicide geçti. Günlükler `build/dalga45/son-alarm-izole-*.log`.

Spark üzerinde `4c980941` için `make -k -j4 --output-sync=target -f tests/drivers/Makefile.drivers test-drivers` 12 dk 11 sn sürdü ve çıkış 0 verdi. 21 Dalga 45 kapısı ile önceki sürücü gerilemeleri tamamlandı. Son kısa karma yükte masaüstü bölgesi C ile 80,8 ve öz derleyiciyle 97,6 bayt/olay arttı. Lint geçti. Ham çıktı `build/dalga45/son-test-drivers-teslim.log` altında.
