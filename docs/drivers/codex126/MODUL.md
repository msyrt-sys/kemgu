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
ayrı deneye ait değildir. Ölçüm bozuk kayıt eklenmeden önce temiz girdilerde.

| Girdi | Kip | CPU | RSS |
|---|---|---:|---:|
| zincir 400 | check | 4,708 → 3,655 | 33824 → 25792 |
| zincir 400 | llvm | 4,656 → 4,303 | 34176 → 26400 |
| yıldız 400 | check | 0,040 → 0,097 | 14720 → 15168 |
| yıldız 400 | llvm | 0,062 → 0,083 | 14972 → 15800 |
| x86 kabuk | check | 1,305 → 2,097 | 90464 → 101972 |
| x86 kabuk | llvm | 2,351 → 3,075 | 121444 → 120696 |

En yüksek oran 1,127. Yıldız ve kabuk yavaşladığı için bu öneri N
dizisinden ayrıdır. Özellikle yayvan grafikte her gövde tüm arşivin
başlıklarına bakıyor. Yükleme ve imza aktarma karesel kalıyor.

| İthal sayısı | modul_yukle, iki sürüm | parse_program, taban | parse_program, B |
|---:|---:|---:|---:|
| 70 | 2485 | 2556 | 71 |
| 140 | 9870 | 10011 | 141 |
| 400 | 80200 | 80601 | 401 |

Sayaçlar --check için işlev girişine yazdir_hata konarak alındı.
Son öneride --checkdump ile aynı sayılar, çevrim 3, eksik 2, bozuk 3,
iki elmas 4'er, yıldız 2, adaş 3, sıralı tanılar 4. Her birinde ana dosya
dahil gerçek dosya sayısı kadar ayrıştırma. Bu ölçüm iç içe yeniden dışa
verilen yıldızları, arayüzleri ve yeniden adlandırma geçişini kapsamıyor.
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
iki kipte geçti (26048 ve 26560 KiB). Üretimde çocuk önce yayılır.
Denetimde kardeşlerin üyeleri alt ithallerden önce kaydedilebilir.
Özel ad çakışmalarında daha geniş doğrulama gerekir.

## C126-002 ve C126-003 · Diğer derinlikler

Aynı tabanda 8 MiB ile 12000 iç içe blok ve Dizi tipi geçti. 20000'de
ikisi de sinyal 11 verdi. GDB ilkinde kontrol_dugum_ic / kontrol_dugum,
ikincisinde tip_yolu üstünde aynı denetim zincirini gösterdi. 6000 iç
modül geçti. Bunlar dosya yığınından bağımsız. B126_02 bunları değiştirmez.
