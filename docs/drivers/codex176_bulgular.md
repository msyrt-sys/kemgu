# Dalga 176 · Terminal, ekran ve ağ

29 Aralık 2026. Taban `be86745f8`. Tekrar komutu `make -j1 calistir_hiz176`. Süreler bu paylaşımlı makinede alınmış tekil örneklerdir. Kapı işlem sayısını, üretilen baytları ve görüntüyü denetler. Duvar saatindeki farkın aynı oranda tekrarlanmasını beklemez.

## Terminal ve çizim

x86_64 TCG, tek vCPU, 1280 × 800 GOP, PS/2 ve ağsız konuk kullanıldı. Masaüstü ELF'ine yalnız deney sırasında sayaç eklendi. Saat, disk ve CPU göstergeleri sabitlendi. Konuk komutlarını `tests/qemu/yas115.py` içindeki `Sayac` saydı. QMP ekran dökümünde tüm RGB baytlarının SHA-256 özeti karşılaştırıldı. İlk kare, yerel `a`, alt işten sonra dönen istem ve düğmesiz fare hareketi eşleşti. Çocuk son yazıyı yaptığında istem henüz görünmeyebilir. Bu yüzden son görüntü için ayrıca EOF sonrası istem bekleniyor.

| Madde ve ölçüm | Önce | Sonra |
|---|---:|---:|
| 2 · Çocukta tuştan yankının piksellerine | 94,9 ms | 42,1 ms |
| 2 · 1 MiB çıktı, son işaret görünene kadar | 119,43 sn | 10,77 sn |
| 2 · Çocuk borusu okumaları, işaretler ve EOF dahil | 2052 | 260 |
| 21 · Boş boruya 128 bayt için yoklama + yazma | 128 + 128 | 1 + 1 |
| 10 · İlk karede 104 gövde satırında oturum dizisinden kopya | 104 | 1 |
| 10 · Bu kopyaların kaynak boyu | 238784 B | 2304 B |
| 10 · Düğmesiz örnek harekette ikinci pencere araması | 5 | 0 |
| 11 · İlk karede tek piksel yardımcısı çağrısı | 38491 | 1718 |
| 11 · 4 × 2 yüzey doldurma / kopyalama satır adresi hesabı | 8 / 16 | 2 / 4 |
| 12 · Kurulum dahil ilk karede doğrusal glif araması | 208 | 128 |
| 13 · Tam görev çubuğu için satır + hücre + dikdörtgen | 24 + 6 + 0 | 0 + 0 + 1 |
| 10–13 · Yerel tuş karesinde masaüstü komutları | 697908 | 595320 |
| 10–13 · Aynı aralıkta tüm konuk komutları | 787555 | 681011 |

**2 ve 21.** Çocuk önce hazır işaretini, sonra tek baytlık yankıyı yazar. İkinci tuş 256 × 4096 adet CR baytını ve son işareti başlatır. Bu yük boru ve yeniden çizim maliyetini ölçer. Bir milyon farklı glifin çizim süresini göstermez. İlk taban örneği son işarette 2051 okumaydı. İstemi de bekleyen tekrarda 2052 okuma, 56,8 ms ve 113,47 sn görüldü. Yalın 1 MiB + EOF deneyi 2049 yerine 257 okuma gerektiriyor. Her okumadan önce bir hazır olma yoklaması var. Sayılar diğer sistem çağrılarını içermiyor.

Çıktı ile klavye birlikte bekleniyor. Fare dosya tanıtıcısı olmadığı için olay kuyruğu iki uçta kontrol ediliyor ve çoklu bekleme 10 ms ile sınırlı. Bir turda en çok dört okuma var. Web ayrıştırıcısı 512 baytlık sözleşmesini koruyor. Girdi halkası sarma noktasında bölünüyor. Kısmi yazı ve geçici dolulukta yalnız yazılan baytlar düşülüyor. x86 borusu tüm istenen uzunluğu bekliyor. İlk 4096 baytlık boşluk güvencesi tükendiğinde mevcut hazır biti yalnız tek baytı garanti ediyor. Bu durumda tek bayt yolu korunuyor.

Yerel satır düzenlemesinde bölgeyi yeniden kullanma denemesi ARM64 klasör oluşturma istemini bozdu. KVM ve TCG'de gözlenen değişiklik geri alındı. Yerel tuş başına bölge ayırma sürüyor.

**10.** LLVM türünün dizi adımı tabanda 2296 B, girdi alanı eklendikten sonra 2304 B. Tabloda yalnız oturum dizisinden alınan yapı sayısı bu boyla çarpıldı. Başvuruya geçen gövde parametreleri ve derleyicinin ek ara kopyaları hesaba katılmadı. Görünen oturum yalnız aynı çizim boyunca ve aynı pencere kimliğinde kullanılıyor. Birden çok üst üste pencere geçişi birden çok kopya gerektirebilir. Ham fare izleyen çocuk, tekerlek, basma ve bırakma yolları korunuyor.

**11–13.** Yüzeyler önce iki eksende kırpılıyor. Örtüşen alanlarda kopya yönü korunuyor. Glif satırı yalnız gerektiğinde bir kez yüzey açıyor. Satır dolgusunun kendisi zaten satır başına tek yüzey açıyordu. Sabit fontun 128–383 aralığı ilk PSF eşleşmesini saklıyor. Daha büyük kodlar önceki aramaya düşüyor. Görev çubuğu mevcut hasar tamponunu kullanıyor. Tampon yoksa veya hücre şeridin üstüne taşarsa eski sunum yolu sürüyor. Ölçekleme, parlaklık ve RGBX aktarımına ilişkin ayrı bir kazanç ölçülmedi. Bu yollar değiştirilmedi.

