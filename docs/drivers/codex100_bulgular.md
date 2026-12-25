# Dalga 100 · H6 boşluk ölçümü

Taban `5638dc5e`. Kod değişikliğinden önceki inceleme. **Eksik** sözcüğü doğrulanmamış işi gösterir. X = `calistir_x86_kabul89`, E = `calistir_x86_ek89`. Bunlar QEMU kanıtıdır. H5 donanım, ağ ve uzun oturum kabulü bu dalın dışındadır.

| H6 maddesi | Var olan kapı ve kanıt | Ölçmediği iş |
|---|---|---|
| GOP ve seri kayıt | `calistir_x86_masaustu_pxe` hazır satırı, dört RGB özeti, `masa89_8s` tam HD | Eksik · 1366 genişlik ve dolgulu fiziksel satır, aynı kuraldan çevrimdışı karşılaştırma |
| Pencereler | `dalga42-cizim`, `dalga45-doseme` kenar ve köşeler, `calistir_arm_girdi89` iki giriş yolu | Eksik · x86'da on pencere, yüz kapanışın boş çerçeve farkı |
| Terminal | X echo, `dalga45-secim` girdi seçimi | Eksik · geçmişten panoya, kesme ve Türkçe sarılmış çıktının yeniden dizilmesi |
| Dosyalar | `dalga42-dosyalar` RAM'de taşıma ve silme, E diskte dolu ve iptal | Eksik · klasör oluşturma komutu yok, çakışma ve taşıma sonrası FAT doğrulaması |
| Düzenle | X Türkçe kayıt, `dalga43_masaustu.py` içindeki duzenle_kos ve duzenle_kapanis_kos değişim ve uyarı | Eksik · aynı dosyanın değiştir, geri al, yinele ve uyarı sonrası baytları |
| Görüntüleyici | X PNG, `dalga43-galeri` PNG, JPEG ve gezinme | Eksik · dosyadan açılan görüntüleyicide iki biçim için yakınlaştırma ve komşu dosya |
| Ayarlar | X ölçek ve kip iptali, E bozuk ayar, `dalga43-ayarlar` kalıcılık | Eksik · bütün değiştirilebilir satırlar için etki, ret ve ikinci açılış birlikte |
| Görev yöneticisi | X kendi PID reddi, `dalga43-gorev` çocuk sonlandırma ve grafik | Eksik · kabuk sayılarıyla aynı ölçümün karşılaştırması |
| Uygulama piksel kâhini | X altı başlık ve PSF kesitleri, PNG matrisi | Eksik · yukarıdaki işlerin ara ve son kareleri |
| Sekiz saat | `masa89_8s`, `calistir_x86_masaustu_dayanim_uzun` | Kısa tur sekiz saat kanıtı vermez. Uzun takım entegrasyona bırakıldı. |

## GOP ve seri kayıt

OVMF, 1366×768 için BILGI 5–8 alanlarında 1366, 768, 5464 ve 1 döndürdü. İlk denemede uygulama, Ayarlar menüsündeki altı kipte bulunmayan bu boyutu kullanmadı. Başlık doğru olsa da duvar ve çubuk yanlıştı. Başlangıç artık çizicinin desteklediği sınırlar içinde gerçek GOP boyutunu alıyor.

Bu makinedeki QEMU std VGA, 1366 isterken 1360 genişlik ve 5440 bayt adımla tarıyor. QMP ekran dökümü bu adımda aynı video belleğiyle eşleşti. Yerel 1366 kipinde dört özet GOP belleğini doğrular. Görünen tam 1366 alan için ek EFI deneyinde OVMF'nin gerçek 1920×1080 tamponunda ilk 1366×768 alanı kullandık. Satırın 554 piksellik kalanı dolgu. Bu deneyde hem QMP ekran dökümü hem GOP belleği modelle eşleşti. Fiziksel ekran sınanmadı.

