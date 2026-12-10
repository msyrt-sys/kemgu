# Dalga 33 ilerleme kaydı

Taban `38351a48`, dal `codex/dalga33`. QEMU ve OVMF yerel kurulumdan
kullanıldı. Konak paylaşım dosyaları testin kendi çalışma dizininde üretildi.

## 1. 9P2000.L okuma ve listeleme

- `bagla 9p k33 /paylasim` etiketi modern VirtIO PCI yapılandırmasından
  doğruluyor. `ls`, `cd`, `cat` ve `bagla 9p-ayir /paylasim`
  kök kullanıcıya açık. Başına tek istek alan kuyruk üç sayfa kullanıyor.
- C ve öz derleyici, ayrı QEMU konuklarında aynı 4 KiB üstü konak dosyasını
  bayt bayt okudu. Yanlış etiket, ikinci bağlantı, eksik bileşen ve
  yazma reddi ile ayırıp yeniden bağlama geçti. Ana makinedeki dosya korundu.
- Birim kapısında sürüm ve bağlanma ile kısa veya hatalı yanıtlar sınandı.
  Kayıtlar `build/d33-1-birim.log` ve `build/d33-1-qemu.log`.
- Sabotajda sonraki okuma ofseti bir bayt ileri alındı. Her iki QEMU
  kâhini aynı `cat` örneğini reddetti. Kaynak geri alındı.
  Kayıt `build/d33-1-sabotaj.log`.
- Derleme ölçümü imaj onarımı içe aktarımı ayrılınca 358.052 KiB ile
  360.816 KiB sınırının altında geçti. T045 973 dosyada 0 ihlal saydı.

## 2. 9P yazma, oluşturma, silme ve yeniden adlandırma

- `yaz` dosyayı oluşturur veya kısaltıp yeni baytları yazar. `mv` aynı
  paylaşım içinde, `sil` dosya üzerinde çalışır. Konak salt okunur bağda
  yazmayı reddeder. Kökün silinmesi ve bağlar arası taşıma reddedilir.
- İki ayrı QEMU konuğunda konak kâhini ilk yazımı, kısaltmayı, alt dizine
  taşınan dosyanın baytlarını, silindikten sonraki durumu ve salt okunur
  paylaşımın korunmasını doğruladı. Kayıt `build/d33-2-qemu.log`.
- Sabotajda yazılan baytlar sıfırlandı. Her iki kâhin ilk konak bayt
  karşılaştırmasında durdu. Kaynak geri alındı. Kayıt `build/d33-2-sabotaj.log`.
- Derleme kapısı öz derleyicide 359.160 KiB ile geçti.
  Kayıt `build/d33-2-olcum.log`.

## 3. Çoklu G/Ç bekleme

- Mevcut 85 numaralı çağrı korundu. `bekle_coklu` artık bütün istek
  maskelerini sonuç alanlarına yazmadan doğruluyor. Geçersiz son kayıt
  önceki sonuçları değiştirmiyor.
- Tek yankı sunucusu iki TCP istemcisini kabul etti. Ortak bekleme
  listesinde iki soket, bir boru ve ön plan klavyesi doğrulandı.
  Hazır kayıt yokken 40 ms sınırı sonunda sıfır döndü. İki derleyicide konak
  TCP kâhini gelen baytları ve istemci uçlarını karşılaştırdı.
  Kayıt `build/d33-3-qemu.log`.
- Sabotajda sonuçlar her kayıt doğrulanır doğrulanmaz yazıldı. İki
  konuk da bozulmuş sonuç alanı nedeniyle 41 ile çıktı. Kaynak geri
  alındı. Kayıtlar `build/d33-3-sabotaj-{kemgu,codegen}.log`.
- ABI v2 denetiminde 62 çağrı doğrulandı. Öz derleyici derleme ölçümü
  359.012 KiB. Kayıt `build/d33-3-olcum.log`.

## 4. GOP pencere yöneticisi

- `baslat masaustu` iki çerçeveli pencere açıyor. Fare tıklaması odağı
  değiştiriyor, başlık sürükleniyor, kırmızı düğme pencereyi kapatıyor.
  Son pencere kapandığında `Esc` kabuğa dönüyor.
- Birim kapısı odak, ekran kenarına kırpma, kapatma ve geçersiz boyutları
  sınadı. Gerçek QEMU screendump kâhini iki derleyicide her durumun
  640×384 pikselini karşılaştırdı. Fare bırakmasını doğrulayan bir
  kare eklendikten sonra üç ayrı çift tur geçti.
  Kayıtlar `build/d33-4-geri-{1,2,3}.log`.
- Odak ataması kaldırılınca iki QEMU kâhini ilk odak karesini reddetti.
  Kaynak geri alındı. Kayıt `build/d33-4-sabotaj.log`.

## 5. İki terminal oturumu

- `baslat masaustu terminal` iki kabuk oturumu açıyor. Dizin, satır
  düzenleyici, geçmiş, çıktı ve çalışan çocuk kimliği pencere başına ayrı.
  `calistir` çıktı borusunu bekliyor ve ELF çıktısını çağıran pencereye yazıyor.
