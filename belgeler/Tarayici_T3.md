# Okuyucu T3

## Sınırlar

| Sabit | Sınır | Birim |
|---|---:|---|
| DIS_ADET | 3 | Sayfa başına stil isteği |
| DIS_BAYT | 768 | Tüm harici stil gövdeleri, bayt |
| FORM_ADET | 24 | Sayfa başına alan |
| FORM_YAZI | 128 | Alana yazılabilecek kod noktası |
| FORM_SECENEK | 16 | Liste başına seçenek |
| FORM_BAYT | 1024 | Kodlanmış form baytı |
| RESIM_ADET | 3 | Sayfa başına resim isteği |
| RESIM_BAYT | 16384 | Toplam resim gövdesi, bayt |
| RESIM_PIKSEL | 16384 | Açılmış resim başına piksel |
| RESIM_KENAR | 536 | Çizilen kenar, piksel |
| CEREZ_ADET | 8 | Pencere başına çerez |
| CEREZ_KONAK | 4 | Konak başına çerez |
| CEREZ_BAYT | 192 | Set-Cookie değerinin bayt sayısı |
| ARAMA_BAYT | 256 | Arama metni baytı |
| BANT | 64 | Çizim dizininde bant yüksekliği |

## Kullanım

Masaüstünde **Okuyucu** uygulamasını açın. Ctrl+L ile adres girin.
Bağlantıya tıklayın veya Alt+Sol ve Alt+Sağ ile geçmişte gezinin.
Sayfanın içindeki `#id` bağlantısı aynı belgeye gidiyorsa yeniden istek
göndermeden ilk eşleşen öğeye kaydırır. Yeni bir belgenin adresindeki
parça ilk çizimde uygulanır. Parça sunucuya gönderilmez.

Ctrl+F ile sözcük arayın. Aynı aramayı yinelemek bir sonraki eşleşmeye
gider ve sayfanın sonundan başa döner. Sarı zemin eşleşen harfleri
gösterir. Türkçe küçük harfe dönüştürmede İ → i, I → ı kullanılır.
Örneğin `izmir`, `İzmir` ile eşleşir. `ızmir` ile eşleşmez. Ç, Ğ, Ö, Ş, Ü
ve temel Latin büyük harfleri de küçük biçimleriyle eşleşir.
Arama görünür yerleşim metnini kullanır. Ayrı sözcükler arasındaki
yatay aralık bir boşluk sayılır. Tüm Unicode eşdeğerlikleri desteklenmez.

![İzmir araması](../docs/drivers/dalga56_ekranlar/24_gezin.png)

## Verinin izlediği yol

1. `masaustu.kem` seçilen adres için `indir` sürecini başlatır. Okuyucu
   ile indir arasındaki özel boru protokolünde ilk satır son URL'dir.
   Ardından her kayıtta ikişer baytlık büyük uçlu iki sayı ve belirtilen
   uzunlukta gövde gelir. İlk kayıtta tanı sayısı ve HTML uzunluğu var.
   Diğerlerinde ilk sayı DOM indisi, resim için üst bit de 1.
   65535 bir Set-Cookie kaydıdır. Eksik kayıt okuma sınırını geçmez.
2. [T1](Tarayici_T1.md) ayrıştırıcısı her style gövdesini ayrı toplar.
   Yarım yorum bir sonraki gövdeye geçmez. [T2](Tarayici_T2.md)
   yerleşimi artık dört katman kullanır. Önce okuyucu varsayılanları,
   sonra harici stiller, ardından belge sırasındaki style gövdeleri ve
   son olarak style özniteliği gelir. Desteklenen bir bildirimin
   sonundaki `!important` katmandan önceliklidir. Aynı önem ve katmanda
   özgüllük, sonra kaynak sırası belirleyicidir. Geçersiz değerler
   önceki geçerli değeri silmez. @media ve @import yürütülmez.
   Ayrıştırıcı, yorum ve dizgiler dışındaki @ işaretlerini sayar.