`python3 -B tools/kapi/ekran100.py --uret` bağımsız PSF çiziminden üç kipin ilk karelerini hesaplar. `--gunluk DOSYA` tek açılışın çevrimdışı seri kaydını aynı hesapla karşılaştırır. Saat, ağ, pil ve bellek göstergeleri çubuk örneğinin dışında kalır. Çizim bölgeleri ve RGB sırası `tests/qemu/masa_ozet.py` içindedir.

## Uygulama kabulü

Yeni kapı `make -j1 calistir_x86_masa100 D100_GORSEL=build/d100/resimler`. Her iş ayrı FAT imajıyla başlar. QMP'den gelen ham renkler ve PSF glifleri karşılaştırılır. Aşağıdaki bağlantılar 1280×800 karelere gider.

| İş | Gözlem ve sınır |
|---|---|
| [Terminal](codex100_terminal.png) | 32 hücreye sığmayan Türkçe metin Super+Sol ile tek satır oldu. Seçim varken Ctrl+C kopyalar. Seçim yokken çalışan çocuğa desteklenen 15 numaralı sonlandırma sinyali gider. 1002 satırlık çıktıdan 994'e ve tekrar sona dönülür. Genişletme görünür satırları birleştirir. Geçmiş halkası eski adımıyla kalır. |
| [Dosyalar](codex100_dosyalar.png) | F4 ile klasör, F5 ile kopya, F6 ile taşıma ve ad değiştirme, Delete ve E ile çöp. `Hedef zaten var` uyarısından sonra eski dosya korunur. Konak FAT okuyucusu her iki 1792 baytlık kopyayı ve ara adların yokluğunu kontrol eder. Dolu disk senaryosu mevcut `calistir_x86_ek89` içinde. |
| [Düzenle](codex100_duzenle.png) | Ctrl+H iki değişim, Ctrl+Z, Ctrl+Y ve Alt+F4 uyarısında H. Ctrl+S sonrası konakta `xyeni yeni ğüşıöçİ` UTF-8 baytları birebir karşılaştırılır. |
| [Görüntüleyici](codex100_resim.png) | PNG ve JPEG için 256×120 pikselin tümü sığdırılmış ve 2× görünümde karşılaştırılır. 0 ile sığdır, oklarla geçiş, bozuk PNG'den iki adım geri. JPEG örneği dört farklı gri düzey kullanır. |
| [Ayarlar](codex100_ayarlar.png) | Dalga 43'ün iki açılışlı tema, ölçek, duvar, klavye, saat ve IPv4 turu kullanılır. `calistir_x86_ayar100` ayrıca bozuk ekran kaydı, efekt, parlaklık, boşta kalma ve tekrar ayarlarını yeniden açar. %75 parlaklıkta RGB kanalları ve gölge ölçülür. 60 saniyelik ayar ikinci açılışta okunur. F6 ile 15 ve 5 saniye seçilir. Dört noktanın karardığı, Boşluk ile ekranın geri geldiği ve diskte son değerin kaldığı doğrulanır. |
| [Görev yöneticisi](codex100_izleyici.png) | Bağımsız seri kabukta `bilgi`, `ps` ve `ag istatistik` çıktıları pencereyle karşılaştırılır. Çocuk PID'si onaylanıp sonlandırıldıktan sonra liste ve boş çerçeve sayısı yeniden okunur. |

### Ayar kaydı

x86 grafik sürecinin mevcut ayar yazma çağrısında tür 14 yalnız `/ayarlar/ekran` dosyasına iki bayt yazar. İlk bayt 25, 50, 75 veya 100 yüzdesidir. İkincisi beş saniye biriminde 1, 3, 12 veya 60'tır. Konuk yazmadan, uygulama okurken denetler. Eksik veya bozuk kayıtta %100 ve 300 saniye kullanılır. Kayıt başarısız olursa parlaklık geri alınır. Eski erişim kaydının biçimi korunur.

### Pencere ve bellek

`calistir_x86_pencere100` fareyle ve tuşlarla açma, taşıma, döşeme, odak ve kapatmayı ayrı ayrı yürütür. 64×48 alt sınırı ve iki kenar pikselden denetlenir. On pencere sonrası yüz defa aynı terminal yuvası açılıp kapatılır. İlk değerle her onuncu kapanış karşılaştırılır. Bu ölçüm çekirdek çerçevelerini kapsar. Süreç içi her tahsisin ömrünü tek başına kanıtlamaz.

