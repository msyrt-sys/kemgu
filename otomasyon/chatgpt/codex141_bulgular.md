# Dalga 141 · H6 masaüstü

TCG'de üç tam kare çizilirken ARM64 klavye tanıtıcıları tükendi ve x86_64 PS/2 kesme halkası taştı.
Ön plan adımlarında rapor toplama ve ek tamponla iki yol da 2.000 basışı ve 2.000 bırakışı eksiksiz iletti.
USB HID için sanal aygıtın hızına uymak gerekiyor ve x86_64 VirtIO PCI klavye sürücü tarafından başlatılmıyor.

## Tuş yolu

`tests/qemu/tus141.py` geçici bir masaüstü kopyasına sayım ekler. Konuk, F8 bırakılışında üç tam kareyi yeniden çizer. Konak seri işareti alır almaz sırayla A ve geri silme yollar. Tekrar deneme yoktur. Konuk her geçişte beklenen kodu ve yönü, her basışta satır düzenleyicisinin imleç konumunu doğrular. Sadece son metni karşılaştırmak, birbirini götüren iki kaybı gizleyebilirdi.

| Durak | Bağımsız gözlem |
|---|---|
| QMP | Gönderilen basış ve bırakış listesi, çağrı başına bir VirtIO SYN |
| ARM64 VirtIO | DMA sayfasında kullanılan ve boşaltılan tanıtıcılar, FIFO giriş, çıkış, kayıp ve en yüksek doluluk |
| x86_64 PS/2 | IRQ1 sayısı, asıl ve ek halkaların okuma ve yazma indisleri, taşma sayısı |
| x86_64 USB | Konuğa ulaşan değişmiş HID raporları |
| Masaüstü | Olay çağrısından gelen basış, bırakış ve sıra hatası |
| Uygulama | Satır düzenleyicisi işlem sayısı ve her adımdan sonra imleç |

`--ham` her geçişi ayrı QMP çağrısıyla gönderir. Normal kapıda ARM64'te 16 geçiş ve bir SYN için yer beklenir. PS/2'de sekiz geçiş başına kesme sayısı, USB'de sekiz rapor başına tüketim sayısı izlenir. İlk iki yolda uygulamanın işi bitirmesi beklenmez. Ham deneydeki eksik sayılar ve süreler ilerleme notunda.

## Yeniden deneme

- `KEMGU_HIZLANDIRICI=tcg make -j1 -f Makefile -f tests/drivers/mk/141-masa.mk calistir_masa141` ile 20, 200 ve 2000 tuş denendi. Üç aygıtın her birinde basış, bırakış ve yazı işlemi sayıları eşitti. 4.000 geçişin hiçbirinde sıra veya imleç hatası çıkmadı.
- ARM64'te klasör seçme, kayıttan vazgeçme, kayıtsız belge uyarısı, pano, aynı ad çakışması, normal kullanıcı ve yönetici ayrımı, tarih doğrulaması, ağ ve kilit gerçek olaylarla sınandı. Disk kapatıldıktan sonra içerik konaktan yeniden okundu.
- x86_64'te 1024×768, 1280×800, 1366×768 ve 1920×1080 kiplerinin her birinde %100 ve %200 ölçek kullanıldı. 22 farklı etiketin birer fiziksel pikseli bozuldu. Sekiz koşuda 176 bozulma yakalandı. Beş saniye eşiği, oturumdaki gerçek çizici ve sınama için verilen 499 ve 500 tik farkıyla denetlendi. Bu sahne gerçek bir kilitlenme oluşturmuyor.
- `calistir_arm_masa103` tabandaki ölçümle TCG'de üç ardışık çalışmada geçti. G6'da ölçüm yapılmadı.

## Sınırlar

- **C141-001** · x86_64 QEMU aygıt 18'i listeliyor. Masaüstü açıldıktan sonra `x-query-virtio-status` boş durum listesi ve `started=false` veriyor. `tus141.py --ham pci` bu halde hata verir. PS/2 yedeğini VirtIO başarısı olarak saymadım. x86_64 aygıt seçimi ve olay dağıtımı izinli çekirdek kuyruğunun dışında.
- **C141-002** · QEMU USB HID'e hız sınırı olmadan gönderilen 4.000 geçişin bir ölçümde yalnız 173'ü konuğun rapor sayacına ulaştı. Konuğun hiç görmediği raporları izleyici sayamaz. ARM64'te geçersiz ve düşme işaretli raporlar ile terminalin teslim edemediği girdiler görev yöneticisine yansır. PS/2 donanım halkası kaybı kesme sayacından okunur. Ortak x86_64 olay ABI'si bu sayıyı masaüstüne taşımıyor.
- **C141-003** · Menü, kayıtsız belge varsa önce onay sorar. x86_64 çağrısı 109/3 yalnız bekleyen güç düğmesi olayını onaylar. Böyle bir olay yoksa düğmeye basılması istenir. ARM64 bu çağrıyı desteklemiyor. Tek tıklamayla koşulsuz güç kesme yok.
- **C141-004** · Çağrı 56 yalnız RTC okuyor. Tarih ve saat ayarı yönetici oturumunda panel, saat ve takvim için geçerli. UTC'ye çevrilen tarihin desteklenen aralığı 2000–2099. Yeniden girişte donanım saati kullanılır.
- **C141-005** · Masaüstü pencereleri tek olay döngüsü kullanıyor. Terminal çocuğuna teslim bekleyen girdi beş saniye ilerlemezse başlık değişir. Ortak döngü tamamen durursa kendi başlığını güncelleyemez.
- **C141-006** · Klavye, büyük harf ve parola yönlendirmesi kilit ekranında. İlk giriş paneli kapsam dışındaki `test/ornekler/kem_os_x86_kabuk.kem` içindedir. İlk gün metninin üretim şablonu da kapsam dışında. Güncel yönergeler `belgeler/kullanici/README.md` içinde.