3. İndir, stil ve resim adreslerini ilk base öğesine göre çözer. İstek
   için şema, konak ve etkin port son belge adresiyle eşleşmelidir.
   HTTPS'ten HTTP'ye inilemez. Ekler yönlendirme izlemez. CSS için
   text/css, resimler için image/bmp veya image/png gerekir. Eklerde
   içerik sıkıştırması yoktur. Soket okuma sınırı mevcut 10 saniyedir.
   Başarısız ek, tanı sayacını artırır. Diğer ekler ve belge gösterilir.
4. BMP ve PNG için mevcut çözücüler kullanılır. PNG başlığında piksel
   sınırı açmadan önce denetlenir. Saydamlık mevcut PNG yordamıyla
   siyah üzerine uygulanır. width ve height pozitif ondalık pikseldir,
   verilmemiş boyutta kaynağın ölçüsü kullanılır. Hedefteki (x,y)
   için kaynak koordinatı her eksende konum × kaynak boyutu / hedef
   boyutu işlemiyle aşağı yuvarlanır. İndirilemeyen, çözülemeyen ya da
   kutuya sığmayan resmin alt metni çizilir.

![Harici stil ve satır içi renk](../docs/drivers/dalga56_ekranlar/20_stil.png)
![PNG, BMP ve alternatif metin](../docs/drivers/dalga56_ekranlar/23_resim.png)

## Formlar ve gizlilik

Etikete veya alana tıklayın. Tab ve Shift+Tab odak sırasını izler.
Metin ve parolada Sol, Sağ, Home, End, Backspace ve Delete kod
noktaları üzerinde çalışır. Boşluk işaret kutusunu veya radyo
düğmesini seçer. Tek seçimli listede Yukarı ve Aşağı çalışır.
Düğmeye tıklamak veya Enter göndermeyi başlatır. Çok satırlı
metin alanında Enter yeni satır ekler. Esc odağı bırakır.

GET sorguyu değiştirir. POST, application/x-www-form-urlencoded
gövdesini kullanır. İsimler ve değerler UTF-8 baytlarıyla kodlanır.
Boşluk +, artı %2B olur. Satır sonları CRLF olur. İşaretlenmemiş
kutular, adı olmayan alanlar ve etkin olmayan düğmeler gönderilmez.
Gizli alanlar gönderilir. Desteklenen sınırı aşan formlar kısmi
gönderilmez. Geçmiş yalnız adresleri tutar. Geri veya ileri gitmek
belgeyi GET ile yeniden yükler, düzenlemeleri geri getirmez.

HTTPS sayfasından HTTP hedefine gönderim için kullanıcı açıkça
Enter ile onay verir. Esc iptal eder. Parola alanlı form yalnız HTTPS
ve POST ile gönderilebilir. GET yasağı parolanın URL, geçmiş ve yer
imi dosyalarına girmesini engeller. DOM dökümü ve çizim parolayı
maskeler. Gövde komut satırına eklenmez, istemciye boruyla iletilir.
307 ve 308 durumunda POST gövdesi yeniden gönderilmez.

![GET ve POST düğmeleri](../docs/drivers/dalga56_ekranlar/21_gonder.png)
![Maskeli alan](../docs/drivers/dalga56_ekranlar/22_alan.png)

## Oturum

Çerezler pencerenin belleğindedir. Pencere kapanınca oturum biter.
Konak adı tam eşleşir. Domain niteliği reddedilir. Path yol bileşeni
sınırına uyar. Max-Age, Expires değerinden önceliklidir. Sıfır veya
negatif ömür kaydı siler. Secure yalnız HTTPS ile alınır ve verilir.
HttpOnly kaydedilir. Betik ve çerez okuyan kullanıcı arabirimi yoktur.
SameSite varsayılanı Lax'tır. Açıkça farklı bir ilke isteyen kayıtlar
reddedilir. Üst düzey GET ve aynı kökene POST çerez taşıyabilir.
Alt kaynaklar, başka kökene POST ve yönlendirmeyi izleyen istekler
çerez almaz. Set-Cookie yalnız doğrudan alınmış başarılı sayfada
işlenir. Kota dolduğunda yeni çerez reddedilir.

