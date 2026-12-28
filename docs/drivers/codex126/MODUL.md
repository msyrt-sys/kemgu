# B · Dosya başına ayrıştırma

B126_01 her ana denetim için bir arşiv tutar. Dosya modülünün AST'si
çapraz imzalar ve kapsamları eklenmeden önce kaydedilir. Ad ve dosya yolu
eşleştiğinde alt denetim bu sütunları yeni Ayr içine açar. Yeni dizinler
yereldir. Belirteçler konum ve takma ad için tekrar üretilir. Bozuk dosya
sıfır uzunlukla işaretlenir, yükleme tanılarını ana denetim taşır. Alt
denetim başarısız yükleme sonucunu tekrar kullanır. Temiz dosya dizisiyle
gövde sırası birebir kalır. Birim arayüzü ve çakışan tiplerin yeni adlarla
ikinci denetimi ayrı bağlamlardır.

Bölge kapatma kuralı skaler ve metin parametreleri istiyor. Ayr dizilerini
yapı parametresiyle geçiren ilk deney 400 dosyada 2056064 KiB kullandı.
İkinci deney belirteçlerle birlikte tüm sütunları metne çevirdi. Kabuğun
check tepesi 90464 → 183208 KiB oldu. Son biçimde arşiv tek bayt dizisinde
büyür. Sıfır bayt içermeyen uzunluk kodları kullanılır. Yeni ayrıştırıcı
yan alanları eklenirse saklama ve açma sırasının birlikte güncellenmesi
gerekir. Arşiv süreç dışına yazılmaz.

## Maliyet

Aynı clang -O0 bağlantısı, 64 MiB yığın. Tablo tek koşuluk kullanıcı ve
sistem CPU toplamını saniye, RSS'i KiB verir. Hız dizisindeki 41 çift bu
ayrı deneye ait değildir. Ölçüm N ve B126_01–03 ile son kopyada yapıldı.

| Girdi | Kip | CPU | RSS |
|---|---|---:|---:|
| zincir 400 | check | 3,267 → 1,844 | 33744 → 26268 |
| zincir 400 | llvm | 1,807 → 1,759 | 34432 → 26940 |
| yıldız 400 | check | 0,044 → 0,047 | 14760 → 15484 |
| yıldız 400 | llvm | 0,032 → 0,056 | 15072 → 15936 |
| x86 kabuk | check | 0,979 → 1,584 | 90256 → 101768 |
| x86 kabuk | llvm | 3,151 → 2,018 | 121252 → 120736 |
| 8 yeniden yayım | check | 0,0093 → 0,0095 | 14760 → 14760 |
| 8 yeniden yayım | llvm | 0,0058 → 0,0107 | 14760 → 14760 |

En yüksek oran 1,128. Küçük örneklerde başlatıcı RSS alt sınırı olabilir.
Önceki kopyada kabuk LLVM CPU 2,351 → 3,075 saniyeydi. Ölçümler
değişken ve kabuk denetimi her iki koşuda da yavaşladı. B dizisi ayrı
değerlendirilmeli. Her gövde arşivin bütün başlıklarına bakıyor.
Yükleme ve imza aktarma karesel kalıyor.

| İthal sayısı | modul_yukle, iki sürüm | parse_program, taban | parse_program, B |
|---:|---:|---:|---:|
| 70 | 2485 | 2556 | 71 |
| 140 | 9870 | 10011 | 141 |
| 400 | 80200 | 80601 | 401 |

Sayaçlar --check için işlev girişine yazdir_hata konarak alındı.
Son öneride --checkdump ile aynı sayılar, çevrim 3, eksik 2, bozuk 3,
iki elmas 4'er, yıldız 2, adaş 3, sıralı tanılar 4. Her birinde ana dosya
dahil gerçek dosya sayısı kadar ayrıştırma.
B126_03 ana arşivden önce yıldızla istenen dosyayı ayrı saklar. Ana
yüklemede gerçek yol dönüşümü gerekiyorsa bu kayıt kullanılmaz.
Bozuk dosyanın da hatadan önce tanınmış üyeleri olabilir. Yalnız hata
işaretiyle üç dosyada dört ayrıştırma oldu. Kısmi AST'yi ön okumaya
saklayınca üçe düştü. Sıra, bozuk, çevrim ve elmas için sayılar 3, 3,
3, 4. Yeniden yayımlı 1, 2, 8, 17 ara dosyada 5, 12, 250, 1955
ayrıştırma 3, 4, 10, 19 oldu. Sonuncuda T002 değişmedi. 2107 arşiv
açılışı var. Arşiv açma maliyeti hâlâ yüksek.

Adaş iki tipli 11 dosyada 22 ayrıştırma ölçüldü. İlk geçiş çakışmayı
buluyor, ikinci geçiş nitelikli adlarla baştan okuyor. Arayüzler ve
farklı yol çözümlemeleri için dosya başına tek okuma güvencesi yok.

LLVM üretimi denetimden sonra birleşik kaynağı ayrıca ayrıştırır.

## C126-001 · Dosya yığını

8 MiB, ARM64, build/codegen --check. aile.kaynak("kullan", n, True)
ile 360 geçti, 361 sinyal 11. Aynı makinede ../kg99/build/codegen
389 geçti, 390 sinyal 11. 400 ikisinde de kırmızı. Eşik derleme ve
süreç ortamına bağlıdır. GDB'de 361 için kdl_dizi_olustur, kullan_adlari,
modul_kullanlari, ithal_yukle, modul_kullanlari, ithal_yukle ve 722.
çerçevede kontrol_program görüldü. Yalnız denetimi düzeltince --llvm
400'de yine düştü. İkinci iz ayr_olustur, modul_src_parca, modul_src_hepsi
tekrarı ve llvm_on_coz. B126_02 denetimde bekleyen ithalleri, üretimde
giriş ve çıkışları ayrı açık yığınlarla işler. 8 MiB'de son kopya 400'ü
iki kipte geçti (25688 ve 26704 KiB). Üretimde çocuk önce yayılır.
Denetimde kardeşlerin üyeleri alt ithallerden önce kaydedilebilir.
Özel ad çakışmalarında daha geniş doğrulama gerekir.

## C126-002 ve C126-003 · Diğer derinlikler

Aynı tabanda 8 MiB ile 12000 iç içe blok ve Dizi tipi geçti. 20000'de
ikisi de sinyal 11 verdi. GDB ilkinde kontrol_dugum_ic / kontrol_dugum,
ikincisinde tip_yolu üstünde aynı denetim zincirini gösterdi. 6000 iç
modül geçti. Bunlar dosya yığınından bağımsız. B126_02 bunları değiştirmez.
