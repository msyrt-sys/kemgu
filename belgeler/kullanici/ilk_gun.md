# KEMGU-OS ile ilk gün

## Başlarken

İlk notunu geçici bir klasöre kaydet, ardından bilgisayarı kapat.
Bu not kapanınca silinir. Kalıcı bir not için [Düzenle](#düzenle) sayfasına bak.

Hazır deneme belleğin yoksa önce [USB hazırlama ve açma](#usb-hazırlama-ve-açma)
adımlarını izle. Tuşlar arasında artı işareti görürsen ilk tuşu basılı tutup
diğerine bas. **Enter** yazdığını veya seçimini onaylar.

1. Deneme belleğinden aç. **Terminal 1** penceresini bekle. Bu pencereye bir şey yazman gerekmiyor.
2. **Alt+F1** ile menüyü aç. **Aşağı** okuna iki kez bas. **Düzenle** seçiliyken **Enter** tuşuna bas.
3. Boş pencereye `merhaba` yaz ve **Enter** tuşuna bas. Yazdığın sözcük ilk satırda kalır.
4. **Ctrl+S** tuşlarına bas. Altta “Kaydet:” görünce `/ram/not.txt` yaz. **Enter** tuşuna bas ve “Kaydedildi” iletisini bekle.
5. **Alt+F4** ile pencereyi kapat. **Terminal 1** yeniden öne gelir.
6. **Esc** tuşuna bas. Masaüstü kapanır. “KABUK_HAZIR” yazısını bekle.
7. Küçük harflerle `kapat` yazıp **Enter** tuşuna bas. Bilgisayar tamamen kapanınca belleği çıkar.

Bir adımda takılırsan [Sorun giderme](#sorun-giderme) bölümüne geç.

<div style="break-before: page"></div>

## USB hazırlama ve açma

Hazır bir KEMGU deneme belleğin varsa doğrudan son adıma geç.
Kendin hazırlayacaksan Ubuntu çalışan bir bilgisayar, boş bir USB bellek
ve masaüstünü kendiliğinden açan `kem_os_usb.img` dosyasını edin.
Bu dosya belleğin tamamının kalıbıdır. Sende yoksa sistemi hazırlayan
kişiden [küçük deneme kalıbını](../kurulum/qemu.md#i%CC%87majları-hazırla) iste.

__Seçtiğin diskteki her şey silinir.__ Belgelerini yedekle. Diğer taşınabilir
diskleri çıkar. Hangi aygıtın USB belleğin olduğundan emin değilsen dur.

1. Ubuntu’da Diskler uygulamasını aç. Belleği tak. Listede yeni beliren aygıtın modelini ve kapasitesini belleğinle karşılaştır.
2. Yalnız bu belleği seç. Açık bölümlerini durdur. Sağ üst menüden *Disk Kalıbını Geri Yükle* işlemini seç ve kalıp dosyasını göster.
3. Hedefi son kez kontrol et. Yazmayı başlat. İşlem bitince belleği güvenle çıkar. Dosyayı belleğe sürüklemek tek başına yeterli olmaz.
4. Kapalı deneme bilgisayarına belleği tak. Açarken ekranda açılış menüsü için gösterilen tuşa bas. Belleğin *UEFI* yazan satırını seç. Bu etiket bilgisayarın açılış yöntemini belirtir. İç diske kurulum gerekmez.

**Terminal 1** görünce [ilk nota dön](#başlarken). Yalnız “KABUK_HAZIR”
görüyorsan `masaustu ac` yazıp **Enter** tuşuna bas. Masaüstü açılmazsa
kullandığın kalıbı kontrol ettir.

<div style="break-before: page"></div>

## İlk açılış ve hesap

Deneme belleği hesap sormadan açılabilir. Kurulu bilgisayarda “İlk açılış”
ekranını görürsen her adımı **Enter** ile onayla. **F2** bir önceki adıma döner.

1. “Dil” adımında Türkçeyi onayla. “Klavye düzeni” için Türkçe Q klavyede `tr-q`, Türkçe F klavyede `tr-f` yaz.
2. “Saat dilimi” için Türkiye’de `+03:00` yaz.
3. “İlk kullanıcı” sorulursa örneğin `ada` gibi bir hesap adı seç. İlk hesap yöneticidir. “Parola” alanına yalnız senin bildiğin uzun bir parola gir. Yazarken yıldızlar görünür. Harf ve rakam kullanıyorsan en az sekiz karakter gir.
4. “Ağ” adımında otomatik ayar için `dhcp` yaz. Sana bir adres verilmediyse “Güncelleme kaynağı” alanını boş bırak. “Ayarları onaylayın” ekranında seçimlerini kaydet.

Sonraki açılışta “KEMGU Yerel Oturum” ekranında önce adını, sonra
parolanı yaz. Masadan kalkarken **Super+L** ile kilitle. Super çoğu
klavyede pencere logolu tuştur. **Ctrl+Alt+L** de çalışır.

__Parolanı unuttuysan__ önce klavye düzenine ve büyük harf ışığına bak.
Giriş ekranında parola sıfırlama yok. Yöneticinden yardım iste.
Tek yönetici sensen verilerini kurtarmadan yeniden kurulum yapma.

<div style="break-before: page"></div>

## İnternete bağlanma

__Yalnız kablolu bağlantı var.__ Bu masaüstünde Wi-Fi ağı seçemezsin.
Ağ kablosunun bir ucunu bilgisayara, diğerini modemdeki ağ yuvasına tak.

1. **Alt+F1** ile menüyü aç. Oklarla **Ayarlar** seçeneğine gel ve **Enter** tuşuna bas.
2. **F1** ile ağ sayfasını aç. “DHCP uygula” satırına tıkla. Bu işlem modemden otomatik adres ister.
3. “Bağlantıyı test et” satırına tıkla. “Ağ geçidi yanıt verdi” iletisi bilgisayarın modeme ulaşabildiğini gösterir.
4. Menüde **Okuyucu** varsa aç. **Ctrl+L** ile adres alanına geç, bildiğin bir sayfanın tam adresini yaz ve **Enter** tuşuna bas. Sayfanın geldiğini kontrol et.

Modeme ulaşsan da internet kesik olabilir. Deneme bilgisayarının ağ
kartı yoksa çevrimdışı çalışabilirsin.

<div style="break-before: page"></div>

## Dosyalarım nerede?

Bir dosyanın adresindeki eğik çizgiler klasörleri birbirinden ayırır.
Örneğin `/ev/ada/not.txt`, `ev` içindeki `ada` klasöründe duran bir nottur.

- __Saklayacağın dosyalar__ için kurulu bilgisayarda `/ev` altındaki kendi klasörünü kullan. Hesabın `ada` ise önce `/ev/ada` klasörünün varlığını kontrol et. Kayıtlar kapanıştan sonra kalır.
- __Geçici işler__ için `/ram` kullan. Bilgisayar kapanınca içeriği silinir. Deneme belleğinde veya ağdan açılan bilgisayarda `/ev` yazılabilir olmayabilir.
- __Başka bir USB bellek__ takınca **Dosyalar** penceresinde soldaki bölümlere bak. Örneğin `/diskler/usb0p2` ilk USB aygıtının ikinci bölümüdür. Numara değişebilir.

Bellekteki dosyaları kapat. Belleğin klasöründeyken **F3** tuşuna bas.
“Güvenle çıkarıldı” iletisini bekle. Hata çıkarsa belleği takılı bırak.
Bilgisayarı açtığın belleği ancak [kapanıştan](#kapatma) sonra çıkar.

<div style="break-before: page"></div>

## Terminal

![Terminal penceresi](../../docs/drivers/codex100_terminal.png)

Masaüstünde ilk açılan pencere burasıdır. Bir şey yazmadan da menüden
başka bir uygulama açabilirsin. Uygulama listesi bilgisayara göre değişir.

Yazıların nasıl göründüğünü denemek için `echo merhaba` yaz ve **Enter**
tuşuna bas. Alt satırda `merhaba` görünür. Bu deneme dosya oluşturmaz.

Önceki satırlara **PgUp** ile çık, **PgDn** ile dön. Fareyle bir metin seç.
**Ctrl+C** ile kopyala. **Düzenle** penceresine geçip **Ctrl+V** ile yapıştır.
Seçim yoksa **Ctrl+C** çalışan işi durdurabilir.

<div style="break-before: page"></div>

## Dosyalar

![Dosyalar penceresi](../../docs/drivers/codex100_dosyalar.png)

Menüden **Dosyalar** uygulamasını aç. Oklarla bir klasör seçip **Enter** tuşuna bas.
**Backspace** bir üst klasöre döner. Yeni klasör için **F4** tuşuna bas.
“Yeni klasör:” alanına adını yaz ve **Enter** ile bitir.

Bir dosya seç. Kopyalamak için **F5**, taşımak için **F6** kullan.
“Kopyala hedefi:” veya “Taşı hedefi:” alanına yeni adı yaz.
Başka klasöre kopyalıyorsan klasörü ve dosya adını birlikte yaz.
Önce kopyayı açıp kontrol et. Tek bir dosyayı **Ctrl+C** ile alıp
başka klasörde **Ctrl+V** ile de yapıştırabilirsin. Klasörler için **F5** gerekir.

Kurulu sistemde **Delete** çöpe taşıma onayı ister. **F7** ile çöpü aç,
dosyayı seçip **F8** ile geri al. **F7** ile klasöre dön.
__Deneme belleğinde silmeyi onaylarsan dosya doğrudan silinebilir.__

<div style="break-before: page"></div>

## Düzenle

![Düzenle penceresi](../../docs/drivers/codex100_duzenle.png)

Menüden **Düzenle** uygulamasını aç ve notunu yaz. **Ctrl+S** tuşlarına bas.
“Kaydet:” alanına tam adresi yaz. Örneğin kendi klasörün `/ev/ada`
ise `/ev/ada/liste.txt` kullan. **Enter** tuşuna bas. Klasörü fareyle
seçemezsin. Önceden oluşturulmuş bir klasör gerekir.

“Kaydedildi” yazısını gör. **Dosyalar** içinde aynı klasöre git.
Notunu seçip **Enter** ile aç. İçeriği kontrol et.

Açık belgeyi başka adla kaydetmek için **Ctrl+Shift+S** kullan.
**Ctrl+Z** son değişikliği geri alır. Kapatırken “Kaydetmeden kapat? E/H”
sorulursa **H** ile belgeye dönüp kaydet. **E** ile kapatırsan son değişikliklerin kaybolur.

<div style="break-before: page"></div>

## Görüntüleyici

![Görüntüleyici penceresi](../../docs/drivers/codex100_resim.png)

**Dosyalar** içinde adı `.png` veya `.jpg` ile biten bir resim seç.
**Enter** tuşuna bastığında **Görüntüleyici** açılır.

Küçük ayrıntıları görmek için **+** ile yaklaş. **-** ile uzaklaş.
**0** ile ilk ölçeğe dön. **Sol** ve **Sağ** oklarıyla aynı klasördeki
diğer resimlere bak. Bu işlemler resim dosyasını değiştirmez.

Bir resim açılmazsa diğerine geç. Hepsi açılmıyorsa belleğin
hâlâ bağlı olduğunu kontrol et.

<div style="break-before: page"></div>

## Ayarlar

![Ayarlar penceresi](../../docs/drivers/codex100_ayarlar.png)

Menüden **Ayarlar** penceresini aç. **F2** ile yazıyı büyüt. Harfler arka planda
kayboluyorsa **F3** ile temayı değiştir. “Karşıt tema F3” satırını
gördüğünde yeni görünümü dene.

Pencere hareketleri seni rahatsız ediyorsa **F4** ile gölge ve
animasyonu değiştir. **Alt+F4** ile pencereyi kapat.
Kurulu sistemde kendi hesabınla giriş yaptığında tema ve klavye
seçimlerini tekrar kullanabilirsin.

<div style="break-before: page"></div>

## Görev yöneticisi

![Görev yöneticisi penceresi](../../docs/drivers/codex100_izleyici.png)

Menüden **Görev yöneticisi** penceresini aç. Çalışan programları ve bellek kullanımını
burada görebilirsin. Yüksek bir sayı tek başına programın donduğunu göstermez.
Pencerenin yanıt verip vermediğini kendin kontrol etmelisin.

Yalnız kendi başlattığın, adından emin olduğun bir işi durdur.
Oklarla satırına gel, **Delete** tuşuna bas. Gösterilen numara seçtiğin
işe aitse **Enter** ile onayla. Emin değilsen **Esc** ile vazgeç.
Durdurduğun işte kaydetmediğin bilgiler kaybolabilir.

<div style="break-before: page"></div>

## Ses, ekran, klavye ve saat

Ses için alt çubukta ses göstergesi varsa üzerinde fare tekerleğini
çevir. Sağ tık sesi kapatır veya geri açar. Bir ses dosyasını yeniden çal.

**Ayarlar** içinde **F5** görüntüyü açar veya koyulaştırır.
**F6** kullanılmayan ekranın ne zaman kararacağını değiştirir.
Boyutu değiştirmek için ekran satırında oklarla seçim yap.
**Enter** ile önizle. Görüntü iyiyse 15 saniye içinde tekrar **Enter**
tuşuna bas. Bozuksa **Esc** ile dön veya bekle.

**Ctrl+Alt+Boşluk** ile klavye düzenini değiştir. Alt çubuktaki
“TR-Q”, “US” veya “TR-F” işaretine bak. Bir notta Türkçe harfleri dene.

Alt çubuktaki saate tıklayınca takvim açılır.
Saatler tam saat farkıyla kayıyorsa **Ayarlar** içinde “UTC farkı (dk):”
satırına tıkla. Türkiye için `+03:00` yaz ve **Enter** ile onayla.
Burada yalnız saat dilimini değiştirebilirsin. Gün veya dakika
yanlışsa yöneticinden saati ağ üzerinden eşitlemesini iste.

<div style="break-before: page"></div>

## Kapatma

Önce açık belgeleri kaydet. **Alt+Tab** ile sırayla pencerelerine bak.
**Alt+F4** yalnız öndeki pencereyi kapatır.
Aşağıdaki iki yoldan birini kullan.

- Bilgisayarın güç düğmesine kısa bas. “Kapatılsın mı? E/H” sorusu gelirse **E** ile onayla. “Belge kaydedilmedi. E/H” görürsen **H** ile vazgeçip belgeni kaydet.
- Klavyeyle menüyü açıp **Kapat** satırında **Enter** tuşuna bas. Bu işlem masaüstünü kapatır. “KABUK_HAZIR” gördüğünde yönetici hesabında `kapat` yazıp **Enter** tuşuna bas. Yönetici değilsen yardım iste.

Düğme ekranı karartıyorsa bir tuşla uyandır ve klavye yolunu kullan.
Bilgisayar kapanana kadar belleği ve güç kablosunu yerinde bırak.

<div style="break-before: page"></div>

## Sorun giderme

__Ekran dondu.__ Bir tuşa bas. **Alt+Tab** ile başka pencereye geçmeyi
dene. Ekran boyutunu yeni değiştirdiysen geri dönüşü bekle.

__İnternet yok.__ “Bağlantı yok” görürsen kablonun iki ucunu kontrol et.
[Ağ sınamasını](#i%CC%87nternete-bağlanma) tekrarla. Modem yanıt veriyorsa
aynı ağı kullanan başka bir cihazda sayfanın açılıp açılmadığına bak.

__Ses yok.__ Hoparlörü aç, kablosunu ve sessiz ayarını kontrol et.
Alt çubukta ses göstergesi yoksa bilgisayarın ses aygıtı desteklenmiyor olabilir.

__Dosya kaydedilmiyor.__ “Ad kullanımda. Ctrl+Shift+S” görürsen yeni bir ad ver.
“Dizini denetleyip kaydedin” görürsen klasörü önce oluştur.
“Salt okunur. Ctrl+Shift+S” durumunda kendi klasörüne kaydet.
Yer kalmadıysa belgeyi açık tutup başka bir yere kopya kaydet.

__Bilgisayar kapanmıyor.__ [Kapatma](#kapatma) adımlarında hangi ekranda
kaldığına bak. Bekleyen bir kayıt sorusu olabilir. Gücü aniden kesmek
verilerini bozabilir. Yanıt alamıyorsan yardım iste.

__Bir program yanıt vermiyor.__ Önce açık bir soru kutusu olup olmadığına bak.
Diğer pencereler çalışıyorsa [Görev yöneticisi](#görev-yöneticisi) sayfasını izle.

[Başa dön](#başlarken) · [Teknik başvuru](../KEMGU_OS_Kullanici_Kilavuzu.md)
