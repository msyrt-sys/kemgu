# Teknik başvuru eki · USB imajında seri oturum

**Masaüstünü kullanmak için [İlk gün kılavuzunu aç](ilk_gun.md).**
[Klasör seçimi, dosya panosu, saat ve kapatma için güncel adımları izle](#masaüstünde-ilk-gün).

Bu sayfa [teknik başvurunun](../KEMGU_OS_Kullanici_Kilavuzu.md)
sıralı komut ve çıktı sınamasıdır.

[English quick start](en/README.md)

[İmajları hazırla ve x86_64 konuğunu aç](../kurulum/qemu.md).
Masaüstü kapanıp `cikis=0]` ve `KABUK_HAZIR` göründükten sonra burada
devam et. Aşağıdaki blokları **aynı oturumda, sırayla** dene. Yalnız
`>` işaretinden sonrasını yaz. İki komut arasındaki satırlar beklenen
çıktıdır. Arada satır yoksa komut sessiz tamamlanır. Örnekler yeni
açılmış ve ağ kartı olmayan USB imajı içindir.

[Komut dizini](komutlar.md) her adın ne yaptığını ve yardım yanıtını
gösterir. [Kısayollarda](kisayollar.md) tuşları uygulamaya göre bulabilirsin.

## Kabuğu tanı

```oturum
> pwd
/ev
> echo merhaba
merhaba
> kimlik
kok 0 0
> saat
{tarih} {saat}
> tarih -I
{tarih}
```

`{tarih}` konuk saatindeki yıl-ay-gün, `{saat}` saat:dakika:saniyedir.
Tab bir adı tamamlar. Yukarı ok son komutu getirir. Ctrl+U satırı
temizler. Ctrl+C girişi iptal eder. Sol ve Sağ ile imleci taşı,
Ctrl+K ile imleçten satır sonuna kadar sil.

x86_64 seri konsolunda eski bir komutu bulmak için Ctrl+R'ye basıp
komuttan bir sözcük yaz. Tekrar Ctrl+R'ye basarsan bir önceki
eşleşmeyi görürsün. Enter bulduğun komutu çalıştırır. Yalnızca
listelemek için `geçmiş ara merhaba` yaz. Sonucu hemen `echo $?`
ile oku. Eşleşme varsa 0, yoksa 1 görürsün.

## Dosya oluştur ve taşı

İlk deneme için `/ram` altında bir dizin oluştur. Bu alan kapanınca
silinir. Aynı adı ikinci kez denediğinde ilk içerik korunur.
[Dosya sistemine göre hata iletisine](../KEMGU_OS_Kullanici_Kilavuzu.md#dosyalar) bak.

```oturum
> mkdir /ram/deney
> cd /ram/deney
> pwd
/ram/deney
> yaz a elma
> yaz a armut
HATA hedef zaten var
> cat a
elma
> cp a b
> mv b c
> ls
a
c
> kopyala c d
> tasi d e
> find . -name a
/ram/deney/a
> du .
12288	/ram/deney
> df /ram
DF /ram 8 3 5 4096
```

Nokta bulunduğun dizindir. Üç kopya birer 4096 baytlık küme tutar.
`df` satırında toplam sekiz kümenin üçü dolu ve beşi boştur.

### Arşivi kontrol et

```oturum
> gzip a a.gz
> gzip_ac a.gz f
> cat f
elma
> zip ornek.zip a
> arsiv liste ornek.zip
dosya 4 a
> unzip ornek.zip
HATA arsiv hedefi var
> base64 kodla a
ZWxtYQ==
> ozet sha256 a
d38a9c3ea00e94dc6ce4bd7d8476ca43fc624ae74abbc4d1f45a71ec7ab18e51  a
```

Arşivdeki `a` hâlâ dizinde olduğu için çıkarma durdu. Dosyayı korumak
için arşivi boş bir dizinde aç.

## Kısa ad ve değişken kullan

```oturum
> ayarla RENK=mavi
> echo $RENK
mavi
> kosul -f a
> koşul -f a
> sonuc
0
> disa TUR=elma
> dışa YER=ev
> ortam
RENK=mavi
TUR=elma
YER=ev
> takma bak=cat
> bak a
elma
```

`kosul` ve `koşul` aynı dosya sınamasını yapar. Sıfır başarıdır.
`dışa` alt süreçlere de değer verir. `bak` yalnız burada tanımlanan
kısaltmadır.

## Diskleri ve ağı incele

```oturum
> diskler
/diskler/usb0p1 ESP salt okunur kok
/diskler/usb0p2 yazilabilir
> kur --liste
> bolum durum
BOLUM YOK
BOLUM kabul 0 ret 0 son_bosaltma 0
> ag durum
AG DURUM baglantisiz
> ag adres
HATA ag arayuzu yok
> rota
127.0.0.0/8 0.0.0.0 lo
```

Bu konukta yalnız sanal USB var. İkinci bölümdeki değişiklikler de
QEMU kapanınca kaybolur. `kur --liste` iç disk bulmadı. Ağ kartı
olmayınca yalnız yerel döngü yolu görünür. Bağlantılı bir sistemde
önce arayüzü, ardından adresi ve rotayı kontrol et.
[Ağ ve sertifika ayarlarına](../KEMGU_OS_Kullanici_Kilavuzu.md#ağ) bak.

## Hataları tanı

Bu bölüm bilerek olmayan işlere ve dosyalara başvurur. Her hatadan
sonra kabuk yeni komut kabul etmelidir.

```oturum
> isler
> zamanla listele
> bekle %1
HATA is bulunamadi
> on 1
HATA is bulunamadi
> arka 1
HATA is bulunamadi
> onplan %1
HATA is bulunamadi
> sonlandir %1
HATA is bulunamadi
> kaynak /ram/yok.ks
HATA bulunamadi
> calistir /ram/yok.ks
HATA bulunamadi
> oku DEGER < /ram/yok
HATA bulunamadi
> yerel X=2
HATA yerel yalniz islev icinde
> don 0
HATA don yalniz islev icinde
> dön 0
HATA don yalniz islev icinde
> yardim bilinmeyen
HATA yardim konusu bulunamadi
> kilavuz konu yok
HATA kilavuz eslesmesi bulunamadi
```

İş numarasını iş listesinden seç. Betiğin yolunu ve adını denetle.
Yerel değişken ve dönüş komutu için bir işlevin içinde olmalısın.
Betikte ilk hatada durmak için `calistir -e dene.ks` kullan.
`HATA betik satir 2` ile başlayan bir ileti aldığında ikinci satırdaki
komutu tek başına dene. `-e` olmadan betik sonraki komuta geçebilir
ve son başarılı komut hata kodunu değiştirebilir.

Metin araçlarının kurulu olduğu bir imajda `baslat gre` ardından Tab
ile grep adını tamamlayabilirsin. İki mimaride de çalışan örnek için
[seri kabukta arama adımlarına](arm.md#dosyada-ara) bak.

### İmajın sınırlarını gör

```oturum
> stat a
HATA 9p paylasim yolu gerekli
> fsck /ram
HATA fsck FAT32 baglama noktasi gerekli
> okubag /ram/yok
HATA sembolik bag icin ext2 gerekli
> kip 600 /ram/yok
HATA ext2 gerekli
> sahiplik 0:0 /ram/yok
HATA ext2 gerekli
> ayna durum
HATA ayna kurulu degil
> cokme rapor
HATA cokme: tani ESP yok
> yedek_liste /ram/yok.zip
HATA yedek: kurulu veri bolumu gerekli
> ayarlar
HATA ayarlar: kurulu sistem ve veri bolumu gerekli
> wc -l a
HATA bu imajda yok
```

Önce bağlama noktasını denetle. 9P konakla paylaşılan klasördür.
Bu sanal makinede paylaşım, kurulu veri bölümü ve bağımsız tanı
bölümü yoktur. Küçük imajda `wc` gibi ayrı programların yardımını
sorguladığında `HATA bu imajda yok` yanıtı alırsın. Programı çalıştırmak için o programı içeren bir imaj gerekir.

## Seri giriş ayarları

USB denemesinde seri terminalden şu ayarları dene.

```oturum
> seri lf
SERI lf
> duzen tr
> klavye tr-q
> hassasiyet 2
```

İlk satır seri satır sonunu, diğerleri klavye düzenini ve fare hızını ayarlar.

## Denemeyi bitir

Yalnız bu oturumda oluşturduğun deneme dizinini temizle. Son satır
dizini içindekilerle birlikte siler. Yolu değiştirme.

```oturum
> izle /ram
> izle durdur
> sil c
> cd /ev
> rmdir /ram/deney
HATA dizin bos degil
> sync
> rm -r /ram/deney
```

[Başlatma tarifinin son adımıyla](../kurulum/qemu.md#x86_64) kapat.

## Masaüstünde ilk gün

[İlk gün kılavuzunda](ilk_gun.md) **Kapat** diye geçen menü öğesinin yeni adı **Masaüstünden çık**. Bilgisayarı kapatmak için sağdaki güç menüsünü kullan.

### Düzenle’de belge aç

**Dosyalar** içinde bir metin dosyasını seçip **Enter** tuşuna bas veya dosyayı **Düzenle** penceresine sürükle. Dosya açılamazsa önceki belgen korunur. Son kullanılan dosyalardan seçtiğin bir dosya taşınmışsa “Belge açılamadı” iletisini görürsün.

**Ctrl+Shift+N** ile şablon açarken veya pencereye dosya bırakırken satır numarası ve aramada harf duyarlılığı tercihlerin korunur. Kaydedilmemiş değişikliklerin varsa önce belgeyi kaydet.

### Notu istediğin klasöre kaydet

1. **Düzenle** içinde bir not yaz. **Kaydet** düğmesine tıkla veya **Ctrl+S** tuşlarına bas. Kayıtlı belgeyi başka adla saklayacaksan **Ctrl+Shift+S** kullan.
2. Adı yazıp **Klasör** düğmesine tıkla veya **F4** tuşuna bas. **Dosyalar** görünümünde bir klasöre çift tıkla. Klavyeyle okları ve **Enter** tuşunu kullanabilirsin. Üst klasöre **Backspace** ile dön.
3. İstediğin klasör açıkken **Seç** düğmesine tıkla veya **F4** tuşuna bas. **Esc** ile de adı değiştirmeden geri dönebilirsin.
4. Adı ve yolu kontrol et. **Enter** tuşuna basıp “Kaydedildi” iletisini bekle.

Disk doluysa kayıtlı dosyanı ve ekrandaki değişikliklerini korumak için belgeyi açık tut. Yer açtıktan sonra aynı dosya için **Ctrl+S**, başka adla kayıt için **Ctrl+Shift+S** kullan.

### Dosya kopyala

**Dosyalar** içinde dosyayı seçip **Kopyala** düğmesine tıkla veya **Ctrl+C** tuşlarına bas. “Dosya panoda” göründüğünde hedef klasörü açıp **Yapıştır** düğmesine tıkla veya **Ctrl+V** tuşlarına bas. Kaynağı işlem bitene kadar taşıma. Aynı adda bir dosya varsa “Hedef zaten var” iletisi gelir ve eski içerik korunur. Başka ad vermek için kaynak dosyada **F5** kullan.

### Saati ve bağlantıyı denetle

Kurulu sistemde yönetici hesabıyla **Ayarlar** penceresini aç. **Tarih ve saat** satırını seç. Yıl, ay, gün, saat ve dakikayı boşluksuz yazıp **Enter** tuşuna bas. Örneğin 29 Şubat 2028 günü saat 14.30 için `202802291430` yaz. Bu ayar yalnız açık masaüstü oturumunda geçerlidir. Donanım saatini değiştirmez. Saat tam saatler kadar kayıyorsa **UTC farkı** ayarını da kontrol et.

**Ağ** düğmesi veya **F1** ile kablolu bağlantının ayarlarını aç. Bu sayfada Wi-Fi desteği yoktur. **Ctrl+Alt+Boşluk** bu sekmede de yalnız klavye düzenini değiştirir.

### Kilidi aç ve takılan işi kontrol et

Kilit ekranında parolayı yazmadan önce klavye düzenini ve büyük harf durumunu kontrol et. Parolanı unuttuysan yöneticine başvur.

Terminalde çalışan program beş saniye boyunca bekleyen girdiyi alamazsa başlıkta “yanıt vermiyor” görünür. Girdi akışı düzelince başlık geri gelir. **Alt+Tab** ile başka pencereye geçip işlerini kaydet. Görev yöneticisinde yalnız tanıdığın bir programı sonlandır.

### Oturumdan çık veya bilgisayarı kapat

- Kabuğa dönmek için **Alt+F1** ile uygulama menüsünü açıp **Masaüstünden çık** öğesini seç. Giriş alanı veya panel açık değilse **Esc** kullanabilirsin. Terminalde `masaustu kapat` komutu da aynı onayı ister.
- Güç simgesine tıkla veya **Alt+Shift+F1** tuşlarına bas. **Bilgisayarı kapat** öğesini seç. Kaydedilmemiş bir belgen varsa **H** ile geri dönüp kaydet. **E** ile onayladığında açık işler sonlanabilir.
- Güç düğmesi istenirse düğmeye kısaca basıp ekrandaki onayı izle. Kapatma desteklenmiyorsa masaüstünden çık. Yönetici kabuğunda `kapat` komutunu kullan.

Oturumdan çıkmadan, yeniden başlatmadan veya uykuya geçmeden önce kaydedilmemiş belge için onay istenir. **H** ile geri dönüp kaydet veya **E** ile o belgeyi kaydetmeden kapat. Ardından işlemi yeniden seç. Seri kabuktan gelen çıkış isteğini iptal ettiysen çıkışı masaüstünden tekrarla. Oturum kaydı pencere düzenini ve terminalin çalışma klasörünü saklar. Belge metnini saklamak için **Kaydet** düğmesini kullan.
