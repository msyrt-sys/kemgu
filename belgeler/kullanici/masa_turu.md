# KEMGU-OS masaüstünde kısa bir tur

[Sanal makineyi aç](../kurulum/qemu.md). Masaüstü imajında uygulama
menüsünü **Alt+F1** ile aç. Oklarla bir satır seç ve **Enter** ile onayla.
Pencereler arasında **Alt+Tab** ile geç. Yalnız öndeki pencereyi
**Alt+F4** ile kapat. Kaydetme sorusu görürsen önce notunu koru.

## 1. Terminal ve kabuk

[Terminal](ilk_gun.md#terminal) yazdıklarını ve yanıtları gösteren penceredir.
Kabuk komutu yorumlar. Her satırı yazdıktan sonra **Enter** tuşuna bas.
`>` işaretini yazma. Altındaki satır beklenen yanıttır.

```oturum
> yardim pwd
pwd çalışma dizinini gösterir.
> echo merhaba
merhaba
```

Şimdi `pwd` yaz. Sonuç açık klasöre göre değişir. **PgUp** ile
geçmişi gör, **PgDn** ile geri dön. [Komut dizini](komutlar.md)
ile tek tek komutların yazımına bakabilirsin.

## 2. Dosyalar

[Dosyalar](ilk_gun.md#dosyalar) içinde geçici `/ram` klasörünü aç.
**F4** ile yeni bir klasör oluştur. Adını `deneme` koy.
Bu ad kullanılıyorsa başka bir ad seç. **Backspace** ile bir üst
klasöre çıkıp adın listede göründüğünü denetle.

## 3. Düzenle

[Düzenle](ilk_gun.md#düzenle) içinde `merhaba` yaz. **Ctrl+S** ile
kaydet. Klasörü az önce oluşturduysan `/ram/deneme/not.txt` yaz.
Farklı ad seçtiysen yolu değiştir. Dosyalar'a dönüp notu **Enter** ile
yeniden aç. Satırı görebiliyor musun? Bu not kapanışta silinir.
Kalıcı not için [kendi klasörünü](ilk_gun.md#dosyalarım-nerede) kullan.

## 4. Görüntüleyici

Bir resmin varsa Dosyalar'da seçip **Enter** ile aç.
[Görüntüleyici](ilk_gun.md#görüntüleyici) içinde **+** ile yakınlaş,
**0** ile resmi pencereye sığdır. Bu işlem resmi değiştirmez.
Resim yoksa sonraki adımla devam edebilirsin.

## 5. Ayarlar

[Ayarlar](ilk_gun.md#ayarlar) içinde **F2** ile yazı boyutunu değiştir.
**F3** ile karşıtlığı artır. Açık renklerin ve harflerin görünümünü
karşılaştır. Başlangıçtaki temaya dönmek için aynı tuşa yeniden bas.

**F10** ile arayüzü %100, %150, %200 ve %125 arasında değiştir.
Kurulu sistemde “Ayar kaydedildi” mesajından sonra yeniden başlat.
Ayarlar'ı açıp Arayüz satırını kontrol et. %125 seçimi de korunur.

Genel sekmesinde bir metin düzenlemiyorken **Del** tuşuna bas.
**Esc** değişiklik yapmadan döner. **Enter** masaüstü görünümünü,
klavyeyi, tekrar hızını ve gecikmesini, UTC farkını, parlaklığı,
boşta kalma süresini ve güç düğmesini varsayılana döndürür.
Yönetici olmayan hesapta yalnız kişisel tema ve klavye değişir.
Ağ, açılış seçenekleri, ekran çözünürlüğü, oturum kaydı, görev
çubuğu sesi ve uygulama kısayolları korunur.

## 6. Görev yöneticisi

[Görev yöneticisinde](ilk_gun.md#görev-yöneticisi) listeden kendi açtığın
programı bul. Durdurmak istemiyorsan onay penceresinde **Esc** kullan.
Bellek değerinin yüksek olması tek başına programın donduğunu göstermez.

Kısayollar farklıysa [tuş listesine](kisayollar.md) bak.
İşin bittiğinde [kapatma adımlarını](ilk_gun.md#kapatma) izle.
