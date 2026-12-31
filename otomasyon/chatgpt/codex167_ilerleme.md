# Dalga 167 · Geniş takımın kalan kapıları

29 Aralık 2026, 12.43 TSİ · Taban `5d9cdc6d0`. Dış koşucudan gelen iki salt okunur günlükte 60 hedef var. Önceki dönüş kodu ve süre için tam günlüğün sonundaki tarif tablosunu kullandım. Bu dalda yalnız tekil hedefler ve denetimler çalışıyor. Paralel koşum eki gereği teslim takımını Claude çalıştıracak.

- 12.48 · Güç düğmesi sonrası kayıt denetimi her iki derleyici adıyla geçti. ARM açılışı KVM’de 39,36 ms, fare sınaması değişiklik gerektirmedi.
- 12.54 · Disk güncellemesinde doğrudan Python çağrısının modül yolu düzeldi. A/B, HTTPS kurulumu ve kanal geçti.
- 12.58 · QEMU’suz denetim 265 betiği ve 182 senaryo eşlemesini yükledi. Üç kısa sözleşme testi ve yerleşim denetimi geçti. Yerel JDK 25 ile iki uç doğrulandı.
- 13.08 · Güncelleme bildirimi de geçti. Kısa dayanıklılık, çekirdek yüzdeleri ve kare profilinde ilk engelin arkasındaki adımlara ulaşıldı. Sıfır çizim ve sunum sayacı basış olayına ait.
- 13.15 · Arama ve kilit ekranı geçti. Görev geçmişinde 61 konuk saniyesi 90 konak saniyesine sığmadı. Durağanlık ve toplam süre için ayrı tavan kullanan bekleyiciye konuk tikini verdim.
- 13.19 · Çift desen uyarısını giderdim. Kapı kaydı, kapsam ve bütçe geçti. Koşucu atlama özeti eski ifadeyi koruyor. Belge bağları ve Belge154 geçti. Belge envanteri yalnız depo kökü ve belgeler altındaki sayfaları sayıyor. Bu dalda bu iki alana sayfa eklenmedi. ChatGPT köprüsü 322 sınamayı geçti.
- 13.22 · QEMU açmadan 374 Python girişini ve 228 senaryo eşlemesini denetledim. Dört bozma ayrı süreçlerde 1, 2, 1, 1 ile reddedildi. Geniş kayıt başlıktan ibaret. Uyarı görüldü, zorunlu kip 1 döndü. Seçici önizlemesi `test_tumu` verdiği için `test_secili` çalıştırılmadı.
- 13.24 · Sanal masa, takvim, ağ durumu ve ağ ayarları geçti. ZIP yazma ikinci açılışta önceki uyarıda kalıyordu. EFI açıklaması, durum satırının bir üstünde. Kutu ve satır denetimleri düzeltildi.
- 13.32 · Kural sabotajı 2 döndü. İlk referans tablosunda 475 farklı satır var, C167-001. 142.445 deney ve 652/672 iz ölçüldü. Her iki kaynak kayıtla da karşılaştırıldı.
- 13.37 · F5, on örnek program, iki ses aygıtı, güç ayarı, oturum tercihi, grafik güncelleme, masaüstü sesi, pil ve ekran geçti. Çizim senaryosunda gerçek Bash seçimi ve QMP piksel eşitliği geçti. Donanım, uyku ve yeniden başlatmada tek işçiyle iki derleyiciyi sıraya aldım.
- 13.41 · Dalga 56 ilk denemede T040 807 ve T002 817/825 tekrarlandı (3.167,81 sn). Eksik runtime modülüyle birlikte ikinci koşum başladı. Süre bütçesi aynı.
- 13.47 · ARM konsolu ve Dalga 53 ilk açılışı KVM, Dalga 51 EFI yuva denetimleri TCG ile geçti. İki bildirim hedefi de geçti. Kapı kodları yerleşim, senaryo, sabotaj, kayıt, kapsam, bütçe, Belge154 ve köprü için 0.
- 13.54 · QMP güç, bellek baskısı ve 100 yeniden açılış geçti. Çökme sınamasında ısınma sonrası yedi sayaç sonda da aynı.
- 14.07 · Görev geçmişi 6.100 tik, 61,06 konak saniyesi. Boş çerçeve sayısı 43.788 → 40.194 → 43.788. Saat farkını basamaklardan hesaplayınca profil 12 karede 891.576 piksel verdi.
- 14.10 · Kısa dayanıklılık dört turda 103,278 sn, 2 blok ve 70.816 bayt. Yerleşim164, Sabotaj158, Senaryo167, kapı kaydı, kapsam, bütçe, Belge154 ve belge bağları geçti. ChatGPT köprüsü tekrar 322/322.
- 14.11 · ARM açılışında doğrudan TCG ölçümü 49,33 ms ile 40 ms sınırını aştı. Dış TCG 49,53 ms, yerel KVM 39,36 ms. Eski yavaş yolu ayrıca ölçmek için yalnız build altında bir kopya hazırladım.
- 14.16 · Donanım, uyku (S3 açık ve kapalı), USB, yeniden başlatma, EFI ayarı, ZIP yazma, ağ ayarı ve Ext2 izinleri geçti. Toplam 58/60. Dalga 56 artık T040 yerine tahsis reddi veriyor. Genel tahsis ile dizi büyütme ayrı iletiler üretiyor. Dönüş kodu 3 ve tam ileti karşılaştırması korunarak yeni koşum başladı.
- 14.18 · Dalga 56’da sonraki IR ve FAT denetimlerini ayrıca build kopyasında denedim. Yalnız bu ara deneyde pahalı iki komutu atladım. Sonuç tablosunda baştan sona gerçek hedefin kodunu kullanıyorum.
- 14.20 · Yedişer açılışın hızlı ve yavaş yol ortancaları TCG’de 45,52 ve 146,15 ms, KVM’de 11,88 ve 136,58 ms. KVM 40 ms sınırında kaldı. TCG’ye 75 ms tanımladım. Tam tanı yolunu süreye bakmadan reddeden denetim, yavaş kopyada 1 döndü.
- 14.24 · Çekirdek S3 vektörünü yalnız TCG kimliğinde kuruyor. Dalga 44 uyku ve 51 güç ayarı TCG’de geçti. Dört gerçek betiğin beş eksik önkoşulu ayrı ayrı sınandı. Her biri tam bir ATLANDI satırı üretti.
- 14.25 · ARM tarifine seçenek ekleyince kapı kapsamı eski çağrıyı aradı. TCG sınırını 167 alt tarifinde hedefe özel değişkene taşıdım. Kapsam 631/631. Seçici önizlemesi yine tam takım seçti. Paralel koşum eki gereği çalıştırılmadı.
- 14.29 · İçe aktarma yolları için yalıtılmış ikinci giriş eklendi. Ses, A/B, güncelleme, kanal ve bildirim tekrar geçti.
- 14.32 · Son tarifle TCG 37,23 ms, KVM 10,79 ms. Fare ilk ölçüm ve iki tekrarında geçti. 4 sn sınırı aynı.
- 14.38 · Son kodla calistir_senaryo167, calistir_yerlesim164, calistir_sabotaj158, calistir_kapi_kayit, calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_belge_baglari, calistir_belge154 ve calistir_chatgpt_kopru döndü. Dokuzunun da çıkışı 0. 374 betik, 228 eşleme, 5 birim sınaması ve dört zorunlu bozma. Köprüde kart ve 322 test geçti.
- 14.44 · dalga56-oz tam koşum 1.663,45 sn, çıkış 0. Parça 342,64 ve tam birim 1.271,52 vCPU saniyesi. Bellek reddi, 42, simge sınırı, 64 KiB ve 131.073 bayt ile disk karşılaştırmaları geçti. [Hedef tablosu](../../docs/drivers/codex167_bulgular.md) 59 geçti, 1 kaldı, 0 konak atlaması. C167-001 kapsam dışı sabit tablo farkı.

## Kapanış

29 Aralık 2026, 14.46 TSİ · Yaklaşık 2 saat 3 dakika. Listedeki 60 hedefin hepsi tekil olarak çalıştırıldı. 59 geçti. Kural sabotajı C167-001 ile açık kaldı. Ek deneylerde iki hızlandırıcı, yavaş yol, üç fare koşumu ve eksik araçlar sınandı. Görev metninde ayrı ek havuz bulunmuyor.

- `make -j1 uretilenler_yenile` bir kez çalıştı. 65 dosyadan 2 harita yenilendi. Sürücü tablosunda 24 satıra calistir_senaryo167 eklendi, kapı çıkarılmadı.
- Son kontrolde calistir_uretilenler (65/65), lint, calistir_belge_baglari, calistir_belge154, calistir_kapi_kayit, calistir_kapi_kapsam ve calistir_kapi_butcesi çıkış 0. Belge envanterine giren yeni sayfa yok.
- `git diff --check 5d9cdc6d0` ve görev kapsamı denetimi geçti. Dal aynı kaldı. Tam, geniş ve uzun dayanıklılık takımı çalıştırılmadı. Geniş koşum kaydı boş olduğu için yerleşim teslim denetimi hâlâ reddediyor.