- İki QEMU konuğunda çalışma dizini ve geçmiş ayrımı, geçersiz dizin ve
  çocuk çıktısı GOP karesinden doğrulandı. Her tuşta tüm kareyi çizmek
  yerine yalnız düzenlenen satır çizilince üç ayrı çift tur geçti.
  Kayıtlar `build/d33-5-dogrulama-{1,2,3}.log`.
- Sabotajda odaktaki dizin diğer oturuma kopyalandı. Her iki QEMU
  kâhini birinci terminalin `pwd` çıktısını reddetti. Kaynak geri
  alındı. Kayıt `build/d33-5-sabotaj.log`.
- Ekran kapısında önceki uygulamanın fare konumu korunuyordu. Terminal
  senaryosu konumu QMP ile başlangıca alıyor. T045 976 dosyada 0 ihlal
  saydı. Kayıtlar `build/d33-5-entegre-geri.log` ve `build/d33-5-t045.log`.

## Ara tam takım 5

- `make -k -j10 --output-sync=target test_tumu_olcum` `0f60e762`
  üzerinde 19 dk 08 sn sürdü, 241 kapı ölçtü ve `rc=2` döndü.
- Kapı seçici bayat sürücü tablosunu reddetti. Normal ve SMP boru
  kapıları 10.000 satırlık betikte konuk bellek ayırma paniğiyle durdu.
  Masaüstü, terminal ve derleme ölçümü geçti. Öz derleyici RSS
  359.012 KiB. Ham kayıt `build/d33-ara5.log`, rapor
  `build/d33-ara5-rapor.txt`, zaman çizelgesi `build/d33-ara5-zaman.tsv`.
- `tools/kapi/surucu_kapilari.tsv` yeniden üretildi ve kapı seçici geçti.
  9P oturumu, DMA halkalarının ardından aygıtın ayrı bir sayfasına taşındı.
  Normal boru kapısında geçersiz betikten sonraki toplam tahsis C için
  19.317.760 bayttan 12.169.104 bayta, öz derleyici için 19.703.056
  bayttan 12.619.984 bayta indi. Ardından 10.000 satırlık geçerli betik
  sırasıyla 744.828 ve 2.062.312 µs sürdü.
- 9P okuma ve yazma kâhini iki derleyicide yeniden geçti. Derleme
  ölçümünde öz derleyici 359.172 KiB kullandı. Kayıtlar
  `build/d33-ara5-boru-durum.log`, `build/d33-ara5-9p-geri.log` ve
  `build/d33-ara5-durum-olcum.log`.
- Dört vCPU'lu boru kapısı iki derleyicide geçti. 10.000 satır C ile
  920.994 µs, öz derleyici ile 4.111.164 µs sürdü.
  Kayıt `build/d33-ara5-boru-smp-geri.log`.
- `e5b569c7` üzerinde aynı ara tam takım **240 kapı, 19 dk 21 sn,
  `rc=0`**. Kırmızı kapı ve yeni geçici dizin yok. Öz derleyici tepe
  belleği 359.012 KiB. Normal boru ve SMP boru betikleri iki
  derleyicide geçti. Kayıtlar `build/d33-ara5-geri.log`,
  `build/d33-ara5-geri-rapor.txt`, `build/d33-ara5-geri-zaman.tsv` ve
  `build/d33-ara5-geri-sonuc.txt`.

## 6. Görev çubuğu

- GOP görev çubuğu açık pencereleri ve RTC saatini gösteriyor. Görev
  düğmesi pencereyi öne getiriyor ve klavye odağını değiştiriyor. Kapatılan
  pencerenin düğmesi kalkıyor. Saat değişimi yalnız saat hücrelerini çiziyor.
- Bağımsız QMP kâhini iki derleyicide görev çubuğu piksellerini, QEMU RTC
  ile uyumu ve saniyenin ilerlemesini doğruladı. İki düğme de odağı değiştirdi.
  Kapatılmış düğmenin alanına tıklanınca odak değişmedi. Terminal kapısı da
  geçti. Kayıtlar `build/d33-6-geri.log` ve `build/d33-6-terminal-geri.log`.
- Görev düğmesinin odak değişimi kaldırılınca her iki QEMU konuğunda
  görev çubuğu odak karesi reddedildi. Kaynak geri alındı.
  Kayıt `build/d33-6-sabotaj.log`.
- Kullanıcı kılavuzu ve gömülü indeksi güncellendi. Sürücü lint kapısı geçti.

## 7. AES-XTS blok katmanı

- `sifreli ac <bölüm>` yönetici parolasını yankısız okuyor. PBKDF2-HMAC-SHA256
  sonucu başlığı doğruluyor ve AES-KW ile sarılmış veri anahtarını açıyor.
  512 baytlık her sektör, bölüm içi LBA ile AES-128-XTS üzerinden işleniyor.
- Birim kapısı IEEE 1619 vektör 4'ü, 32 bit üstü LBA'yı, ters dönüşümü,
  geçersiz sektör ve anahtarları, PBKDF2 kısa ve çok bloklu girdilerini
  ölçtü. C ve öz derleyici geçti. Kayıt `build/d33-7-vektor-geri.log`.