### Kabuk ve konak

`calistir_x86_kabuk100` tek ve çift tırnakta on simgeyi hem yalın hem yönlendirmeli dener. İşleç arama ve sözcük ayırma aynı tarayıcıyı kullanır. `calistir_ekran100` ayrıca site paketleri kapalı iki Python alt sürecinde eksik modül adını ve çıkış kodunu sınar. Gerçek gereksinimler `make kabul87_paketler` ve `make -f Makefile -f tests/drivers/mk/90-stdlib.mk kahin90_paketler` ile tek başına denetlenebilir.

## Klavye ve rehber karşılaştırması

`calistir_x86_klavye100` oturumu PS/2 klavyeyle açar. Dosyalar içindeki adın satırı kareden bulunur. Tab ve Enter ile seçilir. Fare olayı gerekmeden altı pencere kullanılır. Sonunda konak yeni klasörü ve değiştirilen belgenin UTF-8 baytlarını doğrular.

Ana kılavuzun Uygulamalar tablosu ilk işlemleri veriyordu. [İlk oturum rehberinde](../../belgeler/kullanici/README.md#masaüstü-uygulamalar-ve-ayarlar) terminaldeki seçim ve kesme ayrımı, Dosyalar'daki F4 ve çakışma uyarısı, Düzenle'deki H yanıtı, görüntüleyicinin sığdırma ve gezinme tuşları, Ayarlar'daki F4–F6 satırları ve Görev yöneticisindeki PID onayı ekranlarla eşleştirildi.

## ARM64 RAMFB

`make -j1 calistir_arm_masa100` aynı 1024×768 oturumunda Dalga 89'un altı uygulama senaryosunu ve Dalga 100'ün ek adımlarını çalıştırır. İlk denemede konak FAT üreticisinin kök dizin sınırına ulaştık. Ek JPEG ve not için ayrı bir EK dizini kullanıldı. İki açılışta da aynı sanal disk kullanıldı.

| Uygulama | ARM64 üzerinde doğrulanan | x86 ile kalan fark |
|---|---|---|
| Terminal | Türkçe komut çıktısı ve hatalı komut | RAMFB tek satır çıktı sunuyor. Uzun geçmiş, pano, kesme ve yeniden dizme ölçülemedi. |
| Dosyalar | Adla arama, dizin açma, onaylı silme ve çöp kutusundan kurtarma | Pencere içinden klasör oluşturma, kopyalama ve taşıma komutları yok. |
| Düzenle | Türkçe ekleme ve silme, arama, kirli belge uyarısı, iki dosyada FAT baytları | Ara-değiştir ve geri al/yinele tuşları yok. |
| Görüntüleyici | PNG, dört tonlu JPEG, 544×304 piksel, bozuk PNG ile Dosyalar'a dönüş | Yakınlaştırma ve komşu resme geçiş yok. Bozuk biçimi Dosyalar bildiriyor. |
| Ayarlar | Geçersiz duvar yolu, 1× ve 2×, kaydın FAT baytları ve ikinci açılış | Ekran ayarları RAMFB'ye özgü. x86 GOP kaydı kullanılmıyor. |
| Görev yöneticisi | Bellek, serbest alan, aygıtsız ağda sıfır bayt, Delete ile salt okunur uyarısı | Süreç seçimi ve sonlandırma yok. |

RAMFB'de Ctrl+N ve Alt+F4 ile yüz turda her iki başlık doğrulandı. Tek işlemcili ARM konuğunda ayrı SMP çerçeve rezervi yok. Boş çerçeve eşitliği yalnız x86'da ölçüldü. ARM uygulama işleyicileri kapsam dışındaki `runtime/mimari/arm64/kem_vfs_hw.kem` içinde. Bu dosya değiştirilmedi.

## 1.0 sonrası

Bu turda H5 ve H6 dışında bir özellik eklenmedi.
