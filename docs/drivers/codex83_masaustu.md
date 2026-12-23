# H6 · Masaüstü uygulamalarının piksel denetimi

`drivers/uygulama/masa_menu.kem` içindeki `menu_varsayilan` ve başlık eşlemeleri,
`test/kullanici/masaustu.kem` içindeki pencere türleri ve olay işleyicileri
birlikte incelendi. Görevde sayılan altı uygulamanın altısı da mevcut ve altısının
da önceden piksel kâhini vardı. Sistem izleyici menüde Görev yöneticisi adıyla
yer alıyor. Altı pencere tek masaüstü sürecinin parçası.

| Uygulama ve menü sabiti | Önceden var olan piksel ve iş denetimi |
|---|---|
| Terminal · MENU_TERMINAL | `masa_olay.kayit` tuşla girilen a harfini bağımsız tam kareyle eşleştirir. Geri silme ilk kareyi geri getirir. `erisim_kos` komut çıktısını da denetler. |
| Dosyalar · MENU_DOSYALAR | `dosyalar_kos` dizin ve bölüm listesi, F5 kopyala, F6 taşı, silmeyi iptal ve onay adımlarını ekrandan izler. Son listeyi kabuktan okur. |
| Düzenle · MENU_DUZENLE | `belgeler_kos` iki metni ayrı pencerelerde düzenler. Ctrl+S ve Kaydedildi satırından sonra iki dosyayı kabuktan okuyarak içeriklerini denetler. `masa_temel` kaydetmeden kapatmayı sınar. |
| Görüntüleyici · MENU_GORUNTULEYICI | `masa_temel` Dosyalar'dan çift tıklamayla PNG açar. 4×3 örnekten hesaplanan 256×120 RGB alanını karşılaştırır. `belgeler_kos` bozuk resim yolunu da çalıştırır. |
| Ayarlar · MENU_AYARLAR | `erisim_kos` F2 ile 1× ve 2× yazıyı, F3 ile karşıt temayı, terminalde renk ve ölçek değişimini ve geri dönüşü denetler. Bu sınama aynı oturum içindedir. |
| Görev yöneticisi · MENU_IZLEYICI | `dalga43_gorev.kos` bir süreç çalıştırır. CPU payı, bellek grafiği, geçmiş, iptal ve sonlandırma onayını ekrandan izler. Boş çerçeve sayısının geri geldiğini ayrıca denetler. |

`*_kos` işlevleri `tests/qemu/dalga42_masaustu_kahin.py` içinde.
İşlevsel kapılar sürücü Makefile'ındaki `dalga42-dosyalar`, `dalga42-belgeler`,
`dalga42-erisim` ve `dalga43-gorev`. Bölüm C'de bu dört hedefin iç tarifleri doğrudan çalıştırıldı.

## Pencereler

`calistir_x86_masaustu_pxe` içinde `tests/drivers/uart/masa_tur.py` Alt+F1 ve
Enter ile açar, Alt+Tab ile iki yönde odak değiştirir, fareyle taşır, Meta+Sağ
ve Meta+Yukarı ile yarım ve çeyrek döşer, küçültür, çubuktan geri getirir ve
Alt+F4 ile kapatır. Sıra ve görünür alanlar bağımsız piksel modeliyle karşılaştırılır.
`masa_gecis.py` aynı açılışta 50 masaüstü ve kabuk geçişini ölçer.

## Bu dalgada eklenen denetim

`calistir_x86_masaustu_temel` zaten kök takımda. QMP ekranından okunan RGB
baytları ve konakta hesaplanan referans için SHA-256 karşılaştırılır. Birebir
bayt denetimi korunur. Terminal yazma ve geri silme de bu oturumda çalışır.

Açmadan önce ve kapandıktan sonra QMP ile konuk durdurulup fiziksel ayırıcının
bit haritası okunur. Yalnızca boş sayısı değil, bütün bitler aynı olmalıdır.
Canlı kullanıcı tahsisleri ve süreç sayısı da sıfıra dönmelidir. İlk bağımsız
ölçümde 15 piksel karması, 94.020 → 90.426 → 94.020 boş çerçeve ve
0 → 1.746.752 → 0 canlı kullanıcı baytı görüldü. Tek açılış 28,52 sn sürdü.

Çekirdek yığını kabukta da değişebildiğinden toplam çekirdek yığını için
mutlak eşitlik kullanılmadı. Deneysel üç kapanış 8.417.728, 8.417.728 ve
8.352.112 bayt verdi. Uzun dönem artış ölçümü ayrı dayanım kapısında kalır.