## Bilinen eksikler

Tam HTML, CSS ve tarayıcı oturumu standardı uygulanmaz. JavaScript,
dosya yükleme, çoklu seçim, istemci tarafı form doğrulaması ve kalıcı
çerezler yoktur. Girdiler küçük belgeler için tasarlanmıştır.
Okuyucuya özgü sınırlar yukarıda, ortak sınırlar T1 ve T2
belgelerinde bulunur. Büyük resimler ve geniş stil sayfaları için
tanı veya alternatif metin beklenir.

## Doğrulama

Depo kökünde `make -f tests/drivers/Makefile.drivers test-dalga61`
çalıştırın. İki derleyicinin test çıktılarını, QEMU yerel sunucu ve
ekran senaryolarını, sıfır tavanı, belge ve örnekleri doğrular.
PNG ekran görüntüleri yalnız belgedir. Beklentiler mevcut PSF ve
Python kullanılarak yeniden oluşturulur. Yük altında aynı aileleri
sınamak için Spark'ta `python3 -B tests/qemu/dalga61_yuk.py`
kullanın. Tam takım için yerel komut aşağıdadır.

```sh
make -k -j10 --output-sync=target test_tumu_olcum
```

Çıkış kodunu ve zaman raporunu denetleyin. Kaydettiğiniz günlükleri
`python3 -B tests/drivers/tarayici/teslim.py ilk.log ikinci.log`
ile ayrıca sınayın. Bu denetim köprü sonuçlarını kendi başlıkları
arasında sayar. Başka kapılardaki tekrarlı doğrulamalar bu sayıya
eklenmez.

## Yazı

Okuyucu depodaki 8×16 PSF gliflerini kullanır. Kalın yazıda bir
piksel sağa ikinci iz çizilir. İtalik ve eğik yazıda her altı satırda
bir piksel daha sağa kaydırma uygulanır. İki etki birlikte çalışır
ve glifler komşu hücreye taşmaz. Orantılı yazı tipi yoktur.

![Kalın ve italik örnekleri](../docs/drivers/dalga56_ekranlar/25_yazi.png)

## Geniş sayfa

Okuyucu, sabit genişlik ve pre veya nowrap metni için yerleşimi
en çok 4096 piksele genişletir. Pencere genişliği değişmez.
Sol ve Sağ 32 piksel kaydırır. Bir form alanında önce Esc ile
odağı bırakın. Tıklama, çizim ve arama aynı yatay konumu kullanır.

Plan, her 64 piksellik dikey bant için ilk ve son glif indislerini
saklar. Bu sayede çizim yalnız görünümle kesişen bantların glif
aralığını dolaşır. Tablo hücreleri belge sırasındadır. Aralığa
düşen görünmez glifler ayrıca elenir. Zemin listesi hâlâ baştan
sona taranır.

![Yatay kaydırma](../docs/drivers/dalga56_ekranlar/26_genis.png)

## Yer imleri

Ctrl+D geçerli adresi ekler. Ctrl+B listeyi açar. Yukarı ve Aşağı
ile seçip Enter ile adresi açın. Okuyucu ve metin tarayıcısı aynı
`/ev/.web/yer-imleri.txt` dosyasını kullanır. Listede en çok 16 adres
tutulur. Aynı adres yeniden eklenmez. Denetim karakteri, geçersiz
adres veya kapasiteyi aşan kayıt varsa okuma hata verir ve ekleme
dosyayı değiştirmez.

![Yer imi listesi](../docs/drivers/dalga56_ekranlar/27_yer.png)