- Konak Python kâhini bir ext2 bölümünü şifreledi. İki QEMU konuğunda
  yanlış parola ve bulunmayan bölüm reddedildi. Açılan bölümden okundu
  ve yazıldı. Konak ham diskte açık bayt görmedi, bölümü ayrı AES-XTS
  uygulamasıyla çözdü, yeni dosyayı `debugfs` ile okuyup `e2fsck -fn`
  çalıştırdı. Kayıt `build/d33-7-son-qemu.log`.
- XTS kaydırma polinomu değişince iki konuk da ext2 süper blokunu
  reddetti. Kaynak geri alındı. Kayıt `build/d33-7-sabotaj.log`.
- İlk ölçümde öz derleyicinin tepe RSS'si 367.460 KiB oldu. Klavye
  eşlemeleri tablolara taşındı ve çekirdekteki yinelenen içe aktarmalar
  birleştirildi. Her iki derleyicide 16.384 eski ve yeni tarama sonucu
  aynı. Derleme ölçümü **359.172 KiB** ile 360.816 KiB tavanın altında
  geçti. x86 blok kâhini iki derleyicide, ARM çekirdek kapısı kendi
  QEMU konuğunda geçti. Kayıtlar `build/d33-7-klavye-karsilastir.log`,
  `build/d33-7-birlesik-olcum.log` ve `build/d33-7-mimari.log`.

## 8. Şifreli FAT32 ve ext2

- Şifreli GPT türü kilitliyken bağlama ve biçimleme reddediliyor.
  GPT bölümü yerinde genişletilemiyor. Açılan bölümde son sektör başlığa
  ayrılıyor. FAT32 salt okunur bağlanıyor ve olağan yazma izniyle açılıyor.
  Dosya akışı da sektör şifreleme katmanından geçiyor.
- FAT32 QEMU kâhini iki derleyicide yanlış parolayı ve salt okunur yazma
  isteğini reddetti. Bir ELF, akış ABI'siyle 7.231 baytı kopyaladı. Konak
  ham diskte açık veriyi bulamadı, şifreyi çözüp iki dosyayı karşılaştırdı,
  FAT kopyalarını ve FSInfo'yu okudu ve `fsck.fat -n` çalıştırdı.
  Yeniden açılışta bağ parola isteyip aynı dosyaları gösterdi.
  Kayıt `build/d33-8-son-fat.log`.
- ext2 kâhini açmadan önce ve yanlış paroladan sonra bağlamayı reddetti.
  Açınca yazılan baytları bağımsız AES-XTS çözümü ve `debugfs` doğruladı.
  Kayıt `build/d33-8-son-ext2.log`.
- Akış G/Ç'sinin şifreleme katmanından geçmesi kaldırılınca her iki
  konuk da şifreli dosya akışından 5 ile çıktı. Kaynak geri alındı.
  Kayıt `build/d33-8-sabotaj.log`.
- Konak imaj aracı yeni bir dosya oluşturuyor. Var olan hedefi ve kısmi
  sektör boyunu reddetmesi yerelde ölçüldü. Düz FAT32/ext2 biçimleme
  iki QEMU konuğunda geçti. Öz derleyici tepe RSS'si 359.328 KiB.
  Kayıtlar `build/d33-8-duz-bicim.log` ve `build/d33-8-son-olcum.log`.

## 9. Kabuk istemi ve dizin renkleri

- `ISTEM` her yeni istemde kullanıcıyı, çalışma dizinini, RTC saatini
  ve son çıkış kodunu biçimliyor. Boş değer varsayılan istemi açıyor.
  `ls --renk` GOP konsolunda dizinleri, çalıştırılabilir ext2
  dosyalarını ve salt okunur dosyaları ayrı renklerde gösteriyor.
- İki derleyicide bağımsız QMP kâhini önce `kok` ve ardından yeniden
  açılışla giriş yapan `ada` kullanıcısının istemini piksel düzeyinde
  karşılaştırdı. RTC, dizin, başarı ve hata kodu, varsayılana dönüş,
  renksiz liste ve FAT32/ext2 renkleri doğrulandı. Var olmayan yol
  reddedildi. Kayıt `build/d33-9-son-qemu.log`.
- İstemin dizini sabitlenince iki QEMU kâhini `cd` sonrasını reddetti.
  Yeşil renk kaldırılınca iki kâhin çalıştırılabilir dosya satırını
  reddetti. Kaynaklar geri alındı. Kayıtlar
  `build/d33-9-sabotaj-istem.log` ve `build/d33-9-sabotaj-renk.log`.
- Biçimleyici birim kapısı iki derleyicide Türkçe metin, yüzde işareti
  ve tanımsız alanları ölçtü. Öz derleyici tepe RSS'si 359.972 KiB.
  Kayıtlar `build/d33-9-istem-birim.log` ve `build/d33-9-son-olcum.log`.

## 10. Kabuk işlev kitaplıkları

