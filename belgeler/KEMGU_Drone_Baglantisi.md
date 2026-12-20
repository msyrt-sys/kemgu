# KEMGU drone bağlantısı

Bu deney iki QEMU konuğunda telemetri taşır ve sınırlı okuma isteklerini
doğrular. Uçuş denetleyicisi Python sürecidir. KEMGU uçuş kontrolüne,
motorlara ve uçuş denetleyicisinin bağlantı kaybı kararına müdahale etmez.
Fiziksel uçuş için doğrulanmamıştır.

## Bağlantı ve çalışma sırası

```text
x86_64 KEMGU             ARM64 KEMGU                       Python
yer istasyonu             yardımcı bilgisayar               uçuş benzeticisi
COM2  <-- COBS + KG1 -->  UART2    UART1  <-- MAVLink 2 --> seri soket
COM1 kabuk                PL011 kabuk
```

1. Depo kökünde `make -f tests/drivers/Makefile.drivers test-dalga69`
   çalıştırın. Testler geçici FAT imajları, UNIX soketleri ve rastgele
   test anahtarları kullanır. Dış ağ veya fiziksel disk gerekmez.
2. Kendi QEMU deneyinizde ARM `virt,gic-version=2,highmem=off` ve
   `-device pci-serial-2x,addr=3,chardev1=fc,chardev2=rf` kullanın.
   İki seri arka ucu ve sistem diski örneği
   `tests/drivers/mavlink/kahin.py` içindedir. x86_64 üzerinde ilk
   seri aygıt kabuk, ikinci aygıt telsizdir. Bağlantılar 57600 bit/sn,
   8N1 kullanır. QEMU soketi fiziksel hat hızını garanti etmez.
3. İki kabukta kök kullanıcıyla çalışın. x86 tarafında önce
   `bagla --yazilabilir usb0p2` çalıştırın. ARM tarafında
   `mavlink kopru 1 2 --kip psk` yazın. İlk sayı uçuş, ikinci sayı
   telsiz portudur. `MAV UART HAZIR` yazısı aygıtın hazır olduğunu
   gösterir. Karşılıklı doğrulama için `GIZLI_HAT BAGLI` beklenir.
4. x86'da `mavlink izle` on saniye dinler. `mavlink izle --ham`
   her kaydın açık baytlarını da konsola yazar. Bu seçenek yalnız
   gizli veri içermeyen deneyler içindir. Tutum sırasıyla yatış,
   yunuslama ve sapma (mrad), konum enlem ve boylam (derece × 10⁷),
   yükseklik mm, batarya yüzde olarak gösterilir. Son iki sayı
   sistem ve bileşen kimliğidir. Durum metninde kontrol karakterleri
   soru işareti olur.
5. Her yer komutundan önce köprüyü yeniden başlatın.
   `mavlink komut 512 30` ATTITUDE ister. İzinli diğer mesaj numaraları
   0, 1, 24, 33 ve 147'dir. `mavlink komut param` parametre listesini
   ister, ilk PARAM_VALUE ile sona erer. COMMAND_ACK satırında komut
   ve sonuç kodu vardır. Yanıt gelmesi tek başına başarı anlamına gelmez.
   OTP için köprüde `--kip otp` seçin ve yer komutuna da aynı seçeneği
   ekleyin. Kayıp isteği otomatik yeniden gönderme yoktur.

### Birden çok araç ve bileşen

Yer istasyonunda `mavlink komut 512 30 --hedef 2 42` araç 2,
bileşen 42 için tutum ister. `--hedef` parametre okuma için de
geçerlidir. `--kip` en sonda olmalıdır. Varsayılan hedef 1/1'dir.
Köprü aynı uçuş hattından geçerli telemetri gönderen en çok 15
ek araç/bileşen çiftini oturum süresince öğrenir. Hedefin önce
telemetri göndermesi gerekir. Araç 255 yer istasyonuna ayrılmıştır.
Yayın adresi kullanılmaz. Başka bir bileşenin yanıtı isteği bitirmez.

### Şifreli telemetri kaydı

`mavlink izle --kaydet` için telsizden bağımsız, yeni bir defter çifti
hazırlayın. A kopyasını x86 veri bölümünde `/gizli/log.kgd` adıyla
saklayın. B kopyasını kayıt okuyacak kişiye güvenli yoldan verin.
Kayıt için her seferinde ayrı defter gerekir. Telsiz kipini seçmek
için gerekirse sona `--kip otp` ekleyin. Özet konsolda görülebilir.

En çok 60 KiB açık veri bellekte birikir. Dinleme sonunda
`/gizli/ucus.kgl` dosyasına yalnız şifreli KG1 kayıtları yazılır.
Önceki dosya değiştirilmez. Kopma veya kesinti halinde tam günlük
garantisi yoktur. Kayıtların 40 baytlık başlığı ve etiketi doğrulanmalı,
sıraları sıfırdan başlayıp eksiksiz ilerlemelidir. Açılan parçaların
birleşimi MLOG, küçük uçlu iki 32 bit sayı (12 bayt başlık dahil toplam
boy, paket sayısı) ve özgün MAVLink çerçeveleridir. Boy ve adet
uyuşmadan kayıt tam sayılmaz. Kimlik, sıra, şifreli içerik ve defter
tüketimi konakta bağımsız olarak yeniden hesaplanır.

## Deney öncesi hazırlık ve defter yükleme

- Her iki test imajının veri bölümünde `/gizli/mav.key` aynı **32
  bağımsız rastgele baytı** içermelidir. İmza anahtarı ile telsiz
  anahtarını ayrı tutun. Uçuş denetleyicisi de imzalı istekleri
  doğrulayacak şekilde aynı imza anahtarına ve doğru UTC saatine
  ihtiyaç duyar. Konsola anahtar yazmayın.
