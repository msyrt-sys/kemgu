# Teknik başvuru eki · USB imajında seri oturum

**Masaüstünü kullanmak için [İlk gün kılavuzunu aç](ilk_gun.md).**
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
temizler. Ctrl+C girişi iptal eder.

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