- `kaynak` kitaplığa konumsal argüman verebiliyor ve yükleme dönüşünde
  çağıranın konumsal kapsamını geri yüklüyor. Yükleme hatasında önceki
  işlev tablosu geri geliyor. Var olan `yerel` ve `don` davranışı
  kaynaklanan işlevlerde de ölçüldü.
- İki QEMU konuğunda sayım özyinelemesi sıfıra indi ve her çağrı kendi
  yerel değerini geri aldı. Sonsuz çağrı sekizinci düzeyde durdu ve
  anlamlı hata verdi. Ardından kabuk, önceki işlevi tekrar çalıştırdı.
  Hatalı kitaplığa ait yeni işlev dışarı sızmadı. Kayıt
  `build/d33-10-geri.log`.
- Geri yükleme kaldırılınca her iki konukta önceki işlev değişti.
  Derinlik sınırı dokuza çıkarılınca iki kâhin de dokuzuncu çağrıyı
  reddetti. Kaynak geri alındı. Kayıtlar
  `build/d33-10-sabotaj-gerial.log` ve `build/d33-10-sabotaj-derinlik.log`.
- Sürücü lint ve derleme ölçümü geçti. Öz derleyici tepe RSS'si
  360.420 KiB. Kayıt `build/d33-10-olcum.log`.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum` `4983be95`
  üzerinde **240 kapı, 19 dk 28 sn, `rc=0`**. Kırmızı kapı ve yeni
  geçici dizin yok.
- Öz derleyici tepe RSS'si 360.444 KiB. Ölçüm ve iki derleyicili QEMU
  kapıları geçti. Geçici dizin sayısı başta ve sonda sıfır.
- Kayıtlar `build/d33-ara10.log`, `build/d33-ara10-rapor.txt`,
  `build/d33-ara10-zaman.tsv` ve `build/d33-ara10-sonuc.txt`.

## 11. Ondalık hesap ve metin biçimleme

- `hesap --kayan` dokuz anlamlı basamaklı ondalık kayan nokta ve bilimsel
  gösterim kullanıyor. Kullanıcı kipinin FPU kuralına uygun olarak katsayı
  ve üs tamsayılarla işleniyor. Önceki sabit nokta ve geçmiş yolu korundu.
- `bicimle --metin` metin, tam sayı, ondalık, yüzde, dolgu ve satır sonu
  biçimlerini işliyor. Kabuk tırnak içindeki boşlukları programa taşıyor.
  `$(...)` ve çıktı yönlendirmesi çalışıyor. Kullanıcı programı yönetici
  çağrısından başlatılamıyor.
- İki QEMU konuğunda Python `Decimal`, seri çıktı ve konak FAT baytları
  eşleşti. Sıfıra bölme, üs taşması, kapanmamış tırnak ve hatalı biçim
  reddedildi. Kayıtlar `build/d33-11-son-qemu.log` ve
  `build/d33-11-yonetici.log`.
- Bölme ölçeği bozulunca iki konuk da `1/3` karşılaştırmasında kaldı.
  Biçimde yuvarlama kaldırılınca iki kâhin de 3,25 çıktısını reddetti.
  Kaynak geri alındı. Kayıtlar `build/d33-11-sabotaj-kayan.log` ve
  `build/d33-11-sabotaj-bicim.log`.
- İki derleyicili birim kapısı ve derleme ölçümü geçti. Öz derleyici
  tepe RSS'si 360.132 KiB. Kayıtlar `build/d33-11-birim.log` ve
  `build/d33-11-son-olcum.log`.
- Eski sabit nokta ve geçmiş kapısı iki derleyicide geçti.
  Kayıt `build/d33-11-hesap-gerileme.log`.

## 12. Not defteri

- `notlar ekle` çalışma dizinindeki `.notlar.tsv` dosyasına başlık, etiket
  ve metni ekliyor. Ekleme özel kilit, okuma ortak kilit alıyor. Not ve
  defter boyları sırasıyla 4 KiB ve 32 KiB ile sınırlı.
- `notlar listele` etiket seçebiliyor. `notlar ara` üç alanda Türkçe harf
  katlamasıyla arıyor. Sonuç yoksa kod 1, hatalı kullanımda 2, dosya
  hatasında 3 döndürüyor.
- Her iki QEMU derlemesinde yazılabilir ext2'ye ekleme, yeniden açılışta
  okuma, salt okunur bağlamada yazma reddi ve bozuk satır sınandı.
  Konak `debugfs` ile tam dosya baytlarını eşleştirdi, `e2fsck -fn` geçti.
  Kayıt `build/d33-12-qemu.log`.
- İçerik araması kaldırılınca her iki kâhin `notlar ara ağaç` çıktısını
  reddetti. Kaynak geri alındı. Kayıt `build/d33-12-sabotaj.log`.
- Kaynak geri alındıktan sonra iki konuk ve kılavuz denetimi yeşil.
  Öz derleyici tepe RSS'si 360.260 KiB. Kayıtlar
  `build/d33-12-son-qemu.log`, `build/d33-12-lint.log` ve
  `build/d33-12-olcum.log`.

## 13. Takvim etkinlikleri

- `takvim etkinlik ekle YYYY-AA-GG SS:DD:SN <başlık>` RTC tarihini
  doğruluyor ve mevcut zamanlanmış iş kuyruğuna bir defalık hatırlatma
  koyuyor. `takvim etkinlik listele` bekleyen etkinlikleri gösteriyor.
  Etkinlikler oturuma ait ve `zamanla iptal` ile kaldırılabiliyor.
- Her iki QEMU derlemesinde 2100'ün artık gününü ve geçmiş tarihi
  reddetme, normal zamanlanmış işle ortak kuyruk, listeleme ve iptal
  doğrulandı. 2024 artık gününde konak monoton saati hatırlatma anını
  ölçtü. Komuta benzeyen başlık işlendiğinde dosya oluşturulmadı.
- Zaman ölçeği onda bire düşürülünce iki kâhin de yaklaşık 2,18 saniyede
  gelen erken hatırlatmayı reddetti. Kaynak geri alındı ve iki temiz
  QEMU turu geçti. Kayıtlar `build/d33-13-sabotaj.log` ve
  `build/d33-13-son-qemu.log`.
- Derleme ölçümü 360.764 KiB ile geçti. Kılavuzda 118 örnek ve
  104 kâhin doğrulandı. Kayıtlar `build/d33-13-son-olcum.log` ve
  `build/d33-13-lint.log`.
- Eski zamanlama ve takvim kâhinleri de iki derleyicide geçti. Dalga 30
  takvim kâhini mevcut betik hata biçimindeki satır numarasını doğruluyor.
  Kayıtlar `build/d33-13-zaman-gerileme.log` ve
  `build/d33-13-takvim-gerileme-son.log`.

## 14. ARM 9P ve çoklu bekleme

- ARM virtio-mmio v2 kuyruğu 9P2000.L paylaşımını `/paylasim` altında
  bağlar. Listeleme, çalışma dizini, okuma, oluşturma, yeniden
  adlandırma, silme ve yeniden bağlama iki QEMU derlemesinde geçti.
  Yanlış etiket ve başka dosya sistemine taşıma reddedildi. Konak
  dosyaları bağımsız olarak karşılaştırıldı.
- EL0 çağrı 85 aynı 24 baytlık FD/istek/sonuç düzeniyle boru, PL011,
  dosya ve yerel UDP soketlerini izler. UDP geri döngüsü 127.0.0.1
  ile sınırlı. Kâhin aynı programda iki UDP istemcisinin yankısını,
  boru baytlarını, fiziksel seri girişi ve zaman aşımını doğruladı.
  Geçersiz maskede sonuç dizisi korundu.
- 9P yanıtının başı bir bayt kaydırılınca iki kâhin bağlamayı reddetti.
  UDP okunabilirliği yok sayılınca iki EL0 sınaması 26 koduyla durdu.
  İki değişiklik geri alındı. Kayıtlar `build/d33-14-sabotaj-9p.log`
  ve `build/d33-14-sabotaj-poll.log`.
- İki temiz QEMU turu, kılavuz ve 360.772 KiB x86 derleme tavanı
  denetimi geçti. Kayıtlar `build/d33-14-son-qemu.log`,
  `build/d33-14-lint.log` ve `build/d33-14-olcum.log`.

## 15. ARM ext3, kilit ve sinyal

- İç JBD günlüğü salt okunur bağlamada kesinleşmiş dizin ve veri
  değişikliklerini gösteriyor. Geri çekilmiş ve eksik işlemler
  uygulanmıyor. Temiz günlüklü `ext3-meta` kip ve sahiplik değişikliklerini
  JBD’ye yazıyor. Konak `debugfs`, ham işlem blokları, salt okunur
  bölüm baytları ve `e2fsck -fn` iki QEMU derlemesinde eşleşti.
- Dosya kilidi iki farklı dizin adından aynı ext2 inode’unu çözüyor.
  İki EL0 süreci ortak kilidi paylaştı, çakışan özel kilitte `-11`
  aldı ve kapatma ya da süreç çıkışı sonrası kilidi yeniden aldı.
- ARM EL0 kullanıcı sinyali bekleyen çoklu çağrıyı kesti. İşleyici
  dönüşünde yazmaç geri yüklendi. Durdurma ve sürdürmenin gecikmesi
  ölçüldü. Varsayılan TERM çıkışı 143, bitmiş sürece sinyal `-3`.
- Günlük yaması uygulanmadığında iki konuk yeni dosyayı göremedi.
  Çakışma denetimi ve yazmaç geri yüklemesi bozulunca kâhinler
  sırasıyla `ARM KILIT 3 8` ve `ARM SINYAL 23 30` okudu. Kaynaklar
  geri alındı. Kayıtlar `build/d33-15-sabotaj-gunluk.log` ve
  `build/d33-15-sabotaj-el0.log`.
- Kılavuz 120 örnek ve 106 kâhinle geçti. İlk x86 öz derleme ölçümü
  360.900 KiB çıktı. Daha önce alınmış ve kullanılmayan RTC içe
  aktarımı kaldırılınca 360.292 KiB ile mevcut sınır geçildi.
  Kayıtlar `build/d33-15-son-qemu.log`,
  `build/d33-15-olcum.log`, `build/d33-15-olcum-onarim.log` ve
  `build/d33-15-son-lint.log`.

## Ara tam takım 15

- İlk `make -k -j10 --output-sync=target test_tumu_olcum` koşumu
  `21f74785` üzerinde 240 kapıyı 19 dk 18 sn'de tamamladı ve `rc=2`
  döndü. Beş hedef aynı eski ARM ABI aralığı denetiminde kaldı.
  Altıncı hedefte USB klavye senaryosu 262.336 bayt heap artışı ölçtü.
  Kayıtlar `build/d33-ara15.log` ve `build/d33-ara15-rapor.txt`.
- ABI belgesi ve kâhin iki mimarinin tablolarını ayrı karşılaştırıyor.
  25 ARM ve 62 x86 çağrısı eşleşti. ARM dosya kapısı TCG ve KVM'de geçti.
  Kayıt `build/d33-ara15-abi-arm-kapi.log`.
- USB ölçümü aynı C çekirdeği ve ELF ile üç izole tekrarda aynı
  262.336 baytı verdi. Eski ELF güncel çekirdekte sıfır artışla geçti.
  20.177 baytlık yeni yüklenebilir ELF verisi, süreç önbelleğinin
  16 KiB kapasitesini aşıyordu. Bu önbellek 32 KiB yapıldığında yeni
  ELF ile 31 takip ölçümünün toplamı sıfır oldu. Kayıtlar
  `build/d33-ara15-klavye-tekrar.log`,
  `build/d33-ara15-klavye-eski-elf.log` ve
  `build/d33-ara15-klavye-onbellek.log`.
- Bu düzeltmeden sonra x86 öz derleyici ölçümü 360.132 KiB ile geçti.
  Kayıt `build/d33-ara15-onbellek-olcum.log`.
- Düzeltmelerden sonra aynı tam takım `929ed656` üzerinde **240 kapı,
  19 dk 40 sn, `rc=0`** ile tamamlandı. USB klavye kapısında her iki
  derleyicide 31 tekrarın toplam heap artışı sıfırdı. Öz derleyici
  tepe RSS değeri 360.132 KiB. Başlangıç ve bitişte geçici dizin yoktu.
  Kayıtlar `build/d33-ara15-onarim.log`, `build/d33-ara15-onarim-rapor.txt`,
  `build/d33-ara15-onarim-zaman.tsv` ve `build/d33-ara15-onarim-sonuc.txt`.

## 16. ARM RAMFB masaüstü

- `baslat masaustu` ARM RAMFB üzerinde iki çerçeveli pencere açıyor.
  Virtio-tablet mutlak eksenlerini ekran piksellerine çeviriyor.
  Sol düğme odak, sürükleme ve kapatmayı yürütüyor. Seri terminalde
  Esc veya Q kabuğa dönüyor.
- İki ARM QEMU derlemesinde tam 640×400 kareler bağımsız Python
  modeliyle eşleşti. Aygıtsız açılış, sağ düğme, boş alana tıklama,
  halkayı yeniden kullanma ve masaüstünü yeniden açma sınandı.
- Yatay eksen yarıya indirildiğinde iki QMP kâhini ilk harekette
  beklenen pikselleri reddetti. Kaynak geri alındı. Kayıt
  `build/d33-16-sabotaj.log`.
- x86 GOP kâhini ve ARM 9P/poll gerileme kapısı iki derleyicide
  geçti. Kılavuz 121 örnek ve 107 kâhinle doğrulandı. x86 öz
  derleyici tepe RSS'si 360.420 KiB. Kayıtlar
  `build/d33-16-son-qemu.log`, `build/d33-16-x86-gerileme.log`,
  `build/d33-16-arm-io-gerileme.log` ve `build/d33-16-olcum.log`.

## 17. Kullanıcı kılavuzu ve örneklerin kapıları

- Kılavuzun doğrulama tablosu Dalga 33 x86 ve ARM senaryolarını
  çalıştıran komutları ve kâhinleri gösteriyor. Eşleme denetimi
  **121 örnek bloğundaki 360 komut satırını 107 kâhinle** doğruladı.
- Canlı dizin iki QEMU derlemesinde 53 konu gösterdi. Notlar,
  paylaşılan klasör ve pencereli masaüstü metinleri Markdown kaynağıyla
  eşleşti. Olmayan konu ve arama sözcüğü reddedildi.
- Konak kâhini işareti kaldırılan örnek bloğunu ve `cat kayit.txt`
  yerine eklenen kâhinsiz komutu ayrı ayrı reddetti. Sabotaj yalnız
  geçici metin kopyalarına uygulandı.
- Sürücü lint ve derleme ölçümü geçti. Öz derleyici tepe RSS'si
  360.120 KiB. Kayıtlar `build/d33-17-lint.log`,
  `build/d33-17-qemu.log`, `build/d33-17-sabotaj.log` ve
  `build/d33-17-olcum.log`.

## 18. Sabotaj envanteri ve tam takım

- [Sabotaj envanteri](../../belgeler/KEMGU_OS_Sabotaj_Envanteri.md)
  18 bölümün müdahalesini ve beklenen kırmızı sonucu kaydediyor.
  Geçici kopyadan 16. satır kaldırılınca sıra denetimi durdu.
  Özgün Dalga 31 ve Dalga 33 kayıtları denetimden geçti.
- Sürücü testleri, lint ve kapı-yüzey denetimi geçti. T045 taraması
  991 dosyada sıfır alan gizliliği ihlali saydı. Görev tabanından
  sonraki değişiklikler görevde izin verilen yollarda doğrulandı.
  Kayıtlar `build/d33-18-sabotaj.log`, `build/d33-18-surucu.log`
  ve `build/d33-18-yuzey.log`.
- Uygulama commit'i `0ec05ff3` üzerinde başka takım çalıştırmadan art arda
  `make -k -j10 --output-sync=target test_tumu_olcum` koşuldu.
  `build/d33-son1.log` 19 dk 28 sn, `build/d33-son2.log` 19 dk 11 sn
  sürdü. İkisi de 240 kapı ve çıkış kodu 0. Önce ve sonra geçici dizin
  sayısı 0. Self-host kabuk tepe belleği sırasıyla 359972 ve 360124 KiB.
  Zaman TSV'leri ve disk raporları aynı adların `-zaman.tsv` ve
  `-rapor.txt` uzantılı dosyalarında.

## Ek 1. 9P dosya bilgileri, zaman damgaları ve erişim kipi

- x86 UEFI ve ARM virtio-mmio ortak 9P2000.L `getattr` ve `setattr`
  uygulamasını kullanıyor. `stat` kip, UID, GID, boyut, erişim, içerik ve
  nitelik değişikliği zamanlarını gösteriyor. `kip` yalnız erişim kipini,
  `dokun` yalnız içerik değişikliği zamanını güncelliyor.
- `build/d33-ek1-x86-dizi.log` ve `build/d33-ek1-arm-dizi.log` iki
  derleyicide konak `stat` eşitliğini, bağlama göre erişimi ve geçersiz
  argümanları kaydediyor. ARM kapısı aynı zamanda EL0 poll'u doğruladı.
- İlk self-host ölçümünde 362308 KiB görüldü. Yinelenen içe aktarmalar
  birleştirildi, nitelik yanıtı tek geçişte çözüldü ve yardım tablosu boş
  komut adıyla sonlandırıldı. Resmi kapıda üç ölçüm 360452, 360452 ve
  360228 KiB verdi. Ölçümler `build/d33-ek1-rss-dizi{1,2,3}.log` içinde.
- Zaman damgalarının saniyesi erişim alanına sabitlendiğinde bağımsız
  `stat` kâhinleri yanlış değeri yakaladı. Ayrıntılar
  `build/d33-ek1-sabotaj-son-{x86,arm}.log` içinde. Tip kontrolü ve 141
  komutun yardım metnini çalıştıran belge kapısı geçti.

## Ek 2. Pencereyi boyutlandırma ve öne getirme

- GOP ve RAMFB pencereleri sağ alt köşeden boyutlandırılıyor. Tıklama
  pencereyi öne alıyor. Boyut 64 × 48 pikselin altına ve masaüstünün dışına
  taşmıyor. x86 terminali küçülürken imlecin olduğu satır görünür kalıyor.
- Tam ekran karşılaştırmaları köşeyi, öncelik sırasını, iki boyut sınırını,
  ilk boyuta dönüşü ve terminal geçmişini doğruladı. İki derleyicinin
  kayıtları `build/d33-ek2-{gop,terminal,arm}.log` içinde.
- Genişlik 64 piksele sabitlenince iki derleyicinin GOP ve RAMFB penceresi
  ekrana kadar büyüyemedi. Farkı `build/d33-ek2-sabotaj-{x86,arm}.log`
  kayıtlarındaki bağımsız piksel modeli yakaladı.

## Ek 3. Şifreli bölümün parolasını değiştirme

- Konak imaj aracı son sektörü ve eski parolayı doğruluyor. Taze tuzla
  türetilen anahtar mevcut XTS veri anahtarını yeniden sarıyor. Yeni
  kopya 0600 kipiyle doğrulama ve tam kopyalama tamamlandığında yayımlanıyor.
- NVMe konuğu eski parolayı reddetti ve yeni parolayla ext2'yi okudu.
  Konak sarılmış anahtarı ayrıca açıp veri sektörlerini bayt bayt
  karşılaştırdı. Yanlış eski parola, bozuk HMAC ve mevcut hedef reddedildi.
  Kayıtlar `build/d33-ek3-parola.log` ve `build/d33-ek3-fat.log` içinde.
- Yeni başlık eski parolayla sarılınca iki derleyicinin konuğu eski
  parolayı kabul etti. Kâhin farkı `build/d33-ek3-sabotaj.log` dosyasına
  yazdı. Müdahale kaldırıldı.

## Ek 4. Notlar için kalıcı tam metin dizini

- `.notlar.idx` başlık, etiket ve içeriğin Türkçe katlanmış üç harfli
  parçalarını Bloom maskelerinde saklıyor. Uzunluk, konum, satır özeti ve
  kayıt imzası elenen adayları denetliyor. Kesin arama adayları defterle
  karşılaştırıyor. Eski kayıtlar, kısa sorgular ve geçersiz girdiler
  doğrudan aranıyor.
- QEMU kâhini konak ext2 okuyucusuyla kalıcı dizin baytlarını ölçüyor.
  Dizin üstverisi bozukken, metin aynı uzunlukla değişmişken ve dizin yolu
  defterle aynı inode'a bağlıyken arama ile defter bütünlüğünü denetliyor.
- İki derleyici `build/d33-ek4-notlar.log` kaydında aynı sonucu verdi.
  Aday maskesi sıfırlandığında `notlar ara ağaç` iki konukta da yanlış
  sonuç verdi. `build/d33-ek4-sabotaj.log` bu farkı kaydetti.

## Ek 5. Görev çubuğunda ağ ve ACPI güç göstergesi

- x86 görev çubuğu ağ arayüzünün bağlantı durumunu ve FADT'nin tanımladığı
  sabit güç düğmesinin ACPI durumunu gösteriyor. Sistem çağrısı 99 bu
  bitleri kullanıcı alanına taşıyor. Saat kendi hücrelerinde yenileniyor.
- Kâhin e1000 bağlantısını QMP ile kesip geri açtı. QEMU konuğunda
  PM1_EN üzerinden güç düğmesi olayını etkinleştirdi, PM1_STS bitini
  ayrıca okudu ve her iki simgeyi piksellerle doğruladı. Bağlantı
  kısıtlı QEMU sanal ağında kaldı.
- İki derleyicide masaüstü ve terminal kapıları yeşil. Kayıtlar
  `build/d33-ek5-gop-olay.log` ve `build/d33-ek5-terminal.log` içinde.
  `build/d33-ek5-fadt.log` eski adres, genişletilmiş adres ve geçersiz
  adres uzayı ile uzunluk sınamalarını kaydediyor. ABI denetimi x86'da
  63 ve ARM'da 25 çağrıyı doğruladı. Üç resmi derleme ölçümü 360764,
  360612 ve 360768 KiB verdi.
- Ağ simgesi bağlıya sabitlendiğinde bağlantı kesintisi, güç olayı
  gizlendiğinde bekleyen güç olayı iki konukta da yanlış çizildi.
  `build/d33-ek5-sabotaj-{ag,guc}.log` piksellerdeki farkı kaydetti.

## Teslim doğrulaması

- Ek havuzdan sonraki ilk koşumda eski `calistir_bm_x86_ekran_fare`
  kapısı adlandırılmış `d33net` aygıtını bulamadı ve koşum durduruldu.
  Ağ kesme ve geri açma adımları aygıtı kuran kâhine bağlandı.
  Eski kapı mevcut bağlantı, piksel, RTC ve güç olayı denetimlerini
  çalıştırmaya devam ediyor. İlk kayıt `build/d33-teslim-tam.log` içinde.
- Düzeltmeden sonra PS/2 ve USB ekran kapısının birer turu ve Dalga 33
  GOP kapısı iki derleyicide geçti. Kayıtlar
  `build/d33-teslim-ekran-fare-yesil.log` ve
  `build/d33-teslim-pencere-yesil.log` içinde.
- İkinci teslim koşumu 20 dk 1 sn sürdü, 240 kapının 239'u geçti.
  C derleyicisinin 150 süreç tekrarında kabuk yığını 2162816 bayttan
  2359568 bayta çıktı ve iki blokluk sınırı bir blok aştı. Self-host
  kabuk yığını ve iki konuğun süreç yığını sabit kaldı. C IR çıktısında
  tek mutlak ELF yolu için önce betik yoklaması, ardından süreç
  ayrıştırıcısı ayrı argüman dizileri oluşturuyordu. Üç tekil tur da
  aynı değerde kaldı. Kayıtlar `build/d33-tahliye-yalit{1,2,3}.log`
  içinde. Tek bir ön plan program yolu için hazır argüman dizisi artık
  yeniden kullanılıyor. Yeni kitaplık kapısı iki derleyicide geçti.
  `build/d33-tahliye-rss-yeniden.log` tepe RSS'yi 360768 KiB ölçtü.
- Düzeltmeden sonra 150 tekrarda C kabuk yığını 2162816'dan 2228400 bayta
  çıktı. Self-host 3400704 baytta kaldı. İki derleyicide süreç yığını
  artışı sıfır. İki blokluk sınır ve çerçeve toplamı geçti. Kayıt
  `build/d33-tahliye-yeniden.log` içinde.
- Ek havuz ve iki teslim düzeltmesinden sonra `5bfa777d`
  üzerinde tam takım `make -k -j10 --output-sync=target test_tumu_olcum`
  ile yeniden koşuldu. 20 dk 1 sn, 240 kapı, çıkış kodu 0,
  kalan geçici dizin 0. Self-host kabuk tepe RSS 360772 KiB.
  `build/d33-teslim-son.log`, `build/d33-teslim-son-zaman.tsv`
  ve `build/d33-teslim-son-rapor.txt` doğrulama kaydıdır.
