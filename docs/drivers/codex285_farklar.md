# Kullanıcı yardımında ayrılan yollar

Taban 0a8ffa476. Aynı tuşun etkisi açık pencereye, aynı komutun
yanıtı da kabuğa ve kurulu imaja bağlı.

| Nerede | Okurun karşılaştığı sorun | Denetim ve doğru yol |
|---|---|---|
| [İlk gün](../../belgeler/kullanici/ilk_gun.md), Kapatma | Menüde Kapat aranıyor. | Masaüstü menüsünde “Masaüstünden çık” yazıyor. Bu işlem kabuğa döner. Güç menüsü ayrıdır. |
| [Kısayollar](../../belgeler/kullanici/kisayollar.md), Dosyalar | Ctrl+V yalnız ekran görüntüsüyle anlatılıyor. | Dosyalar F1 listesinde Ctrl+C ve Ctrl+V dosya panosuyla da çalışır. F5 hedef adı ister. |
| [Masaüstü turu](../../belgeler/kullanici/masa_turu.md), yardım | F1 tek başına genel yardımı açmaz. | Dosyalar dizin ve çöp için ayrı listeler gösterir. Ayarlar ağ sayfasına geçer. Genel yardım Super+F1 ile açılır. |
| [Teknik başvuru](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md), Kabuk | Tek komut için yardım örneği Terminal 1 penceresinde denenebiliyor. | Grafik Terminal yalnız kısa liste verir. Komuta özel yardımı seri istemde sor. |
| [USB deneyi](../../belgeler/kullanici/README.md), açılış | KABUK_HAZIR işareti her kurulumda beklenebiliyor. | x86 USB deneyi ile kurulu ARM64 oturumu ayrı. ARM64 seri istemi `kemgu> ` olur. |
| [İlk gün](../../belgeler/kullanici/ilk_gun.md), geçici not | USB yolunu kurulu ARM64 konuğunda denemek başarısız. | Bu oturumda `yaz /ram/not ilk` yanıtı `HATA bulunamadi`. Geçici imajda /ev altında çalış. |
| [İlk gün](../../belgeler/kullanici/ilk_gun.md), ağ | Ağ kartı olmayan imajda DHCP ile adres beklenebiliyor. | Önce Ayarlar'daki Ağ sayfasını ve seri kabukta `ag durum` yanıtını incele. |
| [Kısayollar](../../belgeler/kullanici/kisayollar.md), arama | Yardım penceresi ile Metin tarayıcı karışabiliyor. | Bağlantı ve Ctrl+F için HTML dosyasını Dosyalar'dan aç. Super+F1 ile gelen düz metin kaydırılır. |

[Üretim masaüstü](../../test/kullanici/masaustu.kem) içinde ilgili yerler
`masa_menu`, `term_komut`, `belge_tus_icerik` ve `masa_belge_tur`.
Eski tabloların bir bölümü [teknik başvurudan](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md)
üretiliyor. Bunları elle değiştirmek sonraki üretimde düzeltmeyi siler.