## TCP, HTTP ve tablet

| Madde ve sayaç | Önce | Sonra |
|---|---:|---:|
| 7 · 1460 bayt yazma, sıralı alma, okuma ve tüketimde halka modülü | 4381 | 4 |
| 7 · 1024 bayt başlıkta oluşturulan metinlerin toplam uzunluğu | 524800 B | 1024 B |
| 7 · 4096 bayt kullanıcı alımında ara tampona yazılan bayt | 4096 | 0 |
| 8 · ARM64 kullanıcı RX / TX kapasitesi | 8 / 8 KiB | 64 / 64 KiB |
| 8 · Yeterli veriyle 16384 bayt isteyen çağrıda teslim | 4096 B | 16384 B |
| 8 · 8000 bayt hazırken, MSS 536 ile pompa turunda kesit | 1 | 8 |
| 8 · Boş VirtIO RX için modellenen sayaç okuması | 101 | 0 |
| 9 · Nagle etkin iki uçta ikinci tek baytın gönderim gecikmesi | 25 ms | 0 ms |
| 23 · X, Y, sol düğme ve SYN için kuyruk bildirimi | 4 | 1 |

**7.** Halka kopyası iki bitişik aralığa ayrılıyor. Sıra dışı veri varsa ilk alınan baytları koruyan yol sürüyor. Kullanıcı hedefinin tamamı doğrulandıktan sonra doğrudan RX'ten yazılıyor. Gönderim ara tamponu korunuyor. HTTP satırı en çok 1024 ASCII baytını yeniden kullanılan dizide tutuyor. Metne dönüşüm CRLF'de gerçekleşiyor. Eski sayım 1 + … + 1024 idi. Yeni sayım diziye ilk yazıları kapsamıyor. Kullanıcı HTTP yolu zaten sınırlıydı.

**8.** ARM64 çekirdek LLVM çıktısında `bayt_sifir` bir baytlık elemanla dizi kuruyor. 32 yuva baştan ayrılıyor. Veri yükü soket başına 16 KiB'dan 128 KiB'a, toplam 512 KiB'dan 4 MiB'a çıktı. Fark 3,5 MiB. Sabit kayıtlar ayrıca 32 × 1024 B. Dizi başlıkları, ayırıcı giderleri ve ortak 4 KiB aktarım tamponu halka hesabına dahil değil. Sistem üst sınırı 32 yuva, süreçte 3–15 arasında en çok 13 kullanılabilir tanıtıcı var. Diğer dosyalar da bu yerleri paylaşır. Ölçek anlaşması yoksa ilan en çok 65535. 128 KiB çekirdek akış halkaları değişmedi.

Pompa pencere, tıkanıklık veya aygıt hatasında duruyor. Boş RX sayacı 100 MHz ve okumada bir çevrim ilerleyen sınama saatiyle ölçüldü. Bu değer gerçek donanım süresi değildir. VirtIO'nun sabit DMA yerleşimindeki sekiz RX tanımlayıcısı ve eşzamanlı tek TX korunuyor. Daha derin kuyruk için ayrı bir kazanç ölçülmedi.

**9.** İki gerçek TCP durum makinesi arasında ilk küçük yazıdan sonra ikinci yazı Nagle tarafından bekletildi. ARM varsayılanında onay ilk turda çıktığı için ikinci veri aynı milisaniyede ilerledi. Kullanıcı Nagle seçimi ve ortak motorun isteğe bağlı gecikmeli ACK davranışı korunuyor. Daha sık ACK üretilebilir. Sağlama toplamında 64 bit birikim zaten vardı.

**23.** Rapor sonu, mevcut grubun sonu veya geçersiz tanımlayıcıdan önce geçerli iadeler yayınlanıyor. Kesme onayıyla yarışan yeni veri tekrar okunuyor. İkiye bölünen rapor iki bildirim gerektiriyor. Ölçülen değer MMIO bildirim sayısı. Engellenen çağrıların ELR geri sarımı ortak süreç sözleşmesine ait olduğu için değiştirilmedi.

## Davranış denetimi

- `tests/drivers/hiz176` altındaki konak deneyleri üretim gövdelerini geçici dosyalara bağlar. 500 kuyruk, 1000 kırpma ve örtüşme, 256 TCP ve 64 HTTP örneğinde sabit başlangıç değeri 176 kullanılır.
- Boş, tek bayt, kapasite ve bir fazlası, halka ve sıra numarası sarması, sıfır pencere, sonradan açılan pencere, kısa yazı ve EOF denetlenir. HTTP için satır sınırı, CRLF, gövde boyu, parça ve son alanlar denetlenir. VirtIO boy ve kimlik denetimleri sürer.
- x86_64 QEMU'da iki yönde 4 MiB kayıp deneyinde konuk ve paket kaydı 131 yeniden gönderim saydı. SACK açık ve kapalı 64 MiB aynı özeti verdi. ARM64 QEMU'da 1 MiB TCP ve 1048459 B HTTP içerikleri doğrulandı.
- Geri alma deneylerinin hata kodları ve koşum dökümü [ilerleme kaydında](../../otomasyon/chatgpt/codex176_ilerleme.md).
