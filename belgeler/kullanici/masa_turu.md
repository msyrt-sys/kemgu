# KEMGU-OS masaüstünde kısa bir tur

[Sanal makineyi aç](../kurulum/qemu.md). Masaüstü imajında uygulama
menüsünü **Alt+F1** ile aç. Oklarla bir satır seç ve **Enter** ile onayla.
Pencereler arasında **Alt+Tab** ile geç. Yalnız öndeki pencereyi
**Alt+F4** ile kapat. Kaydetme sorusu görürsen önce notunu koru.

## Fare olmadan

**Super+F1** masaüstü yardımını açar. **PgDn** ile ilerle.
**Dosyalar** içinde **F1** açık dizine veya çöpe uygun komutları gösterir.
**Ayarlar** içinde aynı tuş Genel ve Ağ arasında geçiş yapar.

- **Alt+Tab** sıradaki pencereye, **Alt+Shift+Tab** önceki pencereye geçer.
- **Alt+Ok** taşır, **Alt+Shift+Ok** boyutlandırır. Okuyucu ve Metin
  tarayıcıda **Alt+Sol/Sağ** geçmişe ayrılmıştır. Bu pencereleri yatay
  taşımak için önce **Alt+Boşluk** ile başlığa geç.
- **Alt+Boşluk** küçültme düğmesini seçer. **Tab** ve **Shift+Tab**
  ile beyaz çerçeveyi taşı. **Enter** seçili düğmeyi çalıştırır.
  **Esc** içeriğe döner. Küçülttüğün pencereyi **Alt+Tab** ile geri getir.
- Onay kutusunda beyaz çizgi seçili düğmeyi gösterir. **Tab**, **Sol**
  veya **Sağ** ile değiştir. **Enter** seçimi uygular, **Esc** vazgeçer.

Simge taşımak, metin sürüklemek veya başlığa çift tıklamak için
**Alt+Insert** ile işaretçiyi aç. Görev çubuğunda **OK +** görünür.
Oklar 16 piksel ilerler. **Shift** ile birer, **Ctrl** ile 64'er
piksel ilerle. **Boşluk** sol, **Enter** sağ, **Home** orta düğmedir.
Sürüklemek için Boşluk tuşunu basılı tutup okları kullan, hedefte
Boşluk tuşunu bırak. Tekerlek için **PgUp/PgDn** kullan.
**Esc** işaretçi kipini kapatır. Alan kaydında önce **Shift+PrintScreen**,
ardından **Alt+Insert** kullan ve alanı Boşluk ile sürükle.
PrintScreen iletmeyen klavyede **Super+F12** ekranı,
**Super+Alt+F12** pencereyi kaydeder. Alan seçimi için
**Super+Shift+F12** kullan.

## 1. Terminal ve kabuk

[Terminal](ilk_gun.md#terminal) yazdıklarını ve yanıtları gösteren penceredir.
Her satırı yazdıktan sonra **Enter** tuşuna bas. `>` işaretini yazma.
Altındaki satırlar beklenen yanıttır.

```terminal
> echo merhaba
merhaba
> yardim
Komutlar: pwd cd echo ls calistir ssh indir
Pano: Ctrl+C ve Ctrl+V
Seri kabukta yardım için yardim pwd yaz.
Super+F1 genel yardımı açar. Esc kapatır.
```

Bu pencere yalnız `Komutlar:` satırındaki komutları tanır.

Şimdi `pwd` yaz. Sonuç açık klasöre göre değişir. **PgUp** ile
geçmişi gör, **PgDn** ile geri dön. [Komut dizini](komutlar.md)
bu pencerenin değil, ondan büyük olan seri kabuğun komutlarını anlatır.
Seri kabuk, bilgisayara seri hattan bağlanınca gelen ekrandır.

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
karşılaştır. Aynı tuşa yeniden basınca Normal tema gelir.
Daha önce Koyu veya Açık tema kullanıyorsan onu Tema satırından yeniden seç.

**F10** ile arayüzü %100, %150, %200 ve %125 arasında değiştir.
Kurulu sistemde “Ayar kaydedildi” mesajından sonra yeniden başlat.
Ayarlar'ı açıp Arayüz satırını kontrol et. %125 seçimi de korunur.

Genel sekmesinde bir metin düzenlemiyorken **Del** tuşuna bas.
**Esc** değişiklik yapmadan döner. **Enter** görünümü, klavyeyi, tekrar
hızını ve gecikmesini varsayılana döndürür. UTC farkı, parlaklık,
boşta kalma süresi ve güç düğmesi de sıfırlanır.
Yönetici olmayan hesapta yalnız kişisel tema ve klavye değişir.
Ağ, açılış seçenekleri, ekran çözünürlüğü, oturum kaydı, görev
çubuğu sesi ve uygulama kısayolları korunur.

## 6. Görev yöneticisi

[Görev yöneticisinde](ilk_gun.md#görev-yöneticisi) listeden kendi açtığın
programı bul. Durdurmak istemiyorsan onay penceresinde **Esc** kullan.
Bellek değerinin yüksek olması tek başına programın donduğunu göstermez.

Kısayollar farklıysa [tuş listesine](kisayollar.md) bak.
İşin bittiğinde [kapatma adımlarını](ilk_gun.md#kapatma) izle.

## Türkçe Q ve F

**Ctrl+Alt+Boşluk** ile Türkçe Q, US ve Türkçe F arasında geç.
Görev çubuğunda etkin düzeni kontrol et. Harfli kısayollarda etkin
düzendeki harfi kullan. Örneğin **Ctrl+S** için Türkçe F'de S harfi
Q klavyenin M konumundadır. E/H sorularında **E** onaylar,
**H** vazgeçer. Türkçe F'de Q klavyenin E konumu **ğ** yazar.
