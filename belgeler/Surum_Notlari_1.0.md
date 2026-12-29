# KEMGU 1.0 sürüm notları · Taslak

KEMGU ile ilk programını derleyebilir, ardından KEMGU-OS'u sanal makinede deneyebilirsin. [1.0 kabul tablosu](KEMGU_1.0_Hedefi.md#durum-tablosu) açık işleri gösteriyor. [Kaynak uyumluluğu sözü](surum/1.0.md#uyumluluk-sözü-neyi-kapsıyor) henüz taslak. <!-- Kanıt: make calistir_kurulum, make calistir_kurulum_qemu, make calistir_dil_tanimi -->

**Kurulum.** [Kurulum kılavuzundan](kurulum/README.md) sistemine uygun paketleri kur. Linux ARM64 ve x86_64 için depo kökünde `make all build/kdl_runtime.o` çalıştır. Windows x86_64 için MSYS2 UCRT64 terminalinde kılavuzdaki Clang yolunu ayarla ve `mingw32-make all build/kdl_runtime.o` kullan. Clang depodaki başlangıç kodunu bağlar, ardından KEMGU kendi derleyicisini derler. <!-- Kanıt: make calistir_kurulum, make calistir_tohum_prova, make calistir_codegen_bootstrap -->

[İlk programı](../README.md#ilk-program) çalıştır. Önce `42`, örneği değiştirdikten sonra `21` görmelisin. Temiz kurulum provası Linux ARM64 üzerinde bu çıktıları ve dil sunucusunun bağlantısını denetler. Diğer iki konak için [tohum ve paket denetiminin kapsamına](surum/1.0.md#hangi-ortamı-seçmeliyim) bak. <!-- Kanıt: make calistir_kurulum, make calistir_tohum_prova -->

## Denenebilen özellikler

- [Dil kitabında](kitap/01-baslangic.md) örneklerin çıktısını ve hatalı programlarda beklenen tanı kodlarını karşılaştırabilirsin. <!-- Kanıt: `make calistir_kitap` -->
- Linux'ta [QEMU kurulumunu](kurulum/qemu.md) izleyerek ARM64 virt seri kabuğunu veya x86_64 UEFI sistemini aç. x86_64 için sanal USB'den kabuk, imzalı ağ açılışından masaüstü deneyebilirsin. <!-- Kanıt: `make calistir_kurulum_qemu` -->
- [Kullanıcı kılavuzundaki](KEMGU_OS_Kullanici_Kilavuzu.md) komutları kabukta dene. Dosyalar uygulamasından yardım metnini düzenleyicide açabilirsin. <!-- Kanıt: `make calistir_kilavuz` -->
- İki sanal mimaride terminali, dosya yöneticisini, düzenleyiciyi, resim görüntüleyiciyi, ayarları ve görev yöneticisini klavye ve fareyle açıp kapatabilirsin. Bu altı uygulamanın [son listesi](KEMGU_1.0_Hedefi.md#durum-tablosu) onay bekliyor. <!-- Kanıt: `make calistir_masa_eslik117`, `make calistir_masa_kabul120` -->
- Seri kabukta Ctrl+C yazdığın satırı veya `bekle` komutunu iptal eder. Arka plandaki iş sürer. `sonuc` komutu 130 gösterir. <!-- Kanıt: `make calistir_kapanis111` -->

## Kaynağını güncelle

- Kilit, semafor, bariyer, soket ve dosya tutamaçları kendi tiplerini kullanır. Örneğin `değişken k: metin = kilit_olustur();` satırında türü kaldır veya `KilitTutamacı` yaz. Kapatılmış tutamacı yeniden kullanmak ya da ikinci kez kapatmak programı durdurur. [Tutamacın ömrü](dil/KEMGU_Dil_Tanimi_1.0.md#dt-yer-003) bu kuralı açıklar. <!-- Kanıt: `make calistir_tutamac`, `make calistir_dil_tanimi` -->

## Bilinen sınırlar

- [Negatif girdileri](../docs/drivers/codex155_bulgular.md) çağrıdan önce denetle. `fibonacci(-3)` bugün −3, `faktoriyel(-3)` ise 1 döndürüyor. Bu girdilerde hata bekleyen kod sonucu yanlış yorumlayabilir. <!-- G186 · Kanıt: calistir_kabul155 (kaynak), `make calistir_bellek_bitti` (taşma sınırı) -->
- Aynı veriyi birçok seçenekte taşıyan türleri çok derin iç içe kurarsan derleme sırasında bellek tükenebilir. [Üretim testleri](../docs/drivers/codex155_bulgular.md) bu yüzden ürettikleri türlerin genişliğini sınırlıyor. <!-- G159 · Kanıt: `make calistir_uretken`, calistir_kabul155 -->
- [Uzun oturum deneyi](../docs/drivers/codex111_bulgular.md) tarayıcıda aynı sayfayı açma ve düzenleyicide tek tek karakter değiştirme gibi belirli işlemleri tekrarlıyor. Büyük metinleri topluca değiştirdiğinde veya saatlerce farklı sayfalar açtığında aynı bellek kullanımını varsayma. <!-- G245 · Kanıt: `make calistir_bellek111_uzun` -->
- [Fiziksel makine kabulü](../docs/drivers/codex120_bulgular.md) açık. G6'da sekiz saatlik masaüstü ve 24 saatlik hizmet kaydı bekleniyor. ARM64 kartta kabuk ve işlemciler arası kuyruk deneyi bekleniyor. QEMU'daki kuyruk deneyinde bariyerler kaldırıldığında da veri kaybı görülmedi. <!-- Kanıt: `make calistir_masa_kabul120`, `make calistir_pi_kuyruk`, calistir_kabul155 -->
