[Görsel rehber · Masaüstü, pencere boyutu ve Dosyalar yardım ekranı](../docs/drivers/codex135_ekran/README.md)

# KEMGU-OS teknik başvurusu

KEMGU masaüstünü ilk kez kullanıyorsan [İlk gün](kullanici/ilk_gun.md)
ile bir not yazıp kaydet. Bu başvuru, kabuğu ve sanal makineleri kullananlar
içindir. Örnekler x86_64 kabuğuna göre hazırlanmıştır. ARM64 seri kabuğunun
komut kümesi daha küçüktür.

[Sanal makine tarifleri](kurulum/qemu.md) · [Seri hat](#seri-konsol) ·
[PXE](#ağdan-açılış) · [MAVLink](#telemetri-başvurusu) ·
[USB imajıyla sınama](kullanici/README.md) · [Yedi adımlı deney](#yedi-adımda-ilk-oturum)

Depo kökünde `make kurulum_imajlari` ile hazırlanan küçük USB imajını
kurulum kılavuzundaki seri konsol komutuyla aç. Bu komut ağ kartını ve
grafik ekranı kapatır. İlk denemede `yardim` ve `echo merhaba` yaz.
USB imajında yalnız masaüstü programı ve kısa yardım var. Örneğin
`wc` yok. Dosya, ağ ve pencere alıştırmalarını birlikte denemek için
[Yedi adımda ilk oturum](#yedi-adımda-ilk-oturum) deneyini kullan.

[Açılış](#açılış) · [Kabuk](#kabuk) · [Dosyalar](#dosyalar) ·
[Ağ](#ağ) · [Masaüstü](#masaüstü) · [Uygulamalar](#uygulamalar) ·
[Güncelleme](#güncelleme) · [Sorun giderme](#sorun-giderme) ·
[Başvuru](#kabuk-komut-başvurusu)

## Açılış

QEMU penceresini veya seri konsolu aç. EFI ile başlayan satırları izle.
`KABUK_HAZIR` görünce komut girebilirsin. Grafik oturumda dosyalarını
kaydet, oturumu kapat ve kabukta `kapat` yaz. Disk imajını konuk
durduktan sonra ayır. Kurulumdaki anlık görüntü kipinde diskteki
değişiklikler QEMU kapanınca kaybolur.

### Seri konsol

x86'da COM1, ARM64'te PL011 kullanılır. Seri bağlantıyı 115200 baud,
sekiz veri biti, eşliksiz ve bir dur bitiyle aç. Akış denetimini kapat.
Türkçe karakterler için terminali UTF-8'e ayarla. Satırlar kayıyorsa
`seri crlf` yaz. Varsayılan biçime `seri lf` ile dön.

### Ağdan açılış

Aşağıdaki adımlar x86_64 hizmet imajı içindir. Kurulumdaki küçük PXE
imajı yalnız masaüstünü açmayı sınar. PXE imajında yükleyici, çekirdek ve RAM diski aynı yayından gelmeli.
İmza reddedilirse kaynağı ve yayın anahtarını doğrula. x86_64 hizmet
imajında `RAMDISK kok /ev salt okunur` satırını ara. `ls /ev/bin` ile
programları listele. Bu imajda `merhaba`, `indir`, HTTP sunucusu, hizmet
betiği ve masaüstü bulunur. Yalnız masaüstünü içeren eski imajda hizmet
dizini bulunmaz.

1. `ag dhcp` yaz. `ag durum` çıktısında bağlantıyı ve alınan IP adresini
   denetle.
2. `yaz /ram/h107.txt kemgu107` ile geçici bir dosya oluştur.
   `/ev` ve `/bin` salt okunur. `/ram` içeriği yeniden başlatınca silinir.
3. `sunucu http /ram &` yaz. Dönen PID'yi kaydet ve
   `HTTP dinliyor 8080` satırını bekle. İstemciden 8080 numaralı
   bağlantı noktasında `/h107.txt` iste. Yanıt gövdesi `kemgu107` olur.
   Sunucu `/ram` içeriğini paylaşır. Buraya yalnız paylaşacağın dosyaları koy.
4. Durdurmak için örneğin PID 2 ise `oldur -SONLANDIR 2` yaz.
   Aynı hizmeti yeniden açmak için `calistir /ev/ayarlar/http.ks`
   kullanabilirsin. Aynı anda ikinci bir dinleyici başlatma.

Seri konsoldan `masaustu ac` yaz. `MASAUSTU HAZIR` satırı ekran boyutunu
bildirir. `ekran ozet` ile duvar, çubuk, başlık ve içerik karmalarını
oku. `masaustu kapat` ile kabuğa dön. Bu oturum ve yukarıdaki hizmet
için iç diske kurulum veya USB belleğe yazma gerekmez.

## Kabuk

`>` işaretinden sonrasını yazıp Enter'a bas. Diğer satırlar çıktıdır.
Komut adı için `yardim`, tek bir komut için `yardim` ardından adını yaz.
Tab ile tamamla. Yukarı okuyla önceki satırı getir, Ctrl+C ile iptal et.

<!-- dalga27-kapi: tests/drivers/uart/dalga36_pty_qemu.py -->
```text
echo Ağaç İş
```
```cikti
Ağaç İş
```

```oturum
> yardim pwd
pwd çalışma dizinini gösterir.
> echo merhaba
merhaba
```

### Yedi adımda ilk oturum

Depo kökünde `make -j1 -f Makefile -f tests/drivers/mk/97-belge.mk yedi97`
yedi adımı sırayla uygular. Deney x86_64 QEMU için geçici USB imajı,
boş bir `/ev/veri` dizini ve masaustu, echo, duzenle, indir, kemgu ve ir
programlarını hazırlar. Sanal klavyeyi kendisi kullanır. Ağdaki metin
sayfasına yalnız bu deneyin sanal kartıyla ulaşılır. İmaj geçicidir.
Aynı düzeni elle izliyorsan her komutu ayrı satıra yaz.

1. Seri konsolda `KABUK_HAZIR` satırını bekle.
2. `cd /ev/veri` yaz. `yaz not.txt ilk`, `cat not.txt`, `yaz not.txt son` (var olan dosya için HATA var), `cat not.txt`, `echo son > not.txt`, `cat not.txt` ile önce iki kez ilk, sonra son yazdığını gör.
3. `baslat masaustu terminal 2` ile iki pencere aç. `Sol` tek başına pencereyi taşımaz. `Super+Sol` ve `Super+Sağ` ile ikinci pencereyi ekranın iki yarısına sırayla yerleştir. `Esc` ile çık.
4. `ag ayarla 192.0.2.2/24 192.0.2.1` yaz. `indir http://192.0.2.1:8016/veri.bin sayfa.txt` ardından `cat sayfa.txt` ile Merhaba KEMGU satırını oku.
5. `baslat duzenle /ev/veri/ilk.kem` yaz. Düzenleyicide `işlev main() -> tam32 { ver 42; }` yazıp `Enter`, `Ctrl+S` ve `Ctrl+Q` tuşlarına bas. `cat ilk.kem` ile kaynak satırını denetle. `kemgu derle ilk.kem` ardından `calistir /ev/veri/ilk.elf` yaz. Çıkış kodu 42 olmalı.
6. Sorun yaşarsan `log kaydet /ev/veri/log.txt` ile günlüğü USB veri bölümüne kaydet.
7. `kapat` yaz ve QEMU'nun kapanmasını bekle.

İki mimaride de `baslat`, veri bölümünün bin dizininde bulduğu programın tam yolunu `argv[0]` içinde verir (örneğin `/ev/bin/merhaba.elf`).

### Kılavuzda arama

`kilavuz konular` başlıkları listeler. `kilavuz ara pencere` ile metinde
ara. Çekim eklerini de aramak için `kilavuz ara --kok pencerelerden`
yaz. Kısa adı `kilavuz konu yerel-ag-ve-http` gibi kullan.

## Dosyalar

İlk denemeyi geçici `/ram` dizininde yap. `yaz` yeni dosya oluşturur.
Aynı ad FAT32 üzerinde `HATA var`, geçici alanda `HATA hedef zaten var`
yanıtını verir. Her iki durumda da ilk metin korunur. İçeriği değiştirmek
için ikinci adımdaki yönlendirmeyi kullan. Orada çalışma dizini
`/ev/veri`. Aşağıdaki örnekte tam yollar kullanılır ve yalnız RAM
değişir. Yeni bir oturumla başla.

```oturum
> yaz /ram/not.txt ilk
> yaz /ram/not.txt son
HATA hedef zaten var
> cat /ram/not.txt
ilk
> kopyala /ram/not.txt /ram/yedek.txt
> cat /ram/yedek.txt
ilk
> sil /ram/not.txt
> cat /ram/not.txt
HATA bulunamadi
```

Kalıcı dosyalar için kurulu sistemde `/ev` bölümünü kontrol et.
`diskler` ile bağlı bölümleri gör. `cd` ile dizin değiştir ve
`ls` ile içeriği listele. Büyük metinler için `daha` kullan.

### QEMU paylaşılan klasörü

Paylaşım yalnız konak bir dizini dışa aktardığında görünür.
Bağlama noktasını `diskler` ile kontrol et. Deney için boş bir
dizin seç. Konak dosyalarının izinleri konukta da erişimi sınırlayabilir.

## Ağ

Önce `ag durum` ile kirayı ve `ag adres` ile arayüzü kontrol et.
Aşağıdaki sabit adres yalnız örnek sanal ağ içindir. Kurulumdaki
ağsız konukta önce bir sanal ağ kartı gerekir.

```oturum
> ag ayarla 192.0.2.2/24 192.0.2.1
AG AYAR OK
```

### Betik yazma

Betik, alt alta yazılmış kabuk komutlarını tek seferde çalıştıran bir
metin dosyasıdır. Adı `.ks` ile biter. Aşağıdaki satırları Düzenle
penceresinde veya `baslat duzenle` ile yaz. Dosyayı ilk satırda görünen adla
kaydet. `#` ile başlayan satır açıklamadır, çalışmaz.

`eğer` arkasındaki komut başarılıysa ilk bölüm, başarısızsa `değilse`
bölümü çalışır. `değilse` zorunlu değildir. Bloğu tek başına `son` kapatır.
`koşul -f` bir dosyanın, `koşul -d` bir dizinin var olduğunu sınar.

```betik
# /ram/bak.ks
eğer koşul -f /ram/liste.txt
echo liste var
değilse
echo liste yok
son
```

`iken` arkasındaki komut başarılı olduğu sürece bloğu yineler.
Blok içinde koşulu değiştirecek bir komut olmalı, yoksa betik bitmez.
Bu örnek dosyayı silince durur.

```betik
# /ram/sil.ks
iken koşul -f /ram/liste.txt
echo siliniyor
sil /ram/liste.txt
son
```

`için` bir değer listesini sırayla dolaşır. Her turda `$x` sıradaki
değerdir. Bu blok `son` ile değil, tek başına `}` ile kapanır.

```betik
# /ram/say.ks
için x içinde elma armut {
echo $x
}
```

Betikleri `calistir` ile başlat.

```oturum
> calistir /ram/bak.ks
liste yok
> yaz /ram/liste.txt süt
> calistir /ram/bak.ks
liste var
> calistir /ram/sil.ks
siliniyor
> calistir /ram/bak.ks
liste yok
> calistir /ram/say.ks
elma
armut
```

Türkçe harf yazamıyorsan `eger`, `kosul`, `degilse`, `icin` ve `icinde`
yazımları da geçerlidir. Blokları iç içe yazabilirsin.

### Yerel ağ ve HTTP

Önce yerel ağ geçidini kontrol et. Adla erişim başarısızsa DNS ayarına
bak. `indir` ile alacağın dosya için yazılabilir bir dizin seç.
`ag baglantilar` açık uçları, `ag sayac` protokol sayaçlarını gösterir.

İki mimaride de kullanıcı programını çalıştırmak için `baslat` kullan.
Örneğin /ev/bin altında indir.elf kuruluysa ve /ev/veri yazılabiliyorsa
`baslat indir --ilerleme http://192.0.2.1:8016/veri.bin /ev/veri/veri.bin`
yaz. Adresi kendi sanal sunucuna göre değiştir.

- `--ilerleme` her istek çifti için önce hedef dosyayı gösterir. Doğrudan
  dosyaya yazılan gövdede her MiB eşiği geçilince `indir bayt` ile o ana
  kadar alınan bayt sayısı görünür. `indir tamam` dosyanın son boyunu verir.
- Ctrl+C ön plandaki aktarımı durdurur. Hemen ardından `echo $?` ile
  durumu oku. Çalışan program kesildiyse 143, komut satırı iptal edildiyse
  130 görürsün. Başarı 0, aktarım hatası 1, eksik argüman veya hatalı
  başlangıç adresi 2 döndürür.
- Bağlantı kesilirse ağı ve sunucuyu denetle. Eski dosyanın aynı içeriğin
  başlangıcı olduğundan eminsen `--devam` ile yeniden dene. Bu seçenek
  mevcut baytları karşılaştırmaz. Sunucu aralığı desteklemiyorsa başka
  bir dosyaya baştan indir.

### HTTPS ve sertifikalar

Sertifika hatasında saati, sunucu adını ve güvenilen kökü denetle.
Kısmi dosya için `indir --devam` kullan. Yerel sınama sunucusundaki
söz dizimi `indir --devam https://dalga39.test/aralik aralik.txt`
biçimindedir. Bu ad yalnız sınama ağında çözülür.

## Masaüstü

Seri kabukta `masaustu ac` ile grafik oturumu aç. KEMGU düğmesi uygulama menüsünü açar. Görev çubuğu açık uygulamalar,
saat, ağ bağlantısı, disk ve bellek durumunu gösterir. Seri kabuktaki
komutlar grafik oturumdan bağımsız çalışır.

Kurulu x86 masaüstü kapanırken açık pencerelerin türünü, konumunu,
boyutunu, bağlı oldukları sanal masaüstünü, etkin masaüstünü ve terminal dizinlerini `/ayarlar/masa.dat` içine kaydeder.
Masaüstü yeniden açıldığında pencereler geri gelir. Eksik ya da bozuk
kayıtta varsayılan terminal açılır.

Çöp işlemleri yalnız kurulu sistemde geçerlidir. USB denemesinde
Delete onaydan sonra doğrudan siler. Aşağıdaki Dosyalar satırları
masaüstü içindir. Kabuktaki tam ekran `dosyalar` ayrı bir uygulamadır.

| Girdi | İşlev | Tür |
| --- | --- | --- |
| Alt+F1, oklar, Enter | Uygulama menüsünü açar ve uygulamayı seçer | Tuş |
| Super | Tek başına basıp bırakınca masaüstü aramasını açar. Uygulama, ayar veya dosya adı yazın. | İşlem |
| Super+F1 | Masaüstü Yardım penceresini açar. Oklar ve PgUp/PgDn metni kaydırır. Esc pencereyi kapatır. | Tuş |
| Alt+Tab | Etkin masaüstündeki pencerelerin küçük önizlemelerini açar. Alt basılıyken Tab ile sıradaki uygulamaya geçer. | Tuş |
| Alt+Shift+Tab | Önceki pencereye döner. | Tuş |
| Alt+F4 | Odaktaki pencereyi kapatır. | Tuş |
| Alt+Shift+F1 | Güç menüsünü açar. Bilgisayarı buradan kapatabilir veya yeniden başlatabilirsiniz. | Tuş |
| Alt+Insert | Klavyeyle yönetilen işaretçiyi açar. Oklar ilerletir, Boşluk sol, Enter sağ düğmedir. Esc kapatır. | Tuş |
| Super+D | Etkin masaüstündeki pencereleri küçültür. Görev çubuğundan veya Alt+Tab ile geri açabilirsiniz. | Tuş |
| Super+L | Masaüstünü kilitler. Aynı hesabın parolasıyla açık pencerelere dönülür. | Tuş |
| Ctrl+Alt+L | Super+L gibi masaüstünü kilitler. İki tuş birleşimi de oturum parolası gerektirir. | Tuş |
| Ctrl+Alt+Boşluk | Masaüstünde Türkçe Q, US ve Türkçe F arasında geçer. | Tuş |
| Ctrl+Boşluk | x86 klavye sürücüsünde US ve Türkçe Q arasında geçer. Masaüstü ayarını kaydetmez. | Tuş |
| Alt+F2 | Uygulama kısayollarını düzenler. | Tuş |
| Alt+F3 | Bildirim geçmişini açar. | Tuş |
| Kilit ekranında F2 | Yerel giriş ekranına döner. Önceki masaüstü bekler ve çalışan işler UID değerlerini korur. | İşlem |
| Ctrl+Alt+Ok | Dört sanal masaüstü arasında geçer. Sol/Yukarı önceki, Sağ/Aşağı sonraki masayı açar. | Tuş |
| Ctrl+Alt+Shift+Ok | Odaktaki pencereyi önceki veya sonraki masaüstüne taşır. Etkin masaüstü görev çubuğundaki dört çizgide vurgulanır. | Tuş |
| Alt+Ok, Alt+Shift+Ok | Pencereyi taşır ya da boyutunu değiştirir. | Tuş |
| Başlığı sürükleme | Pencereyi taşır. Kenara sürükleme aynı yönde döşer. | İşlem |
| Kapatma düğmesi | Sağ üstteki çarpıyla kapatır. Kaydedilmemiş belgede E ile vazgeçin, H ile düzenlemeye dönün. | İşlem |
| Başlığı çift tıklama | Büyütür veya önceki boyuta döner | İşlem |
| Başlıktaki çizgi, görev çubuğundaki düğme | Küçültür veya geri açar | İşlem |
| Dosyalar'da Backspace | Üst dizine döner. F4 ile yeni klasör oluşturabilirsiniz. | Tuş |
| Dosyalar'da F2, F5, F6 | Görünümü değiştirir, kopyalar ya da taşır | İşlem |
| USB dizininde F3 | USB diskini eşitleyip güvenle çıkarır | İşlem |
| Dosyalar'da F4 | Klasör adı ister. F5 ve F6 için hedef adı veya tam yolu girin. | Tuş |
| Dosyalar'da Ctrl+C, Ctrl+V | Seçili dosyayı panoya alır ve açık dizine kopyalar. Klasörde ve çoklu seçimde çalışmaz, orada F5 kullanın. Panoda ekran görüntüsü varsa Ctrl+V onu yapıştırır. | Tuş |
| Dosyalar'da Ctrl+S, Ctrl+A, Shift+Ok | Ada göre sıralar, tümünü seçer veya yan yana dosyaları seçer. | Tuş |
| Çöpte Ctrl+Z | Dosyalar'da F7 ile açtığınız çöpten seçili öğeyi geri alır. F8 de aynı işi yapar. | Tuş |
| Dosyalar'da ve Düzenle'de Ctrl+Shift+O | Son dosyaları gösterir. | Tuş |
| Dosyalar'da Delete, F7, F8, F9 | Çöpe taşır, çöpü açar, geri alır veya boşaltır | İşlem |
| Düzenleyici'de F5 | Kayıtlı .kem dosyasını kemgu.elf ve ir.elf ile derleyip çalıştırır. Altta ilk altı çıktı satırını, çıkış kodunu, ayrılan belleği ve süreyi gösterir. Shift+F5 masaüstüne F5 ELF kısayolu ekler. Kaynakta hata varsa imleç ilk tanıya gider. --ornekler ile kurulan kesir.kem, lambda.kem, ulke.kem, yazi.kem ve zaman.kem dosyalarını açabilirsiniz. | İşlem |
| Düzenleyici'de F7 | Kayıtlı `.kem` dosyasını `kemgu.elf --check` ile denetler. İlk altı tanıdan birine tıklayarak satır ve sütuna gidin. | İşlem |
| Düzenleyici'de Shift+F7 | Kayıtlı `.kem` için LLVM IR metnini satır sayısı ve işlev adlarıyla açar. | Tuş |
| Düzenleyici'de Ctrl+Shift+N | Yeni KEMGU dosyası şablonunu açar. | Tuş |
| Dosyalar'da ZIP veya TAR üzerinde Enter | Arşiv yöneticisini açar. Oklarla bir üye seçip Enter ile arşivin yanına çıkarın. | İşlem |
| Dosyalar'da F11 | Seçili dosyayı ZIP'e yazar ve arşiv yöneticisinde açar. | İşlem |
| Dosyalar'da Ctrl+F | Açık dizinde dosya aramasını başlatır. F2 ile ad ve içerik arasında geçiş yapılır. | Tuş |
| Düzenle'de Ctrl+S | Belgeyi kaydeder | Tuş |
| Düzenle'de Ctrl+Shift+S | Yeni bir adla kaydeder. Var olan bir dosyayı seçerseniz özgün belgeye dönersiniz. | Tuş |
| Ctrl+C, Ctrl+V | Terminal ve Düzenle arasında seçili metni aktarır | Tuş |
| Super+V | Oturumda kopyalanan son 20 metni açar. Oklarla dolaşın, Enter ile panoya alın ve Ctrl+V ile yapıştırın. Esc panoyu değiştirmeden kapatır. | Tuş |
| Dosyalar'dan Düzenle'ye sürükleme | Metin dosyasını açar | İşlem |
| İlk açılış | F2 önceki adıma döner. Enter ilerler. Esc kurulumu kapatır. F3 yüksek karşıtlığı, F4 büyük yazıyı açıp kapatır. | İşlem |
| Ayarlar'da Ekran | Sol ve Sağ aday kipi seçer. Enter önizler. 15 saniyede Enter onaylar, Esc geri alır. | İşlem |
| Ayarlar'da F2 ve F3 | İçerik yazısını büyütür ve yüksek karşıtlığı açar | İşlem |
| Ayarlar'da F1 | Ağ sekmesini açar. Ağ arayüzlerini gösterir ve DHCP veya sabit IPv4 ayarını uygular. | İşlem |
| Ayarlar'da F12 | Yönetici açılış ESP'sinde NTP, ağ günlüğü ve sürücü kara listesini düzenler. | İşlem |
| Ayarlar'da F5, F6 | Parlaklığı ve boşta ekranın kapanma süresini değiştirir | İşlem |
| Ayarlar'da F11 | Otomatik temayı açar veya kapatır. Yerel saat 07:00–19:00 arasında açık, akşam 19:00'dan itibaren koyu tema uygulanır. | İşlem |
| Super+Ok | Odaktaki pencereyi ilgili yarıya döşer. Yatay ve dikey okları art arda kullanmak pencereyi çeyreğe döşer. | Tuş |
| Başlığı kenara veya köşeye sürükleme | Bırakınca yarıya veya çeyreğe döşer. Başlığı içeri çekince pencere önceki boyutuna döner. | İşlem |
| Masaüstü simgesini sürükleme | Simgeyi bırakırken boş ızgara hücresine hizalar. Esc sürüklemeyi iptal eder. | İşlem |
| Görev çubuğundaki saate sol tıklama | Aylık takvimi açar veya kapatır. | İşlem |
| Görev çubuğundaki saate sağ tıklama | Dijital ve analog Saat penceresini açar. | İşlem |
| Saat'te F2/F3 | Kronometreyi başlatır veya duraklatır, F3 sıfırlar. | İşlem |
| Saat'te F4/F5/F6 | F4 ile dakika ve saniyeyi girip Enter'a basın. F5 geri sayımı başlatır veya duraklatır, F6 sıfırlar. | İşlem |
| Saat'te F7/F8 | F7 ile saat ve dakikayı girip Enter'a basın. Alarm bir kez çalar. F8 alarmı iptal eder. | İşlem |
| Ctrl+Alt+M | Müzik penceresini açar. Oklarla bir WAV dosyası seçin. Ctrl+L ile başka bir klasör açabilirsiniz. | Tuş |
| Müzik'te Enter, Boşluk, N, + ve - | Enter seçili parçayı çalar. Boşluk duraklatır veya sürdürür, N sonraki parçaya geçer, + ve - ses düzeyini değiştirir. | Tuş |
| Takvim'de Ok, PgUp/PgDn, Home | Gün, ay ve bugün arasında gezinir. Bir günü fareyle de seçebilirsiniz. | İşlem |
| Takvim'de Enter ve Esc | Enter seçili güne not eklemeyi başlatır ve kaydeder. Esc girişi iptal eder. Notlar `/ev/takvim` altında tarih başına bir dosyaya eklenir. | İşlem |
| Hesap makinesinde Enter | İfadeyi değerlendirir | İşlem |
| Hesap makinesinde F2 | Temel ve bilimsel kip arasında geçer. Yukarı/Aşağı son 16 ifadeyi geri çağırır. PgUp/PgDn sonuçları kaydırır. | İşlem |
| PrintScreen / Alt+PrintScreen | Tam ekranı veya etkin pencereyi `/ev/Resimler` altında PNG olarak kaydeder. | Tuş |
| Super+F12, Super+Alt+F12, Super+Shift+F12 | PrintScreen tuşu olmayan klavyede ekranı, etkin pencereyi veya seçtiğiniz alanı kaydeder. | Tuş |
| Shift+PrintScreen | Sol düğmeyle bir alan seçin ve bırakın. Esc seçimi iptal eder. | Tuş |
| Düzenle'de Ctrl+F, Ctrl+H, Ctrl+I | Metin arar, değiştirir veya harf duyarlılığını seçer. | Tuş |
| Düzenle'de Ctrl+G, Ctrl+L | Satıra gider veya satır numaralarını gösterir. | Tuş |
| Düzenle'de Ctrl+Z, Ctrl+Y | Son değişikliği geri alır veya yineler. | Tuş |
| Düzenle'de Ctrl+Shift+Z | Ctrl+Y gibi, geri alınan değişikliği yineler. | Tuş |
| Düzenle'de Ctrl+Shift+Sol, Ctrl+Shift+Sağ | Seçimi sözcük sınırına kadar genişletir. | Tuş |
| Terminal'de Ctrl+Shift+C, Ctrl+Shift+V | Seçimi kopyalar veya metni yapıştırır. | Tuş |
| Terminal'de PgUp, PgDn | Geçmişte gezinir. Seçim yoksa Ctrl+C yerel ön plan işini durdurur. | Tuş |
| Görüntüleyici'de +, -, 0 | Yaklaşır, uzaklaşır veya resmi sığdırır. Sol ve Sağ aynı klasörde gezinir. | Tuş |
| Görev yöneticisinde Delete | Seçilen süreci durdurmak için onay ister. Enter onaylar, Esc vazgeçer. | Tuş |
| Ayarlar'da F4 | Gölge ve animasyonu değiştirir. | Tuş |
| Ayarlar'da Del | Genel sekmesinde varsayılanlara dönmek için onay ister. Enter onaylar, Esc vazgeçer. | İşlem |
| Ayarlar'da F7, F8, F9, F10 | Tekrar gecikmesi, hızı, gri tonlu yazı ve arayüz ölçeğini değiştirir. | Tuş |
| Okuyucu ve Metin tarayıcıda Ctrl+L, Alt+Sol, Alt+Sağ | Adresi düzenler, geri veya ileri gider. | Tuş |
| Okuyucu ve Metin tarayıcıda Ctrl+F, Ctrl+S, Ctrl+D, Ctrl+B, Ctrl+H | Arar, kaydeder, yer imi ekler, yer imlerini veya geçmişi açar. | Tuş |
| Okuyucu'da Ctrl+T, Ctrl+Tab, Ctrl+W | Sekme açar, değiştirir veya kapatır. | Tuş |
| Okuyucu'da Ctrl+K, Ctrl+Enter, Ctrl+C | Bağlantı adresini kopyalar, bağlantıyı geçmişe ekleyerek açar veya seçimi kopyalar. | Tuş |
| Okuyucu'da Ctrl+=, Ctrl+-, Ctrl+0, Ctrl+R | Büyütür, küçültür, ölçeği sıfırlar veya okuma kipini değiştirir. | Tuş |
| Esc | Giriş alanı veya panel açık değilken oturumdan kabuğa döner. Kapat da oturumdan çıkar. Bilgisayar çalışmayı sürdürür. | İşlem |

### Türkçe klavye düzenleri

Türkçe Q ve Türkçe F düzenleri x86'da PS/2 ve USB, ARM64 QEMU'da virtio
klavyelerde çalışır.

AltGr ile `@ € ~ | { } [ ] \` yazabilirsiniz. Önce `^`, `¨` veya `´`
ölü tuşunu, ardından bir sesli harfi kullanarak harfe işareti ekleyin.
Caps Lock açıkken `i` harfi `İ`, `ı` harfi `I` olur.

Masaüstü düzeniyle sürücü geçişini kısayol tablosunda ayrı ayrı
bulabilirsiniz. Etkin düzen ve Caps Lock ile Num Lock işaretleri görev
çubuğundadır.

### Günlük uygulamalar

Takvim bugünü RTC saatinden alır. Aya ve güne oklarla geçin, Enter ile
tarih seçip not ekleyin. Görev çubuğundaki saate sağ tıklayarak kadranı,
kronometreyi, geri sayımı ve sesli alarmı açın.

Müzik çalar WAV klasörlerini açar ve çalarken diğer pencereleri
kullanabilirsiniz. Resim galerisi PNG ve JPEG dosyalarını açar. Ekran
görüntülerini galeride Ctrl+L ile `/ev/Resimler` dizinine giderek açın.
Pano geçmişinden daha eski bir metni seçip Ctrl+V ile yapıştırabilirsiniz.

Hesap makinesinde F2 bilimsel kipi açar. `kok(2)` karekökü,
`sin(30)` ve `cos(60)` derece cinsinden trigonometrik değeri,
`us(2,-3)` ise tam sayı kuvvetini hesaplar. Bilimsel kip en çok üç
ondalık basamak gösterir. Üs −31 ile 31 arasında olmalıdır.

Notlar'da `notlar listele --markdown` kayıtlı metinlerdeki başlıkları,
listeleri ve kalın vurguları terminalde biçimlendirir.

Okuyucu'da Ctrl+L ile HTTP veya HTTPS adresi yazıp Enter'a basın.
Ctrl+T yeni sekme açar, Ctrl+Tab sıradaki açık sekmeye geçer.
Ctrl+W sekmeyi kapatır. Sonuncuyu kapatırsanız boş bir sekme kalır.
En çok sekiz sekme açabilirsiniz. Her sekmenin gezinme geçmişi,
yakınlaştırması ve kaydırma konumu ayrıdır. Sekme değiştirmeden önce
yüklemenin tamamlanmasını bekleyin. Form alanları geçişte sıfırlanır.

Sunucu bir dosya eki gönderirse Okuyucu alınan bayt sayısını gösterir.
64 KiB sınırına kadar sıkıştırılmamış ekleri Enter ile /ev altına kaydedin.
Esc aktarımı veya kaydı iptal eder. Güvenli olmayan adlar indirme.bin olur.
Var olan bir dosyanın üzerine yazılmaz.

Okuyucu sesi kendiliğinden indirmez ve çalmaz. Ses indir bağlantısını
seçerseniz aynı indirme ve kayıt kuralları uygulanır. Sunucu bir ek adı
vermediğinde ses dosyasının adı ses.bin olur.

DNS, TCP, TLS ve HTTP hata sayfalarında F5 aynı adresi yeniden ister.
İstek GET kullanır. Gönderdiğiniz formun içeriği tekrarlanmaz.
Adresi değiştirmek için Ctrl+L kullanın.
Bağlantıyı tıklayın, Alt+Sol ile geri ve Alt+Sağ ile ileri gidin.
Yukarı ve Aşağı tuşları veya fare tekerleği sayfayı kaydırır.
Geniş sayfada Sol ve Sağ yatay kaydırır. Form alanındaysanız
önce Esc ile odaktan çıkın.
Sertifika doğrulanamazsa sayfa açılmaz. Okuyucu küçük HTML
belgelerini gösterir. Sınırlar 4 KiB, 96 açılı ayraç (`<`)
ve 512 bayt gömülü CSS. JavaScript çalışmaz.
Yukarı ve aşağı okları veya fare tekerleği önce görünür bir
kaydırma kutusunu, sınırda sayfayı kaydırır.

Formda bir alanı veya etiketini tıklayın. Tab ileri, Shift+Tab
geri gider. Metinde oklar, Home, End, Backspace ve Delete çalışır.
Boşluk işaretler, listede oklar seçer. Esc alanı bırakır.
Göndermek için gönder düğmesini tıklayın veya Enter kullanın.
Gönder düğmesi odaktayken Boşluk da çalışır. Çok satırlı alanda
Enter yeni satır açar. HTTPS sayfasından HTTP
adresine geçişte uyarıyı Enter ile onaylayın veya Esc ile iptal edin.
Parola yalnız HTTPS üzerinden POST ile gönderilebilir.

Ctrl+F ile metni arayın. Aynı metni tekrarlamak sonraki eşleşmeye
gider. İ ve i aynı kabul edilir, I ve ı ayrı bir çifttir. Bir
bağlantıdaki #id ilgili öğeye gider. Geri ve ileri sayfayı yeniden
yükler, doldurduğunuz alanları saklamaz.

Metni fareyle sürükleyerek veya Shift ve ok tuşlarıyla seçin.
Ctrl+C seçimi masaüstü panosuna kopyalar. İlk 1023 bayt içinde
kalan tam karakterler alınır.

Ctrl+S ile /ev altında kaydetmek için bir dosya adı yazın.
.txt görünür metni, .html sayfa kaynağını saklar. Var olan dosyanın
üzerine yazmak için Enter tuşuna basın. Esc veya tıklama iptal eder.

Ctrl+K odaktaki bağlantının adresini kopyalar. Ctrl+Enter bağlantıyı
geçmişe ekleyerek açar. Odak yoksa seçimdeki ilk bağlantı kullanılır.
Seçim de yoksa sayfadaki ilk bağlantı kullanılır.

Ctrl+= ile üç kata kadar büyütün, Ctrl+- ile küçültün. Ctrl+0
özgün boyuta döner. İlk görünen metin düğümü ekranda tutulur.

Ctrl+R okuma kipini açar veya kapatır. Gezinme, kenar ve alt bilgi
öğeleri gizlenir. Geçmişte her sayfa kendi kipini korur.

Tab ve Shift+Tab görünür bağlantılar ile alanlar arasında dolaşır.
Önce pozitif tabindex değerleri küçükten büyüğe, ardından sıfır
ve sıra belirtilmemiş öğeler gelir. Negatif değerler atlanır.
Mavi çerçeve odağı gösterir. Bağlantıyı Enter ile açın. Resim bağlantısının alternatif
metni durum satırında gösterilir. Esc odağı bırakır.

Ctrl+H son ziyaret edilen adresleri en yeniden başlayarak listeler.
F3 son arama eşleşmesini seçer. Ctrl+F seçili metni arama alanına
getirir. 256 baytı aşan bir seçimde arama alanı boş kalır.

Ayrıntı özetine tıklayın veya Tab ile özete gelip Enter ya da Boşluk
tuşuna basın. Aynı işlemi tekrarlayarak ayrıntıyı kapatabilirsiniz.

Okuyucu'da Ctrl+D geçerli adresi kaydeder. Ctrl+B yer imlerini,
Ctrl+H geçmişi açar. Oklarla seçip Enter ile gidin. Her liste
16 adres tutar. Bozuk liste üzerine yazılmaz.

Metin tarayıcıda Ctrl+L adresi seçer. Alt+Sol ve Alt+Sağ
sayfalar arasında gezinir. Ctrl+F sayfada metin arar. Ctrl+S
dosya adı sorar ve sayfanın HTML içeriğini `/ev` altında kaydeder.
Ctrl+D yer imi ekler. Ctrl+B yer imlerini, Ctrl+H ziyaret geçmişini açar.

Düzenle'de Ctrl+F metin arar. Ctrl+H arananı ve yeni metni ister.
1 tek eşleşmeyi, 2 tümünü değiştirir. Ctrl+I harfe duyarlılığı
değiştirir. Ctrl+G satıra gider ve Ctrl+L satır numaralarını gösterir.
Ctrl+Z geri alır, Ctrl+Y yineler. Ctrl+S belgeyi kaydeder.

Otomatik güvenli kip, art arda iki açılışta aynı sürücünün yarım
kaldığı tanı günlüğünde görülürse üçüncü açılışta devreye girer.
Masaüstü bir bildirim gösterir ve sorunlu sürücü o açılışta kapalı
kalır. Temiz kapanış sayacı sıfırlar.

Alt+F3 bildirim geçmişini açar. Oklar ve PgUp/PgDn listeyi kaydırır.
Home ve End listenin başına veya sonuna gider. Esc paneli kapatır.

**Otuz masaüstü alıştırması**

İlk altı uygulama bu alıştırmalarda Terminal, Dosyalar, Düzenle,
Görüntüleyici, Ayarlar ve Görev yöneticisidir. Görüntüleyici PNG ve
JPEG açar. + büyütür, − küçültür, 0 ilk görünüme döner.
Sol ve Sağ aynı dizindeki resimler arasında gezinir.

Her işe Terminal 1 açıkken başlayın. Uygulamayı Alt+F1 ile menüden
oklarla seçip Enter'a basın. Dosyalar'da bir yolun her parçasını da
aynı şekilde açın. “Seç” son adın üzerinde durmak anlamına gelir.
Bir alıştırma bitince açtığınız pencereleri kapatın. Bir deneme
taslağını atmak isterseniz onay sorusuna E ile yanıt verin.
Kısayol dışında, istenen metni yazdıktan sonra Enter'a basın. Alt+F4 pencereyi kapatır.
Düzenle ilk kayıtta ad sorar. Esc ile çıkarken açık bir taslak varsa
onay istenir. H ile belgeye dönün. E yalnız o belgeyi kapatır. Ctrl+Shift+S
başka bir adla kaydeder.
Var olan adı kullanırsanız bir kopya oluşturulmaz.

Deneme imajında /ev/is içinde not.txt “eski eski”, asıl dosyalar
ad.txt, git.txt ve sil.txt “örnek” içerir. /ev/yeni boştur.
foto klasöründe a.png sağlam, b.png bozuktur. uzun.txt tek satırda
8192 harf içerir. /ev/yaz.elf yalnız bu alıştırma için gelir.
“Hata” işlerinde özgün dosyaları koruyun. Dosya adı geçmeyen
işlerde belgeler değişmez. Dolu disk ve salt okunur kök sınamaları
için deneme sürümü ilgili kayıt hatasını üretir.

01. `Düzenle → çığ → Ctrl+S → /ev/yeni/ilk.txt` ile ilk dosyayı oluşturun, Kaydedildi iletisini ve çığ satırını doğrulayın.

02. `Dosyalar → is/ad.txt seç → F6 → son.txt` ile adı değiştirin, İşlem tamamlandı iletisini ve son.txt içinde örnek satırını doğrulayın.

03. `Dosyalar → is/git.txt seç → F6 → /ev/yeni/git.txt` ile taşıyın, İşlem tamamlandı iletisini ve hedefte örnek satırını doğrulayın.

04. `Dosyalar → is/sil.txt seç → Delete → E → F7 → sil.txt seç → F8 → F7` ile çöpten dönün, listede sil.txt ve içinde örnek satırı kalsın.

05. `Düzenle → ışık → Ctrl+S → /ev/yeni/çiçekli-günün-öyküsü.txt` ile uzun ad verin, Kaydedildi iletisini ve ışık satırını doğrulayın.

06. `Dosyalar → is/not.txt → Ctrl+F → eski` ile arayın, Bulundu iletisini görün ve dosyayı değiştirmeyin.

07. `Dosyalar → is/not.txt → Ctrl+H → eski → yeni → 2 → Ctrl+Z` ile iki sözcüğü değiştirip geri alın, ekranda ve diskte eski eski kalsın.

08. `Dosyalar → is/not.txt → Ctrl+Shift+S → /ev/yeni/kopya.txt` ile farklı kaydedin, Kaydedildi iletisi görünsün ve iki dosyada da eski eski kalsın.

09. `Düzenle → taslak → Alt+F4 → H` ile kapatmayı iptal edin, taslak ekranda kalsın ve dosya oluşmasın.

10. `Terminal → calistir /ev/yaz.elf → Dosyalar → yeni/selam.txt` ile terminal çıktısını açın, ekranda ve dosyada merhaba okuyun.

11. `Dosyalar → foto/a.png → +` ile resmi iki kat büyütün, ortadaki renkleri görün ve PNG değişmesin.

12. `Ayarlar → F3 → Alt+F4 → Ayarlar` ile yeniden açın, Karşıt tema satırını doğrulayıp F3 ile normal temaya dönün.

13. `Görev yöneticisi → F2` ile yükü izleyin, bellek grafiğinde 10 dk yazsın.

14. `Terminal aç → Sol/Üst → Sağ/Üst → Sol/Alt → Sağ/Alt → Ctrl+Alt+Sağ, Sol/Üst → Sağ/Üst → Sol/Alt` sırasıyla her köşe için yeni terminal açıp Super basılıyken iki yön tuşuna basın, iki masada dört ve üç pencereyle sonuncu solda altta görünsün.

15. `Alt+F1 → altı uygulamayı sırayla aç ve Alt+F4 ile kapat` yolunu yalnız klavyeyle izleyin, Terminal 1 geri gelsin.

16. `Menüye tıkla → altı uygulamayı sırayla aç ve çarpıyla kapat` yolunu yalnız fareyle izleyin, Terminal 1 geri gelsin.

17. `Dosyalar → is/not.txt seç → F5 → /ev/yeni/yedek.txt` ile kopyalayın, İşlem tamamlandı iletisi ve iki dosyada eski eski görünsün.

18. `Dosyalar → is → F2` ile görünümü değiştirin, not.txt yanında [F] görünsün.

19. `Dosyalar → foto/a.png → + → 0` ile ölçeği sıfırlayın, özgün renkleri ve değişmemiş PNG dosyasını doğrulayın.

20. `Terminal → yardim` ile komutları listeleyin, panonun iki kısayolunu okuyun.

21. Hata · `Düzenle → veri → Ctrl+S → /ev/yeni/dolu.txt` ile dolu diske kaydetmeyi deneyin, yer açma uyarısı çıksın ve dosya oluşmasın.

22. Hata · `Terminal → calistir /ev/yok.elf` ile olmayan dosyayı çalıştırın, bulunamadı iletisini görün.

23. Hata · `Dosyalar → foto/b.png` ile bozuk resmi açın, Resim açılamadı iletisi görünsün ve dosya korunsun.

24. Hata · `Dosyalar → foto/uzun.txt → End → Ctrl+G → 2` ile uzun satırın ötesine gitmeyi deneyin, Satır bulunamadı iletisi görünsün ve 8192 harf korunsun.

25. Hata · `Düzenle → veri → Ctrl+S → /salt.txt` ile salt okunur köke yazmayı deneyin, uyarı çıksın ve dosya oluşmasın.

26. Hata · `Düzenle → başka → Ctrl+S → /ev/is/not.txt` ile kayıtlı bir adı deneyin, çakışma uyarısı çıksın ve eski eski korunsun.

27. Hata · `Düzenle → dene → Ctrl+S → /ev/yok/deneme.txt` ile olmayan dizine yazın, dizin uyarısı çıksın ve dosya oluşmasın.

28. Hata · `Dosyalar → is/not.txt → Ctrl+F → armut` ile olmayan sözcüğü arayın, Bulunamadı iletisini ve değişmemiş dosyayı doğrulayın.

29. Hata · `Terminal → cd /ev/yok` ile olmayan dizine geçin, dizin uyarısı çıksın ve konum değişmesin.

30. Hata · `Düzenle → taslak → Esc → H → Alt+F1 → Kapat → H` ile iki çıkış yolunu da iptal edin, taslak ekranda kalsın ve dosya oluşmasın.

### Pencereli masaüstü

Pencere yönetimi için [girdi tablosunu](#masaüstü) kullan.
Kayıtlı masaüstü yerleşimi, düzenleyicideki kaydedilmemiş değişiklikleri korumaz.

### ARM64 RAMFB masaüstü

RAMFB sağlanan ARM64 imajında görüntü için QEMU penceresini aç.
Seri kabuk ayrı çalışır. x86 için hazırlanan ELF dosyalarını bu
konukta kullanamazsın. [ARM64 seri kabuk örnekleri](kullanici/arm.md)
için `kemgu>` istemini bekle. Bu imajda ilk notu `/ev/not.txt` yoluna yaz.

Kurulu diskte ARM64 için derlenmiş `/ev/bin/masaustu.elf` varsa ve RAMFB
bağlıysa `giris` başarılı olduğunda masaüstü açılır. Esc ile seri kabuğa
dönebilirsin. RAMFB olmadan giriş doğrudan seri kabuğa döner. İki mimaride
de program arama yoluna kurulan masaüstünü `baslat masaustu oturum` ile
açabilirsin. ARM64 için virtio klavye ve tablet gerekir. ELF kurulmamışsa
çekirdek kendi masaüstünü açmaz. `make calistir_betik105` deneyindeki
betikler kuruluysa terminalde `calistir /ev/bin/a.ks iki` yazabilirsin. Betik ayrı bir süreçte
çalışır. Zincir, boru, yönlendirme ve `$( )` isteyen betiği seri kabukta
çalıştır: terminal böyle bir satırı numarasıyla bildirir ve betiği
başlatmaz. Ön plandaki betiği Ctrl+C ile durdurabilirsin.
`cd /ev/bin` ardından `calistir iki.ks &` yazarsan aynı terminalde
`echo` veya `pwd` kullanabilirsin. Pencere başına bir çocuk çalışır.
İkinci iş için başka terminal aç ve Alt+Tab ile geçiş yap. Arka plandaki
betiği Görev yöneticisinden durdurabilirsin. Bittiğinde çıkış kodu görünür.

Yönetici oturumunda saat dilimi ve pencere yerleri etkin FAT32 veri
bölümünün `/ayarlar` dizinine kaydedilir. Tema ve klavye düzeni
`/sistem` altındaki kişisel kaydında saklanır. Ctrl+Alt+L ile
kilitle ve parolanla aç. F5 iki mimaride de görüntü renklerini yazılımla
kısar. Fiziksel arka ışık değişmez. ARM64 RAMFB üzerinde GOP kip
değiştirme ve x86 güç yönetimi çağrıları `-95` döner.

Aşağıdaki pencere kesitleri ARM64 üzerinde 1024×768 çözünürlükte
alındı. Dosyalar'da seçtiğin metin Düzenle'de, PNG dosyası
Görüntüleyici'de açılır.

| Terminal | Dosyalar |
|---|---|
| ![Terminalde komut çıktısı](kullanici/ekran/terminal.png) | ![Ev dizinindeki belgeler](kullanici/ekran/dosyalar.png) |
| **Düzenle** | **Görüntüleyici** |
| ![Metni Ctrl+S ile kaydetme](kullanici/ekran/duzenle.png) | ![Örnek PNG dosyası](kullanici/ekran/goruntuleyici.png) |
| **Ayarlar** | **Görev yöneticisi** |
| ![Ekran ve klavye ayarları](kullanici/ekran/ayarlar.png) | ![F2 ile ağ sayacı](kullanici/ekran/gorev.png) |

### Masaüstünde ilk ayarlar

1. Alt+F1 ile KEMGU menüsünü açın ve Ayarlar'ı seçin. Tema satırına
   tıklayın. Yazıyı büyütmek için F2'yi kullanın.
2. Duvar satırında `/ev/duvar.png` gibi bir resim yolu girin ve
   Enter'a basın. Düz zemin için `-` yazın.
3. Saat diliminde `+03:00` örneğindeki gibi UTC farkını girin.
   Klavye satırı Türkçe Q, US ve Türkçe F düzenleri arasında geçiş yapar.
4. Ayarlar'da F1 ile Ağ sekmesini açın. Sekme ağ arayüzlerini ve etkin
   adresi gösterir. **DHCP uygula** otomatik adres alır. **Sabit IPv4 düzenle**
   alanına adres ve ağ maskesi, ağ geçidi, DNS ve isterseniz ikinci
   DNS adresini girip Enter'a basın. Örneğin
   `10.0.2.42/24 10.0.2.2 10.0.2.3` yazın. `/24` yerine
   `/255.255.255.0` da yazabilirsiniz. Esc Genel sekmesine döner.
5. Ekran satırından 1024×768, 1280×800 veya 1920×1080 seçin.
   Ayarlar yeniden başlatma isterse yeni kip sonraki açılışta uygulanır.

Yerel hesapla giriş yaptıktan sonra Ayarlar'daki tema ve klavye
seçimleri hesabınıza kaydedilir. Diğer hesaplar kendi seçimleriyle
açılır. Yeni bir hesap sistem varsayılanlarını kullanır.

Görünüm ve sistem ayarları kurulu imajda `/ayarlar` altında saklanır.
F6 ile boşta ekran süresini ayarlayabilirsiniz.

Ağ sekmesindeki **Bağlantıyı test et**, etkin ağ geçidine bir ICMP
yankı isteği gönderir. Sonuç, ağ geçidinin yanıtını veya bağlantı
durumunu gösterir.

Ağ sekmesinde uygulanan profil açılış ESP'sindeki `/EFI/KEMGU/AYAR.TXT`
dosyasında `ag_ipv4` satırına kaydedilir. Geçersiz girişte ayarlar
korunur ve pencere bir hata gösterir.

Kurulu x86 sisteminde yönetici hesabıyla Ayarlar'da F12'ye basın.
Açılış ESP'sindeki `/EFI/KEMGU/AYAR.TXT` satırlarını görür ve tek
satırlık değişikliği Enter ile kaydedersiniz. Örneğin `ntp=kapali`
otomatik saat eşitlemesini kapatır. `ag_log=kapali` ağ günlüğünü
kapatır. Bir günlük alıcısını `ag_log=IPv4:port` biçiminde, düzeyi
`ag_log_duzey=bilgi`, `uyari` veya `hata` olarak girin.
`surucu_kapali=hda` sürücüyü sonraki açılış için kapatır,
`surucu_acik=hda` aynı kaydı kaldırır. Bu ayarlar sonraki
açılışta uygulanır. Geçersiz girişte pencere hata gösterir.

### Masaüstünde oturum ve çöp kutusu

Kilit ve çöp işlemleri için [masaüstü tablosuna](#masaüstü) bak.
Çöp kutusu kurulu sistem gerektirir. USB denemesinde silme onayı
dosyayı doğrudan siler. Kabuktan açılan `dosyalar` ayrı bir programdır.
Komut yardımındaki F5, F6 ve F7 tam ekran kipine aittir. F7 burada
dizin oluşturur. `--pencere` kipinde bu üç tuş işlenmez.

### Masaüstünde uygulama alıştırmaları

Bir klasör aç, bir metin oluştur ve Ctrl+S ile kaydet. Alt+Tab ile
klasöre dön ve dosyayı tekrar aç. Ctrl+C ile bir satır kopyala.
Super+V ile pano geçmişine bak ve Ctrl+V ile yapıştır.

## Uygulamalar

Alt+F1 ile menüyü aç. Görünen seçenekler imaja ve menü ayarına bağlıdır.
Bazı araçlar görev çubuğundan veya kısayoldan açılır.

| Uygulama | İlk işlem |
|---|---|
| Terminal | Çalışma dizinini görmek için `pwd` yaz. |
| Dosyalar | Oklarla seç, Enter ile aç. F3 yalnız USB dizininde çıkarma ister. |
| Düzenle | Ctrl+F ile ara, Ctrl+S ile kaydet. |
| Görüntüleyici | Dosyalar içinden bir resmi aç. |
| Ayarlar | Tema seç, yazıyı F2 ile büyüt. |
| Hesap makinesi | İfadeyi yazıp Enter'a bas. Bilimsel kip için F2 kullan. |
| Görev yöneticisi | İşlemci kullanımını izle. Bir süreci sonlandırmadan önce adını kontrol et. |
| Okuyucu | Okuyacağın belgeyi seç ve sayfalar arasında ilerle. |
| Metin tarayıcı | Ctrl+L ile adres satırına geç. |
| Resim galerisi | Ctrl+L ile resim klasörünü seç. |
| Dosya arama | Aradığın adın bir bölümünü yaz. |
| Sistem Bilgisi | Donanım ve bellek bilgilerini gözden geçir. |
| Takvim | Bir gün seçip Enter ile not ekle. |
| Saat | F2 ile kronometreyi başlat, F3 ile sıfırla. |
| Müzik | WAV dosyasını seçip Enter'a bas. Çalma desteği ses aygıtına bağlıdır. |
| Masaüstü Yardım | Super+F1 ile aç, PgDn ile ilerle ve Esc ile kapat. |
| Günlükler | Tanı açıkken son açılış kayıtlarına bak. |
| Arşiv yöneticisi | Arşivin içindekileri incele, çıkarma hedefini seç. |
| Güncelleme geçmişi | Son güncelleme sonucuna bak. |
| LLVM IR | Üretilen ara kodu incele. |

### Terminal

Grafik oturumu kapatmak için terminalde veya seri kabukta
`masaustu kapat` yaz. Alt+F4 yalnız etkin pencereyi kapatır.

### Kısa yardım

USB imajında Dosyalar ile `/diskler/usb0p2/veri` dizinine gir.
`yardim.txt` dosyasını seçip Enter'a bas. Düzenle şu özeti açar.
Ağdan açtıysan dosya `/mnt/agram/KEMGU/YARDIM.TXT` yolundadır.

<!-- kısa yardım -->
- Alt+F1 ile menüyü aç.
- Oklarla seç, Enter ile başlat.
- Alt+Tab ile pencere değiştir.
- Ctrl+S ile belgeyi kaydet.
- Alt+F4 ile pencereyi kapat.
- Super+F1 ile yardımı aç.
- Kabukta yardim yaz.
<!-- yardım sonu -->

### Notlar

İlk notun için [Düzenle sayfasına](kullanici/ilk_gun.md#düzenle) bak.

## Güncelleme

Önce verilerini yedekle. Yayın bilgisini incelemek için bildirim adresi
gerekir. Örneğin `guncelle --denetle https://dalga39.test/kararli`
yalnız kapalı sınama ağında çalışır. Yalnız güvendiğin kaynaktan imzalı aday kullan. Kurulu sistemde
aday boş yuvaya yazılır. Yeniden açılışta seçilen yuvayı ve dosyalarını
kontrol et. Geri dönüş olursa aynı adayı tekrar denemeden günlüğü oku.
[Ayrıntılı kurulum adımları](KEMGU_Kurulum.md#kesinti-imza-ve-geri-dönüş)
imza ve yuva denetimlerini açıklar.

## Sorun giderme

- İstem yoksa seri portu ve seçilen açılış imajını kontrol et.
- Program bulunamıyorsa imajın `/bin` dizinine ve dosya adına bak.
- Komut çalışmıyorsa Türkçe harf yerine komut tablosundaki yazımı kullan.

```oturum
> yardim bilinmeyen
HATA yardim konusu bulunamadi
```

### Dosya komutlarında ortak hatalar

| Durum | Komutlar | Kabuk yanıtı |
|---|---|---|
| Yol verilmedi | `cat`, `sil`, `mkdir`, `rmdir` | `HATA yol gerekli` |
| İki argümandan biri veya ikisi eksik | `cp`, `kopyala`, `mv`, `tasi`, `yaz` | `HATA iki arguman gerekli` |
| /ram içinde aranan dosya veya dizin yok | `cat`, `ls`, `cd`, `sil`, `rmdir`, `du`, `cp`, `kopyala`, `mv`, `tasi` | `HATA bulunamadi` |

Önce kaynak yolunu kontrol et. Kopyalama ve taşıma için hedefi,
`yaz` için metni ikinci argüman olarak ver.

### Donanım raporu

Sorunu bildirirken açılış türünü, son seri satırını ve tekrarlama
adımlarını ekle. Kişisel bilgileri ve anahtarları paylaşma.

### Telemetri başvurusu

[Bağlantı kılavuzunda](KEMGU_Drone_Baglantisi.md) izleme için
`mavlink izle`, köprü seçimi için `mavlink kopru 1 2 --kip psk`,
komut biçimleri için `mavlink komut 512 30` ve `mavlink komut param`
başlıklarına bak.

## Kabuk komut başvurusu

`yardim` komut adlarını listeler. `yardim <komut>` aşağıdaki tablodan
üretilen açıklamayı gösterir.

| Komut | Kabukta gösterilen açıklama |
|---|---|
| `ls` | ls [yol] adları, ls -l [yol] ayrıntıları gösterir. x86 ekranında ls --renk [yol] tür ve izinleri renklendirir. |
| `cd` | cd [yol] çalışma dizinini değiştirir. |
| `pwd` | pwd çalışma dizinini gösterir. |
| `daha` | daha dosya metni sayfalar. Boşluk ileri, b geri, / arama, n sonraki eşleşme, q çıkış. |
| `kelime_avi` | kelime_avi [tohum] harf ızgarasını açar. Oklar gezinir, boşluk iki ucu seçer, Esc çıkar. |
| `tablo` | tablo dosya.csv CSV sütunlarını hizalar. --hesapla formülleri değerlendirir, --kaydet yeni.csv formülleri CSV olarak korur. --sirala N sıralar. --suz N değer satırları süzer, --toplam N sayısal sütunu toplar. --grafik N sütun grafiğini açar. |
| `gzip` | gzip dosya [hedef] sabit Huffman ile yazar. Hedef verilmezse dosya.gz kullanılır. |
| `gzip_ac` | gzip_ac dosya.gz [hedef] sıkıştırmayı açar ve CRC32 değerini doğrular. |
| `arsiv` | arsiv liste ve arsiv ac tar, tar.gz ve ZIP okur. arsiv olustur hedef.tar kaynak... USTAR, hedef.zip ile --sakli veya --deflate ile sabit Huffman ZIP yazar. |
| `zip` | zip [--deflate] &lt;arsiv.zip&gt; &lt;kaynak&gt; ... x86_64 ve ARM64'te dosyaları ZIP arşivine yazar. --deflate sabit Huffman ile sıkıştırır. |
| `unzip` | unzip &lt;arsiv.zip&gt; x86_64 ve ARM64'te saklı veya deflate üyeleri CRC-32 kontrolüyle geçerli dizine çıkarır. |
| `cat` | cat &lt;dosya&gt; içeriği ekrana yazar. |
| `echo` | echo &lt;metin&gt; satırı yazar. |
| `yaz` | yaz &lt;dosya&gt; &lt;metin&gt; yeni dosya oluşturur. FAT32 üzerinde aynı ad varsa HATA var döner. |
| `cp` | cp [-r [--ilerleme]] &lt;kaynak&gt; &lt;hedef&gt; dosyayı veya -r ile dizini kopyalar. |
| `rm` | rm -r &lt;yol&gt; açılış verisi veya /ram altında bir dizini içindekilerle siler. -r zorunludur. Tek dosya için sil kullan. |
| `find` | find [yol] [-name desen] bir ağaçta ada göre arar. -ad, -tip, -tur, -boyut ve -yeni süzgeçlerini de kabul eder. -tip f veya dosya yalnız dosyaları, -tip d veya dizin yalnız dizinleri bulur. |
| `df` | df [yol] toplam, dolu ve boş küme ile küme bayt boyunu gösterir. |
| `du` | du [yol] bir ağacın ayrılmış baytlarını gösterir. |
| `stat` | stat &lt;yol&gt; 9P paylaşımında sekizlik kip, UID, GID, boyut ve üç zaman damgasını gösterir. |
| `dokun` | dokun &lt;unix-saniye&gt; &lt;yol&gt; yazılabilir 9P paylaşımında dosyanın içerik değişikliği zamanını belirtilen saniyeye ayarlar. |
| `mv` | mv &lt;kaynak&gt; &lt;hedef&gt; dosyayı taşır. |
| `sil` | sil &lt;dosya&gt; dosyayı siler. |
| `mkdir` | mkdir &lt;yol&gt; dizin oluşturur. |
| `rmdir` | rmdir &lt;yol&gt; boş dizini kaldırır. |
| `diskler` | diskler aygıtları ve bölümleri listeler. |
| `bagla` | bagla yaz &lt;bölüm&gt; veya bagla --yazilabilir &lt;bölüm&gt; veri bölümünü yazmaya açar. bagla ext2 &lt;bölüm&gt; /mnt/&lt;ad&gt; salt okunur bağlar. ext2-rw x86 ve ARM’da yazar. x86'da bagla fat32 &lt;bölüm&gt; /mnt/&lt;ad&gt; FAT32'yi salt okunur bağlar. x86 ve ARM'da bagla ext3 iç günlüğü oynatıp salt okunur bağlar. ext3-meta, temiz iç JBD günlüğüne kip ve sahiplik değişikliklerini yazar. bagla ext4 ve FAT12/16 için bagla fat x86’da salt okunur bağlar. bagla iso, ISO9660 ve Joliet'i x86'da ATAPI portundan, ARM'da VirtIO bölümünden okur. bagla 9p &lt;etiket&gt; /paylasim x86 UEFI ve ARM virtio-mmio üzerinde paylaşım bağlar. x86 bagla 9p-ayir /paylasim, ARM ayir /paylasim ile ayırır. Konakta yazma açıksa paylaşımda yaz, mv ve sil çalışır. |
| `bag` | bag -s &lt;hedef&gt; &lt;ad&gt; yazılabilir ext2 bölümünde sembolik bağ oluşturur. |
| `okubag` | okubag &lt;ad&gt; ext2 sembolik bağının sakladığı hedefi yazdırır. |
| `izle` | izle &lt;yol&gt; dosyayı veya dizinin doğrudan girişlerini izler. izle -r &lt;dizin&gt; alt dizinleri de izler. izle oku olay kuyruğunu boşaltır, izle durdur izlemeyi bitirir (x86). |
| `konsol` | x86 kabuğunda konsol ara metin ekran geçmişinde arar. ARM'da konsol listele ve konsol sec 1–4 sanal konsolları yönetir. |
| `sync` | sync bekleyen disk yazılarını tamamlar. |
| `saat` | saat yerel saati gösterir. saat esitle [ipv4] NTP ile RTC’yi günceller, saat esitle durum son eşitlemenin durumunu yazar. baslat saat canlı saati açar. |
| `calistir` | Programı veya .ks betiğini çalıştırır. -x betik adımlarını ve satır numaralarını yazar. -e betiği ilk hatada durdurur. |
| `hata_durdur` | İçinde çalıştığı betiğin kalanını ilk hatada durdurur. |
| `zamanla` | zamanla dakika komut bir iş ekler. zamanla listele bekleyenleri gösterir, zamanla iptal numara işi siler. |
| `ayarla` | ayarla AD=deger bir kabuk değişkeni tanımlar. $AD değerini, $? son çıkış kodunu verir. x86 ekranında ISTEM kabuk istemini belirler. |
| `koşul` | koşul -f ve -d dosya türünü sınar. = ve != metin, -eq -ne -lt -le -gt -ge sayısal karşılaştırma yapar. |
| `kosul` | koşul komutunun ASCII yazımı. |
| `dışa` | dışa AD=değer değişkeni alt süreçlerin ortamına ekler. |
| `disa` | dışa komutunun ASCII yazımı. |
| `ortam` | ortam kabuk değişkenlerini AD=deger biçiminde listeler. |
| `masa` | masa kayit ac veya kapat ile seri yönetici oturumunda oynatmayı yönetin. masa tus kod unicode durum degistirici ve masa fare x y dugme ile olay gönderin. |
| `ekran` | ekran kip geçerli çözünürlüğü yazar. QEMU ekranında ekran kip 1024x768 gibi bir değer çözünürlüğü değiştirir; önce masaüstünü kapatın. ekran ozet komutuyla çalışan masaüstünün GOP bölgelerini seri hatta ölçün, ekran ozet liste etkin pencerede içerik yerine sütun başlığını ölçer. ekran ozet için yönetici gerekir. |
| `masaustu` | masaustu ac grafik oturumunu başlatır. Terminalde veya seri kabukta masaustu kapat grafik kabuğa döner. Alt+F1 uygulama menüsünü, tek başına Super masaüstü aramasını açar. Dosyalar ve Düzenle içinde Ctrl+Shift+O son dosyaları listeler. Super+F1 Masaüstü Yardım penceresini, Super+V son 20 pano kaydını açar. PrintScreen tam ekranı, Alt+PrintScreen etkin pencereyi kaydeder. Shift+PrintScreen fareyle alan seçer. PNG dosyaları /ev/Resimler altında oluşur. Son PNG panoya alınır ve Dosyalar içinde Ctrl+V ile yapıştırılır. Hesap makinesi ve Görev yöneticisi menüden açılır. Tanı açıkken Günlükler, ESP açılış kayıtlarını ve UDP durumunu gösterir. Görev çubuğundaki saate tıklayarak aylık takvimi açın. Super+Ok, odaktaki pencereyi yarım ekrana döşer. Yatay ve dikey okları birleştirince pencere çeyreğe yerleşir. Dosyalar içinde USB dizininde F3 diski güvenle çıkarır. Ayarlar'da F5 parlaklığı, F6 boşta ekran süresini değiştirir. |
| `kemgu` | kemgu derle [--ayikla] x.kem aynı dizine x.elf yazar. --ayikla işlev adlarını ekler. Var olan x.elf ve x.ll korunur. kemgu --ornekler dizin örnek kaynakları kurar. Bir kaynakla --token, --parse, --check veya --llvm kullanarak ara sonuçları incele. |
| `baslat` | baslat &lt;ad&gt; [argüman] program arar. Sona & eklenirse arka planda çalışır. baslat masaustu pencereleri, baslat masaustu terminal [1–16] terminal oturumlarını (Alt+Tab ile geçiş, başlığı çift tıklayarak büyütme), baslat masaustu terminal [1–8] --tam-ekran 1280×800 masaüstünü açar, baslat masaustu izleyici sistem grafiğini açar. Dosyayı dizin satırına sürüklemek taşır. Pencerenin sağ alt köşesi boyutlandırır. x86 görev çubuğu saat, ağ ve ACPI güç durumunu gösterir. ARM’da baslat masaustu oturum, RAMFB ve virtio-tablet ile masaüstünü açar. baslat masaustu ayarlar, RAMFB üzerinde Ayarlar panelini açar. |
| `oncelik` | oncelik &lt;1-16&gt; &lt;program&gt; [argüman] zaman dilimi ağırlığını ayarlar (x86). |
| `bekle` | bekle %N işin çıkış kodunu $? içine koyar. x86 kabuğu bekle &lt;pid&gt; biçimini de kabul eder. |
| `zaman` | zaman &lt;komut&gt; geçen süreyi ve komutun beklediği yeni süreç ağaçlarının kullanıcı süresini mikrosaniye olarak yazar (x86). |
| `isler` | isler arka plandaki işlerin numarasını ve durumunu listeler. x86'da süreç yuvası yeniden kullanılsa da son 16 tamamlanan işi gösterir. |
| `on` | on N işi ön plana alır ve çıkış kodunu toplar. Ctrl+Z ön plan işini duraklatır. |
| `arka` | arka N duraklatılan işi arka planda sürdürür. |
| `onplan` | onplan %N işi ön plana alır ve çıkış kodunu toplar. |
| `ps` | ps süreç durumlarını listeler. ps -kaynak CPU süresini, bellek baytını, açık tanıtıcıları ve ağırlığı ekler (x86). |
| `rota` | rota bağlı arayüzleri ve IPv4 yollarını gösterir. rota bak &lt;hedef&gt; o adrese giden yolu seçer. rota ekle &lt;ağ/önek&gt; &lt;geçit&gt; eth0 veya lo yol ekler. rota sil &lt;ağ/önek&gt; eth0 veya lo yolu kaldırır. |
| `seri` | seri crlf ve seri lf konsol satır sonunu seçer. Konsolda Ctrl+U satırı temizler, Ctrl+C iptal eder, Tab tamamlar. seri USB aygıtını gösterir. seri oku veya seri yaz &lt;metin&gt; USB üzerinden, seri dosya &lt;yol&gt; yerleşik seri konsoldan aktarır. |
| `fsck` | fsck [--onar] &lt;bağlama noktası&gt; FAT32 zincirlerini denetler ve istenirse sahipsiz kümeleri boşaltır. ext2 boş blok ve inode sayaçlarını salt okunur denetler. |
| `dayanim` | x86 seri sayacını dayanim <sn> ile başlatın (1–86400 saniye), dayanim dur ile durdurun. dayanim disk iç disk ve USB yazma sayaçlarını, dayanim klavye Türkçe Q tablosunun denetim satırını yazar. |
| `top` | top yaklaşık 100 ms boyunca süreç başına CPU payını ve ayrılmış bellek baytını ölçer. ARM iş başına CPU payı ve çıktı baytı gösterir. |
| `sonlandir` | sonlandir &lt;pid&#124;%N&gt; süreci veya arka plan işini durdurur. |
| `oldur` | oldur -SONLANDIR &lt;pid&gt; kabuk çocuğunu sonlandırır. Diğer sinyaller -DURDUR, -SURDUR ve -KULLANICI1. |
| `sonuc` | sonuc en son toplanan çıkış kodunu gösterir. |
| `temizle` | temizle konsol ekranını siler. |
| `yardim` | yardim &lt;komut&gt; komutun kullanımını gösterir. |
| `kilavuz` | kilavuz konular dizini listeler, kilavuz ara &lt;metin&gt; tam metinde arar, ara --kok &lt;sözcük&gt; yaygın ekleri kırpar, kilavuz konu &lt;ad&gt; seçilen konuyu açar (x86). |
| `kapat` | kapat diskleri eşitler ve sistemi kapatır. x86 açık dosyaları da kapatır. ARM64 için PSCI 0.2 veya 1.0 gerekir. |
| `yeniden_baslat` | yeniden_baslat açık dosyaları kapatır, diskleri eşitler ve x86 sistemi yeniden başlatır. |
| `yenidenbaslat` | yenidenbaslat ve yeniden, yeniden_baslat komutunun önceki yazımlarıdır. |
| `islemci` | islemci: no, APIC, tik, ayrı süreç sayısı, boşta yüzde. |
| `donanim` | donanim rapor --json NVMe, AHCI, HDA ve I219 durumunu gösterir. donanim rapor ayrıntılı aygıt ve firmware bilgilerini listeler, /ev/donanim.txt dosyasına yazar. donanim rapor usb USB veri bölümüne donanim.txt yazar. donanim kaydet &lt;yol&gt; raporu yazar. donanim gonder &lt;ip&gt; &lt;port&gt; kaydı yollar. |
| `gunluk` | gunluk [bilgi&#124;uyari&#124;hata] x86 çekirdek iletilerini belirtilen düzeyden itibaren gösterir. UDP gönderimi için EFI ayarında ag_log_duzey aynı alt sınırı uygular. |
| `log` | log [sayfa] günlük halkasını gösterir. log kaydet &lt;yol&gt; dosyaya yazar. log gonder &lt;ip&gt; &lt;port&gt; bir anlık görüntü yollar. |
| `hassasiyet` | hassasiyet &lt;1..4&gt; fare hızını ayarlar. |
| `ciz` | baslat ciz çizgi, dikdörtgen, daire ve örnek metni çizer. Q ile çıkın. |
| `resim` | resim kucult, kirp, dondur ve aynala görüntüyü .bmp veya .png hedefe yazar. resim kaydet png kaynağı tam boyutlu PNG olarak kaydeder. |
| `goster` | goster &lt;BMP, PNG, GIF veya JPEG&gt; x86_64 üzerinde 24/32 bit BMP, PNG, ilk GIF karesi ve temel JPEG gösterir. BMP oklarla kaydırılır. x86 goster --pencere PNG, GIF ve JPEG için boyutlandırılabilir pencere açar. ARM RAMFB PNG, GIF ilk karesi ve temel JPEG gösterir. Q ile çıkılır. `goster --metin` düz metni, `goster --html` etiketleri ayıklanmış HTML metnini bir pencerede açar. |
| `bul` | bul &lt;yol&gt; -ad, -tip, -tur, -boyut ve -yeni ile girdileri süzer. -tip f veya dosya dosyaları, -tip d veya dizin dizinleri seçer. baslat bul [--sinir sayı] [-i veya -E veya --regex] &lt;desen&gt; [dosya...] eşleşen satırları numaralandırır. |
| `hesapla` | baslat hesapla &lt;ifade&gt; parantez ve işlem önceliğiyle tam sayı hesaplar. |
| `duzenle` | duzenle --satir dosya satır numaralarıyla açar. .kem ve .ks sözdizimi renkleri. Ctrl+L satır numaraları, Esc ve n ile satıra git, Ctrl+F/B ara, Ctrl+I harf duyarlılığı, Ctrl+H tek/tümü/onaylı değiştir, Ctrl+G satır, Ctrl+Z/Y geri al/yinele, Esc u/y ile çoklu adım, Ctrl+Insert satırı kopyala, Ctrl+V yapıştır, Ctrl+O belge aç, Ctrl+T belge değiştir, Ctrl+S kaydet, Ctrl+Q çık. |
| `yilan` | Yılan oyununu x86 ve ARM RAMFB üzerinde açar, rekoru kullanıcı evinde saklar. Enter başlatır, oklar yönü değiştirir, Q veya Esc çıkar. |
| `dosyalar` | baslat dosyalar --pencere [yol] dosya yöneticisini açar. dosyalar: F5 kopyala, F6 taşı, F7 dizin oluştur, Delete sil, Q çık. |
| `bilgi` | bilgi süreyi, boş belleği, süreçleri, diskleri, kesmeleri ve giriş durumunu gösterir. |
| `kopyala` | kopyala &lt;kaynak&gt; &lt;hedef&gt; dosyayı aynı veya farklı bağlama noktasına kopyalar. |
| `kilitle` | x86 kilitle.elf programı kilitle paylasimli&#124;ozel &lt;yol&gt; &lt;ms&gt; ile dosya kilidini alır, verilen süre tutar ve çıkınca bırakır. Çakışmada çıkış kodu 1 olur. |
| `tasi` | tasi &lt;kaynak&gt; &lt;hedef&gt; dosyayı taşır veya adını değiştirir. |
| `kesme` | kesme sina vektör kayıt çakışmasını sınar. |
| `pci` | pci yapılandırma alanını ve BAR eşlemelerini gösterir. |
| `duzen` | duzen tr-q&#124;tr-f&#124;us düzeni seçer. tr, tr-q ile aynıdır. Ctrl+Boşluk düzeni değiştirir. |
| `girdisay` | girdisay 1..20 PS/2 baytlarını sayar. Bu sürede yazılan giriş tüketilir. |
| `ag` | ag adres IPv4 ve IPv6 adreslerini, ag durum kirayı, ag sayac protokol sayaçlarını, ag baglantilar TCP ve UDP uçlarını, ag istatistik arayüz sayaçlarını gösterir. x86 ag phy Intel bağlantı durumunu, hızı ve çift yönlülüğü, RTL8139 için bağlantı durumunu bildirir. ag ntp &lt;ip&gt; saati eşitler. ag dhcp sunucu ve ag dns sunucu yerel ağa hizmet verir. ARM'da ag dhcp istemci kira alır. ag tcp liste x86 ve ARM bağlantı yuvalarını, ag tcp &lt;yuva&gt; Reno pencere ve tekrar değerlerini gösterir. x86 ag tcp nagle ve ag tcp gecikmeli, ac veya kapat ile yeni bağlantıları ayarlar. ag ayarla &lt;adres/önek&gt; &lt;geçit&gt; sabit adres verir. ag arayuzler arayüzleri, ag arp komşu makineleri listeler. ag dns temizle saklanan DNS yanıtını siler. Öteki alt komutlar KEMGU_OS_Ag.md sayfasındadır. |
| `ping` | ping &lt;adres&gt; [adet [aralik_ms [zaman_asimi_ms]]] ICMP yanıtlarını ve RTT değerlerini ölçer. |
| `cozumle6` | cozumle6 &lt;ad&gt; &lt;DNS-IPv6&gt; bağlantı-yerel DNS eşinden AAAA kaydı okur. |
| `cozumle` | cozumle &lt;ad&gt; IPv4 adresini çözer ve yanıtı TTL süresince saklar. ag dns tcp &lt;IPv4&gt; çözümleyiciyi seçer, ag dns tcp kapat DHCP çözümleyicisine döner. cozumle --aaaa &lt;ad&gt; ve cozumle --ters &lt;IP&gt; seçilen TCP çözümleyicisinden AAAA ve PTR kaydı alır. |
| `nc` | nc &lt;adres&gt; &lt;port&gt; akışı standart girdiye ve çıktıya bağlar. nc -d &lt;port&gt; dinler. -u UDP seçer, -z milisaniye beklemeyi sınırlar. |
| `indir` | Masaüstünün kullandığı --sayfa, --okuyucu, --okuyucu-etiket ve --okuyucu-post kipleri sayfa verisi döndürür. --bildirim boyutu sınırlar. indir [--ilerleme] [--devam] [-k] &lt;url&gt; &lt;dosya&gt; HTTP gövdesini dosyaya yazar. x86_64 ve ARM64 HTTPS ile sertifika doğrulaması yapar. x86_64 aynı kökende kalıcı bağlantı kullanır. -k sertifika doğrulamasını kapatır ve uyarı verir. |
| `sunucu` | sunucu http &lt;dizin&gt; 8080 portunu, sunucu &lt;port&gt; &lt;dizin&gt; seçilen portu kullanır. HTTP/1.1 bağlantısı sonraki isteğe açık kalabilir. HTTP PUT üst sınırı 256 KiB. --cgi &lt;dizin&gt; kısıtlı betik uçlarını açar. Ctrl+C ile kapanır. |
| `guven` | guven ekle &lt;ca.pem&gt; kullanıcı güven deposuna CA sertifikası ekler. guven listele güvenilen CA kayıtlarının SHA-256 parmak izlerini yazar. |
| `tls` | tls dene &lt;ana_makine[:port]&gt; Doğrulanmış TLS sürümünü, şifre takımını, ALPN'yi ve sunucunun sunduğu sertifikaların ayrıntılarını gösterir. |
| `tftp` | tftp al &lt;ip&gt; &lt;uzak&gt; &lt;yerel&gt; indirir. tftp gonder &lt;ip&gt; &lt;yerel&gt; &lt;uzak&gt; gönderir. |
| `paket` | paket guncelle &lt;url veya dizin&gt; depoyu okur. liste, bilgi, kur ve kaldir paketleri yönetir. |
| `aktar` | aktar al &lt;URL&gt; &lt;dosya&gt; indirir. aktar ver &lt;port&gt; &lt;dizin&gt; HTTP sunar. |
| `takma` | takma ad=komut bir komut kısaltması tanımlar. $1–$9 argümanlara, $# argüman sayısına açılır. Argümansız çağrı kısaltmaları listeler. |
| `klavye` | klavye tr-q&#124;tr-f&#124;us düzeni seçer. tr, tr-q ile aynıdır. Kurulu masaüstünde Ctrl+Alt+Boşluk düzeni değiştirir. |
| `profil` | profil baslat örneklemeyi açar. profil durdur ve profil oku örnekleri raporlar. |
| `geçmiş` | geçmiş veya gecmis komut geçmişini listeler. geçmiş ara metin eşleşen kayıtları gösterir. !n baştan, !-n sondan n. komutu yürütür. |
| `islev` | islev ad { ile işlevi tanımlayın. Ayrı satırdaki } gövdeyi kapatır. |
| `durum` | durum $x { a&#124;b) komut; *) komut; } ilk eşleşen kolu çalıştırır. |
| `eşleş` | durum komutunun diğer yazımı. |
| `oku` | oku AD klavyeden veya oku AD &lt; dosya ilk satırı okuyup AD değişkenine yazar. iken oku AD { komut } &lt; dosya satırları döngüde işler. |
| `kaynak` | kaynak betik.ks [argüman...] betiği geçerli ortamda çalıştırır ve işlevlerini kabuğa yükler. |
| `yerel` | yerel AD=deger bir işlevin yerel kabuk değişkenini atar. |
| `notlar` | notlar ekle &lt;başlık&gt; &lt;etiket&gt; &lt;metin&gt; bir not kaydeder. notlar listele [--markdown] [etiket] süzer ve isteğe bağlı olarak Markdown biçimlerini gösterir. notlar ara &lt;metin&gt; başlık, etiket ve içerikte arar. Uzun sorgularda .notlar.idx dizinini kullanır. |
| `hesap` | hesap &lt;ifade&gt; üç basamaklı sabit noktalı ondalık hesaplar. hesap --kayan &lt;ifade&gt; dokuz anlamlı basamaklı kayan nokta kullanır. |
| `kedi` | kedi [dosya] dosyayı veya standart girdiyi standart çıktıya kopyalar. |
| `say` | say [-lwc] [dosya] satır, kelime ve bayt sayılarını gösterir. |
| `ping6` | ping6 &lt;IPv6-adresi&gt; bağlantı-yerel eşi sınar. |
| `mavlink` | mavlink kopru 1 2 --kip psk veya otp ile ARM yardımcı bilgisayarını başlatır. Uçuş ve telsiz için farklı UART seçin. x86 üzerinde mavlink izle, mavlink komut 512 30 veya mavlink komut param kullanın. 512 için geçerli ileti numaraları 0, 1, 24, 30, 33 ve 147'dir. Hedef için --hedef 2 42 eklenebilir. mavlink izle --ham ham veriyi gösterir. mavlink izle --kaydet ayrı OTP defteriyle ucus.kgl yazar. |
| `gizli` | gizli kok /ram/gizli geçici diski, gizli kok usb varsayılanı seçer. gizli rastgele rapor ile güçlü kaynağı denetler. x86 üzerinde RDSEED veya RDRAND, ARM üzerinde RNDR veya virtio-rng kullanılır. Kaynak yoksa anahtar üretilmez. x86 üzerinde gizli defter uret &lt;MiB&gt; yeni USB veri dizininde /gizli/A.kgd ve B.kgd oluşturur. 1..63 MiB iki yön toplamıdır. Eksik çifti kullanmayın. gizli guven ekle &lt;ad&gt; &lt;pk-dosya&gt; tek eş kaydını değiştirir ve SHA-256 izini gösterir. gizli --kip hibrit a, gizli sec otp a veya gizli sec psk b ile kip ve taraf seçin. gizli dinle &lt;port&gt;, gizli gonder &lt;ip&gt; &lt;port&gt; &lt;metin&gt;, gizli dosya &lt;ip&gt; &lt;port&gt; &lt;yol&gt; ve gizli durum desteklenir. PSK ile tek sorgu için gizli kabuk dinle &lt;port&gt; durum ve gizli kabuk &lt;ip&gt; &lt;port&gt; durum kullanılır. |
| `ses` | ses cal &lt;wav&gt; ve ses ton &lt;hz&gt; &lt;ms&gt; HDA çıkışına çalar. ses dur seri konsoldan durdurur. ses seviye 0..100 düzeyi seçer. ses rapor her HDA kodeğinin adresini, yanıt durumunu, varsa satıcı ve ürün kimliğini ve seçilen çıkışı gösterir. ses dene AC97 veya HDA aygıtında 1 kHz sınama tonu çalar. ses kaydet &lt;dosya.wav&gt; &lt;100..2000 ms&gt; HDA girişini WAV olarak kaydeder. |
| `cal` | cal &lt;dosya.wav&gt; [0..100] bir PCM WAV dosyasını çalar. |
| `ton` | ton frekans süre, frekansı Hz, süreyi milisaniye olarak alır ve x86 AC97/HDA veya ARM virtio-sound çıkışında çalar. |
| `wc` | wc [-l veya -w veya -c] satır, kelime veya bayt sayar. |
| `head` | head [-n sayı] girdinin başındaki satırları gösterir. |
| `tail` | tail [-n sayı] girdinin sonundaki satırları gösterir. |
| `bas` | bas [-n sayı] [dosya] girdinin başındaki satırları gösterir. |
| `son` | son [-n sayı] [dosya] girdinin sonundaki satırları gösterir. |
| `kes` | kes [-d ayırıcı] -f alanlar [dosya] belirtilen alanları yazar. |
| `cevir` | cevir kaynak hedef standart girdideki baytları iki küme arasında eşler. |
| `sort` | sort (sirala) [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir. |
| `sirala` | sirala [-nru] [-k ilk[,son]] [-t ayıraç] [dosya] satırları sıralar. -u eşit anahtarları tekilleştirir. |
| `uniq` | uniq (tekil) [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir. |
| `tekil` | tekil [-cd] [dosya] bitişik yinelenen satırları birleştirir. -d yalnız tekrarları gösterir. |
| `tee` | tee [-a] [dosya...] standart girdiyi dosyalara ve standart çıktıya yazar. |
| `herbiri` | herbiri [-n adet] komut [argüman...] girdiyi gruplar halinde komutun argümanlarına aktarır. |
| `degistir` | degistir ifade veya degistir -f ifade_dosyasi [dosya] düzenli ifadeyle satır içi değiştirme yapar. Yedekte yakalama grubu numaralarını açar. |
| `alanla` | alanla [-F ayırıcı] -f ifade_dosyasi [dosya] bir alanı yazdırır veya sütunu toplar. |
| `iz` | iz [-c] komut [argüman...] x86_64 ön plan programının biten sistem çağrılarını, argümanlarını ve dönüş değerlerini yazar. |
| `grep` | grep [-niv] &lt;desen&gt; düzenli ifadeyle eşleşen satırları gösterir. |
| `diff` | diff [-u] [-r] &lt;ilk&gt; &lt;ikinci&gt; iki dosyadaki satır farklarını gösterir. |
| `fark` | fark [-u] [-r] &lt;ilk&gt; &lt;ikinci&gt; birleşik farkı, -r ile alt dizinleri gösterir. |
| `ara` | ara [-niv] &lt;desen&gt; [dosya] eşleşen satırları gösterir. |
| `teshis` | teshis kabuk ve aygıt tanı bilgilerini işler. |
| `merhaba` | merhaba uygulaması ELF yürütme örneğidir. |
| `sohbet` | sohbet gonder/dinle &lt;yerel port&gt; &lt;eş IPv4&gt; &lt;eş port&gt; &lt;metin&gt; UDP ile bir mesaj çifti aktarır. |
| `dön` | dön N işlevi bitirir ve $? durumunu N olarak ayarlar. |
| `don` | dön komutunun ASCII yazımı. |
| `tuzak` | tuzak INT komut Ctrl+C işleyicisini, tuzak CIKIS komut kapanış işleyicisini kurar. - işleyiciyi kaldırır. |
| `ozet` | ozet sha256 veya ozet md5 dosya özetini gösterir. |
| `giris` | giris &lt;ad&gt; parolayı gizli istemde okuyup x86 veya ARM oturumu açar. |
| `parola` | Açık oturumun parolasını değiştirir. Eski parola ve yeni parolanın tekrarı gerekir. |
| `sifreli` | sifreli ac &lt;bölüm&gt; bir KEMGU şifreli bölümünü gizli parola ile açar. |
| `bildir` | bildir metin komutu, kabuk betiğinden aynı kullanıcının masaüstüne en çok 96 UTF-8 bayt gönderir. |
| `cikis` | Açık oturumu kilitler ve kabuk geçmişini, ortamını ve panosunu temizler. |
| `kimlik` | Geçerli hesap adı ile uid ve gid değerlerini gösterir. |
| `sahiplik` | sahiplik &lt;uid:gid&gt; &lt;yol&gt; yazılabilir ext2 dosyasının sahibini ve grubunu değiştirir. |
| `kip` | kip &lt;000-777&gt; &lt;yol&gt; yazılabilir ext2, ext3-meta veya 9P yolunun sekizlik erişim kipini değiştirir. |
| `yonetici` | Grup 0 üyeleri için tek yerleşik komutu yükseltir ve /sistem/yonetici.log dosyasına kaydeder. Kabul ettiği komutlar: bagla, bicimle, bolumle, cat, ext2_buyut, fsck, kimlik, kip, kullanici, sahiplik ve sync. |
| `ayna` | ayna kur iki PCI VirtIO diskinde ayna kurar. ayna durum etkin üyeleri ve arka plan ilerlemesini gösterir. Üye numarası 0 veya 1 olur. ayna ayir numara üyeyi aynadan çıkarır. ayna esitle numara üyeyi günceller, sona arka eklenirse bunu arka planda yapar. ayna oku sektör o sektördeki metni yazar. ayna yaz sektör metin sektörün eski içeriğini siler, yalnız deneme diskinde kullanın. |
| `bicimle` | bicimle fat32 veya ext2, bağlı olmayan veri bölümüne yeni dosya sistemi yazar. 4 KiB bloklu ext2 üst sınırı 128 MiB'dır. baslat bicimle --ham kabuğun biçimlendirme girdisini işler. bicimle --metin &lt;biçim&gt; [değer...] metin ve sayıları biçimler. |
| `bolum` | bolum durum doğrulanmış KEMGU bölümünün yolunu, GUID değerini, boş ve dolu küme sayılarını gösterir. İç disklerde yalnız bu bölümün veri alanına yazılır. Kabul ve ret sayaçları tüm iç diskler içindir. Son boşaltma başarılı olduğunda o andaki kabul sayısını, hata durumunda -1 gösterir. |
| `bolumle` | bolumle listele &lt;aygıt&gt; GPT kopyalarını doğrular. bolumle olustur &lt;aygıt&gt; &lt;ilk LBA&gt; &lt;sektör&gt; çiftleriyle yeni GPT yazar. bolumle buyut &lt;aygıt&gt; &lt;no&gt; &lt;sektör&gt; bağlı olmayan veri bölümünün toplam uzunluğunu artırır. |
| `sistem` | sistem durum çalışma süresini, boş ve kullanılan 4 KiB sayfaları, komut sınırlarında görülen tepeyi, süreç, dosya tanıtıcısı, soket, ağ ve son çökme bilgilerini gösterir. sistem saat ilk örnekten beri TSC, HPET ve RTC sürelerini ve RTC’ye göre önerilen düzeltmeyi ms olarak verir. Saati değiştirmez. |
| `cokme` | cokme rapor tanı ESP’sinde saklanan son panik nedenini, yazmaçları ve günlük sonunu yöneticiye gösterir. |
| `kur` | kur dogrula kurulu EFI, ayar ve çekirdek imzalarını denetler. kur --liste iç disk adlarını ve 512 baytlık sektör sayılarını gösterir. Boş diskte --onayla seçeneği sondaki onayın yerine geçer. kur [--sifreli] &lt;nvmeN veya sataN&gt; --evet USB veya ağ kurulum ortamından iç diske kurar. --sil mevcut bölümleri kaldırmadan önce SIL ve diskin adını girmenizi ister. --sifreli veri bölümü için parola ister. kur ortak &lt;nvmeN veya sataN&gt; ONAY başka sistemin bulunduğu diskteki boş alana yalnız KEMGU veri bölümü ekler, açılış dosyası kurmaz. Bu işlem diskin bölüm tablosunu değiştirir, önce yedek alın. |
| `yedekle` | yedekle [--deflate] [--artimli USB-taban.zip] USB-yeni.zip [/ev/dizin ...] ile yedekler. --deflate sıkıştırma oranını ve süreyi bildirir. |
| `yedek_liste` | yedek_liste USB-yedek.zip arşivin CRC'sini denetler ve üyeleri gösterir. |
| `yedek_zamanla` | yedek_zamanla gunluk veya haftalik USB-dizini YYYY-AA-GG SS:DD:SN ya da iptal. |
| `geri_yukle` | geri_yukle [--degistir] USB-yedek.zip [/ev/dosya ...] seçilen veya tüm arşiv üyelerini yazar. |
| `ayarlar` | ayarlar [pencere veya yaz anahtar=deger ...] kurulum ayarlarını listeler ve geçerli değişiklikleri hemen uygular. ayarlar denetle &lt;dosya&gt; bir .cfg ayar dosyasının veya .dat oturum kaydının geçerli olduğunu sınar, hiçbir şeyi değiştirmez. |
| `guncelle` | guncelle http://ana_makine/paket imzalı ESP paketini boş yuvaya yazar. HTTPS de kullanılabilir. Ham disk bölümlü kurulumlar HTTPS kullanır. guncelle --denetle https://ana_makine/bildirim kanal ve sürüm bilgisini gösterir. |
| `ext2_buyut` | ext2_buyut &lt;aygıt&gt; &lt;no&gt; bağlı olmayan temiz ext2'yi mevcut grup sınırı içinde bölüm boyutuna büyütür. |
| `kullanici` | kullanici ekle &lt;ad&gt; &lt;uid&gt; &lt;gid&gt; &lt;ev&gt;, kullanici sil &lt;ad&gt; ve kullanici listele. kullanici yonetici &lt;ad&gt; 1 hesabı yönetici yapar, 0 bu yetkiyi alır. Parola ayrı bir istemde yazılır. |
| `base64` | base64 kodla veya base64 coz bir dosyayı Base64 ile dönüştürür. çöz yazımı da geçerlidir. |
| `takvim` | takvim [ay yıl] bir ayı gösterir. takvim etkinlik ekle YYYY-AA-GG SS:DD:SN &lt;başlık&gt; hatırlatma kurar. takvim etkinlik listele bekleyenleri gösterir. |
| `tarih` | tarih -I ISO tarih, tarih +biçim özel tarih gösterir. |
| `ssh` | ssh --yardim kullanımı gösterir. --dogrula kimlik doğrulamasıyla yetinir. ssh [-i özel_anahtar] [-e AD=değer] kullanici@ana_makine[:port] [komut] SSH oturumu açar. ssh kopyala [-i özel_anahtar] al veya gonder ile SFTP üzerinden tek dosya aktarır. --yeniden kopan etkileşimli oturumu bir kez yeniden açar. -L yerel_port:uzak_ad:uzak_port tek TCP bağlantısını döngü arayüzünden yönlendirir. |
| `ssh-anahtar` | ssh-anahtar --yardim kullanımı gösterir. ssh-anahtar uret [dosya] parolasız Ed25519 anahtarı ve .pub dosyasını oluşturur. |