- PSK için `/gizli/hat.psk` iki tarafta aynı 16 bayt kimlik ve 32
  rastgele bayttır. İki uçta da güçlü rastgelelik kaynağı gerekir.
  `gizli rastgele rapor` ile kontrol edin. Deneyde QEMU CPU modeli max.
- OTP için yeni ve boş bir hedefe örneğin
  `python3 tools/gizli/defter_uret.py build/ucus69 4` ile bir çift üretin.
  Kimliği doğrulanmış çevrimdışı bir kanalla yer istasyonuna yalnız
  `/gizli/A.kgd`, yardımcı bilgisayara yalnız `/gizli/B.kgd` yükleyin.
  Rolleri, aynı açık kimliği, iki yönde de sıfır başlangıç imlecini
  ve yeterli kalan miktarı kontrol edin. Her dosyada tek yazıcı kullanın.
  Başka oturum veya UDP deneyiyle defter paylaşmayın. İlave kopyaları
  saklamayın. Uçlar ayrışırsa veya yazma yarıda kalırsa çifti emekliye
  ayırın. İmleci geri almayın, eski imajı geri yüklemeyin.
- Önce benzeticide kalp atışını, tutumu, beklenen okuma yanıtını ve
  bağlantı kesildiğinde komut akışının kesildiğini gözleyin. Reddedilen
  kayıtlara bakın. Tükenme durumunda köprü kapanır. Kendiliğinden başka
  kipe geçmez. Disk üzerinde silme, flash bellekteki fiziksel kalıntılar
  veya yedekler hakkında güvence vermez.

## Doğrulama ve tehdit modeli

Bir gözlemci telsizi dinleyebilir, kayıt ekleyebilir, bozabilir, geciktirebilir
ve tekrarlayabilir. Uç cihazın ele geçirilmesi, fiziksel UART'a müdahale,
hizmet engelleme, trafik analizi ve disk geri sarma kapsam dışındadır.
Boy, zaman, yön ve açık başlıklar görülebilir. Uçuş tarafındaki yerel
telemetri için CRC kazara hataları yakalar. Kimlik kanıtı sağlamaz.

Seri biçim ve ek yük [MAVLink seri maliyeti](MAVLink_Seri.md) belgesindedir.
[Gizli Hat](Gizli_Hat.md) başlığı, yön, kimlik, sıra ve etiket her kayıtta
denetlenir. PSK açılışı MV1, rol, 16 bayt kimlik ve uç başına 32 bayt
yeni katkı taşır. KG1 oturum kökünden MV1-UART bağlamıyla ayrı kök
türetilir. Selam tek başına komut yolunu açmaz. Tür 1 canlılık ve
kapanış, 2 telemetri, 3 istek taşır. PSK ileri yönde en çok 63 eksik
kaydı atlayabilir. Eski sıra reddedilir. OTP kesin sırayı ve konumu
ister. Kaybolan OTP kaydı uçları ayırabilir. Yeni defter gerekir.
Bu uygulama için bağımsız bir güvenlik veya kuantum dayanıklılığı
kanıtı yoktur.

Üç saniye doğrulanmış canlılık veya geçerli istek alınmazsa
`GIZLI_HAT KOPUK` yazılır. Komutlar bekletilmez. En son geçerli
telemetri tek 280 baytlık tamponda kalır. Yalnız doğrulanmış yeni
canlılık kaydı bağlantıyı yeniden açabilir. 60 saniyelik hareketsizlikte
köprü döner. İletim ve ret toplamı kabukta görünür.

İstekler ayrıca MAVLink v2 imzası, kaynak 255/190, bağlantı 1,
hedef, izin listesi ve parametreler üzerinden denetlenir. Zaman birimi
2015 başından itibaren 10 µs'dir. ±60 saniye dışında veya oturumdaki
son damgadan ileri olmayan komut reddedilir. Pencere bellektedir.
Oturumlar arası koruma yeni PSK katkılarına veya kalıcı OTP imleçlerine
bağlıdır. Güvenilmeyen açık metin kabuk komutu olarak çalıştırılmaz.
ARM, DISARM, mod seçimi ve hareket istekleri izin listesinde yoktur.

## Raspberry Pi için UART seçimi

Dalga 67'nin kart planı aşağıdadır. Bu dalganın QEMU PCI kodu Pi
sürücüsü değildir. Pi katmanında ek UART seçimi tek hat sağlar.
İki eşzamanlı hat ve saat kaynağı gerçek kartta doğrulanmamıştır.

| Kart | Seçim ve sınırlama |
|---|---|
| Pi Zero 2 W | UART0 konsol. UART1 mini UART için sabit çekirdek saati ve GPIO32/33 yönlendirmesi gerekir. Standart başlıkta iki serbest hat yoktur. |
| Pi 3 | Aynı UART1 sınırlaması geçerlidir. Bluetooth ve konsol atamalarını denetleyin. İkinci bağımsız arayüz gerekir. |
| Pi 4 | UART3 GPIO4/5 ve UART4 GPIO8/9 adaydır. SPI çakışmasını denetleyin. UART2 GPIO0/1 HAT kimliği, UART5 GPIO12/13 PWM ile çakışabilir. |

## Yasal not

Bu deney uçuş izni vermez. Herhangi bir saha çalışmasından önce SHGM'nin
güncel İHA kurallarını, bölge ve izin koşullarını ve telsiz kullanımına
ilişkin mevzuatı yetkili kaynaklardan kontrol edin. İlk kontrolleri
pervaneler sökülmüş ve araç sabitlenmiş halde yapın. Bu dalgada gerçek
donanım veya uçuş sınaması yapılmadı.
