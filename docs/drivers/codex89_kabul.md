# H6 uygulama kabulü

Taban 32937de5. 24 Aralık'ta iki eski kapı da çalıştı. X, `calistir_x86_masaustu_temel`
ve A, `calistir_arm_masa_eslik`. PSF hücreleri bağımsız font verisinden, PNG
dikdörtgeni küçük RGB matrisinden hesaplanır. X kapanışta ilk gövdenin bütün
baytlarını, A ise geri gelen başlığı denetler. Çizgi o iki kapıda eksik kanıttır.

| Uygulama | Aç | Asıl iş | Kaydet veya uygula | Hata yolu | Kapat |
|---|---|---|---|---|---|
| Terminal | X gövde, A başlık | X girdi, A echo | A komut çıktısı | — | X gövde |
| Dosyalar | X A başlık | X liste, A ad arama | X A açılan belge | A bozuk resim | X A |
| Düzenle | X A başlık | X A ekle ve sil | A cat | X kirli kapama uyarısı | X A |
| Görüntüleyici | X A başlık | X A tam PNG | X A ölçekleme | A bozuk PNG | X A |
| Ayarlar | X A başlık | X A yazı boyutu | X A 1→2→1 | — | X A |
| Görev yöneticisi | X A başlık | X PID, A bellek | X grafik aralığı, A ağ | — | X A |

## Dalga 89

`make calistir_arm_kabul89 calistir_x86_kabul89` aynı `kabul89.py` senaryosunu
1024×768, 1920×1080 ve 2560×1440'ta yalıtılmış FAT imajlarıyla yürütür.
Her adımın beklenen metni, konumu ve rengi sabittir. x86 menüsünde ilk yedi
satırın 18 hücresi boşluklarıyla karşılaştırılır. Kayan, örtüşen veya kesilen
etiket bu alanlarda eşit çıkamaz. Bu denetim bütün ekranın tüm olası düzenlerini kapsamaz.

| Uygulama | Asıl iş ve uygulama kanıtı | Hata kanıtı | Kapanış kanıtı |
|---|---|---|---|
| Terminal | Başlık, echo a ve a | zzz için komut yardımı veya bilinmeyen komut | Ana pencereye geri dönüş, kabuğa çıkış |
| Dosyalar | Türkçe uzun ad, TXT ve PNG açma | Bozuk PNG sonrası sağlam dosya açılabilir | Terminal başlığı |
| Düzenle | ğüşıöçİ ekle, sola git, ç sil ve geri yaz, ara, Ctrl+S, diskte tam UTF-8 | zzz bulunamadı | Dosyalar başlığı |
| Görüntüleyici | 4×3 örneğin 256×120 veya 544×304 pikseli | Resim açılamadı | Dosyalar başlığı |
| Ayarlar | Yazı boyu ve x86 2560→1024 önizleme, Esc ile geri dönüş | Olmayan duvar resmi | Terminal başlığı |
| Görev yöneticisi | Bellek ve F2 ile aralık veya ağ | Delete ile kendi sürecini sonlandırma reddi, ARM salt okunur sayaç | Terminal başlığı |

ARM menü yerine F1, F2 ve F4 kullanır. Türkçe ad, x86'da klasörden çift
tıklamayla, ARM'da Ctrl+F ve Enter ile açılır. ARM kayıt sonrası kabukta cat,
x86 kapanıştan sonra bağımsız FAT okuyucusu kullanır.

## Klavye ve fare karşılaştırması

`make -j1 calistir_arm_girdi89` iki ayrı 1024×768 konukta aşağıdaki
yolları karşılaştırır. İlk iki terminal açılışta vardır. Karşılaştırma,
ortak metin girdisi için her iki yolda da klavyeyi kullanır.

| İş | Klavye | Fare | Denetlenen sonuç |
|---|---|---|---|
| Terminali öne getir, taşı ve büyüt | Alt+Tab, Alt+ok, Alt+Shift+ok | Gövdeyi seç, başlık ve köşeyi sürükle | Odak rengi, kenar, kayıtta 72×80 konum ve 280×176 boyut |
| Ayarlar | F1, Tab ile satırlar ve iki başlık düğmesi, Enter | Çubuk ve kapatma düğmesi | Başlık, klavyede odak rengi ve çerçevesi, Terminale dönüş |
| Dosyalar | F2, Tab ve Enter | Çubuk, dosya satırı, Aç | Seçili iki ad ve renkleri |
| Düzenle | Tab ve Enter | Ctrl+S Kaydet satırı | Alt çizgi, anot, Kaydedildi ve bağımsız FAT okuması |
| Görüntüleyici | Dosyada Enter, Alt+F4 | Aç ve kapatma düğmesi | 544×304 PNG ve Dosyalar'a dönüş |
| Görev yöneticisi | F4, Tab ve Enter | Görev düğmesi ve F2 Ayrıntı satırı | Serbest ve Ağ bayt etiketleri |

Son karşılaştırma yukarıdaki sabit ekran alanlarını, dosya içeriğini ve
CRC denetimli pencere kaydını bayt bayt yapar. Anlık saat ve değişken
sayaç değerleri bu karşılaştırmanın dışındadır.
