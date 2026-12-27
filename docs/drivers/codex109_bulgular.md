# Dalga 109 bulguları

## Kılavuz ile kapıların eşlemesi

`calistir_kurulum` temiz klonda x86 USB üzerinde ilk oturumun 78
komutunu ve komut dizininin 178 yardım sorgusunu okur. ARM64'te aynı
kapı seri kılavuzun üç örneğini ve yedi dosya işlemini sınar.
`calistir_kilavuz` başvuru kılavuzundan 35 girdi, yalın ve araçlı
imajdaki yardım listeleri, ek yardım yanıtları, 11 yönlendirme örneği ve `ileti97`
seçenek örneklerini karşılaştırır. İmajda olmayan komut için doğru
yanıt `HATA bu imajda yok`. Bu yanıt komutun seçeneklerini sınamaz.
`program103_iki_mimari` tam kurulu imajda 178 yardım yanıtını
kılavuzla bayt bayt karşılaştırır. Aynı kapı 74 programı ARM64 ve
x86_64 üzerinde aynı girdilerle çalıştırır. Yardım satırı veya program
başına bir örnek, her seçeneğin tüm birleşimlerini sınamaz.

İki örnek imajda da kurulu olmayanlar aşağıdadır. Listeyi ikinci imajın
gerçek yardım adlarıyla karşılaştıran kapı her koşumda yeniden yazar.

`ciz daha diff dosyalar duzenle fark goster guven hesap
hesapla indir kelime_avi kemgu kilitle merhaba nc notlar paket ping
resim sohbet ssh ssh-anahtar sunucu tablo teshis tftp tls yilan`

| Pencere | İlk işlem için başvurulan kapı |
|---|---|
| Terminal, Dosyalar, Düzenle, Görüntüleyici | calistir_x86_masa100, calistir_arm_masa103, calistir_masa108 |
| Ayarlar | calistir_x86_ayar100, calistir_masa108 |
| Hesap makinesi | dalga42-uygulamalar |
| Görev yöneticisi | calistir_masa108, dalga43-gorev |
| Okuyucu | dalga63-okuyucu |
| Metin tarayıcı | dalga43-tarayici |
| Resim galerisi | dalga43-galeri |
| Dosya arama | dalga43-arama |
| Sistem Bilgisi | calistir_kilavuz |
| Takvim | dalga45-takvim-not |
| Saat | dalga45-saat-alarm |
| Müzik | dalga45-muzik |
| Masaüstü Yardım | dalga45-masa-yardim |
| Günlükler | dalga46-gunluk-uygulama |
| Arşiv yöneticisi | dalga49-arsiv |
| Güncelleme geçmişi | dalga51-grafik |
| LLVM IR | dalga53-llvm |

Bu tablo ilk işlemlerin envanteridir. Tüm menü seçeneklerinin ve
kısayolların ayrı ayrı bu koşumda uygulandığını göstermez.

## G80 ve G190

Dalga 83'ün [girdi tablosu](codex83_tekrar.tsv) ile güncel tariflerin
karşılaştırması `python3 tools/kapi/kapsam_listesi.py` içinde yapılıyor.
Dalga 109 tabanında zaten tek tur var. Aynı girdiyi tekrar silmek bir
denetimi kaybettirir. İki bağlamanın farklı imaj ürettiği ARM deneyinde
`ag_arm_derle.py` iki ürünü de koruyor. Yeni `calistir_eslik109` kapısı
derleyici kopyalarını karşılaştırır.

| Kayıt | Eski çağrı | 109 başlangıcı | 109 sonu |
|---|---:|---:|---:|
| Aynı girdili derleyici çiftleri | 1250 | 625 | 625 |
| Tohum veya imajı farklı girdiler | 6 | 6 | 6 |

Bu dalgada yeniden kaldırılan tur yok. Süre kazancı ÖLÇÜLEMEDİ.
`calistir_eslik109` adı, betiği, kipi ve çağrı sayısını bire bir
karşılaştırır. 631 satırlık tablo `build/esleme109.tsv` dosyasındadır.
`python3 tools/kosucu/genis109.py --esleme` aynı tabloyu ekrana yazar.

Geniş takım için temiz bir commit üzerinde
`python3 -B tools/kosucu/genis109.py --adet 12` çalıştırılır. Aynı komut
sonraki parçaya devam eder. Dönüş 2 bekleyen iş, 1 başarısız veya
atlanan kapı, 0 tüm parçalar başarılı anlamına gelir. Önce bağımsız, denenmemiş işler ilerler.
Sonra kırmızı ve atlananlar yeniden denenir. Sonuçlar ve tekil günlükler
`build/genis109/<commit>/sonuc.tsv` yanında tutulur. POSIX kilidi iki
koşucunun aynı anda aynı çalışma ağacına yazmasını önler.

## H8 · Olumsuz kurulum denemeleri

`calistir_kurulum_qemu` USB'de ağ aygıtını, VGA'yı ve i8042'yi
kapatır. xHCI'ye yalnız kurulum belleği bağlıdır. Seri kabuk
`echo seri-ok` komutunu çalıştırır. PXE'de ilk değişken KGU imzasının
ilk baytı, ikinci deneydeki tek değişken 512 yerine 128 MiB RAM'dir.
Kılavuzdan okunan beş satır gerçek seri çıktıda aranır. İmza ve bellek
hatalarında denetim hata anına kadardır. Sonraki firmware denemelerini
ya da grafik yazı tipini ölçmez.

OVMF ekransız çalışırken EFI konsolunu seri porta yönlendiriyor.
Önek, açıklama ve satır sonu ayrı yazıldığında iki önek ve bitişik iki
açıklama geldi. İmza uyarısını tek satırda göndermek bunu düzeltti.

## H6 · Sekiz saatlik masaüstü

27 Aralık'ta birleşimden önce açılan tek imzalı PXE konuğunda
1024×768 masaüstü, dakikada bir 39 işlemle sınandı. 480 örneğin
hepsinde aynı kaynak değerleri okundu. Panik görülmedi. Son örnek
ısınmadan 28.810,96 saniye sonra alındı. Tur gecikmesinin ham eğimi
+3,919 ms/dakika, standart hatası 0,846 ms/dakika. Ham eğim
3,384 ms/dakikalık istatistiksel sınırı aşıyor. Konak yükü 21,60
ile 76,22 arasındaydı. Bu yüzden hız kararı ÖLÇÜLEMEDİ. Sessiz bir
konakta aynı deneyi yinelemek gerekiyor. Kaynak ölçümünün yeşil
olması gecikmenin sabit kaldığını göstermez.

## H6 · Kaynak azaldığında

`calistir_hata109` canlı imajda 18, kurulu USB imajının yazma
katmanında iki pencereyi açar. Her pencereyi başlık pikselleriyle,
kapanışını ana terminal bölgesiyle doğrular. Arka plan işi 4 MiB
belleğin her sayfasına yazar. İşin kendi sayfa tablolarıyla birlikte
3.594 çerçeve eksilir ve iş bitince geri gelir. Bu, kullanılabilir
bellekte ölçülmüş bir azalmadır. Ayırıcıyı tüketme sınaması yapılmadı.

Her pencerede geçici dosya silinir. Görüntüleyici, arşiv ve LLVM IR için
açık belgenin kaynağı da silinir. Görüntüleyici aynı pikselleri korur.
Yazma sınırı canlı sistemde sekiz, kurulu sistemde 4.096 sayfadır.
Bir fazla yazma hata döndürür, önceki dosya değişmez. Düzenleyici
kullanıcıya yer açmasını söyler, kapatmayı reddetmek metni korur.
Yeniden kaydedilen metin kabuktan okunur. Diğer pencerelerde
gözlenen yazma hatası kabuk iletisidir.

## H5 ve H7 · Ağ ve çok çekirdek

`calistir_ag109` ile `calistir_arm_ag109` QMP üzerinden hattı
konuk başlamadan kapatır. DHCP isteğini, kirayı yenileme isteğini,
TCP üzerinde GET'i ve gövdenin ilk 16 KiB'ını geçen ACK'i gerçek
paket akışında bekler. Kopmadan sonra DHCP tekrar elle başlatılmaz.
Kısa kesintide TCP yeniden iletebilir. İndirme açık hata döndürürse
sonraki indirme yine tam boyda olmalıdır. Son dosya QEMU kapandıktan
sonra bağımsız FAT okuyucusuyla karşılaştırılır. x86_64 aktarımı 1 MiB,
ARM64 seri kabuğunun 64 KiB akış sınırı için aktarım 60 KiB'tır.

ARM64 için e1000e yolu QEMU virt, `highmem=off`, tek 8086:10d3
ve aygıt ağacındaki düşük ECAM penceresiyle sınırlıdır. Virtio varsa
önceliğini korur. Etkin başka bir PCI bellek aygıtında, farklı BAR
boyunda veya uygun olmayan adreste Intel halkası kurulmaz. QEMU
82574L emülasyonu fiziksel I219 doğrulaması sağlamaz.

`calistir_arm_yanki109` aynı dört vCPU ve iki hesap işiyle AP
beklemesindeki yoklamayı kaldıran imajı ve olağan imajı çalıştırır.
İki ayrı AP'nin iş sayaçları artarken BSP seri girişe yanıt verir.
Geri silme ve komut çıktısı da karşılaştırılır. Ekran ile kayıt
güncellemesi AP dönüşünden sonra yapılır. Ölçüm seri tuş yankısıdır.

## G56 · USB geçişi

`calistir_usb109` tek konuğu yeniden başlatmadan 50 kez Shift
basılıyken klavyeyi çıkarır. QMP portu, konuk HID seçimi ve PS/2
okuma ile yazma konumları ayrı kaydedilir. Her seferinde ilk
`donanim` öncesi halka boştu. Komut yanıtı geldiğinde 16 olay
yazılmış, 15 olay tüketilmişti. Enter bırakması beklerken de istem
görünebildiği için tek başına istem değişimi yeni tuşa hazır
olunduğunu kanıtlamaz. Yeniden takılan klavyede `pwd` ve USB
farede konuk sürecine hareket iletimi her tur doğrulandı.

Özgün sekiz saniyelik “Tüketilen tuş d” belirtisi tekrarlanmadı.
Tabanda zaten seçim ve halka beklemesi vardı. Bu deney kayıp
veya basılı kalan tuş göstermedi, geçmiş olayın konukta mı yoksa
ölçümde mi başladığını kanıtlamadı. G56 açık izlenmeli.

## H7 · Kart sınırı

QEMU 8.2.2 makine listesinde `raspi4b` yok. İki 128 MiB SD imajı
FAT32 denetimi ile geri okumadan geçti. `calistir_rpi` içindeki
dört 32 turluk kuyrukta toplam 657280, kayıp, yinelenen,
sıra hatası ve eksik CPU sıfırdı. Bu sonuç Pi 4 modeli üzerinde
alınmadı. `build/pi4-firmware` bulunmadığından üretilen imajlarda
kart üreticisinin dosyaları eksik. [Kart kılavuzu](../../belgeler/KEMGU_Raspberry_Pi.md)
gereken dosyaları ve kartta izlenecek ilk 20 satırı listeler.

## Ek havuz

G121, D-1079 ile zaten kapatılmış. `calistir_kem_os_x86` kısa
takıma bağlı. QEMU ile 29. kanıt görüldü. QEMU olmayan PATH ile
derleme ve ilk iki kanıt geçti, 3–29'un atlandığı bildirildi.

G73 için `KEMGU_KESINTI_SAYAC=1 make -j1 calistir_x86_bolum_kesinti`
ile 22 FLUSH, iki tohumla 20 kesinti ve 20 kurtarma doğrulandı.
KVM, 41 QMP sorgusunun tamamında kapalıydı. ARM64 konaktaki x86
QEMU sadece TCG sunuyor. Ham toplam 80,40 sn. Açılış ve kurtarma
ortancaları 603,20 ve 720,97 ms. Komuttan NBD kilidine 533,08 ms,
kilitten bildirime 0,054 ms kaydedildi. Sıra denemesinde 19 yazmanın
QMP toplamı 3,79 ms. Bu süreler örtüşüyor. Yük 20'nin üzerindeydi.
KVM ile TCG arasındaki farkın nedeni ÖLÇÜLEMEDİ.

`calistir_arm_ilk109`, 104'ün seri Enter → canlı PID → ilk başlık
ölçümüne QMP'den iki gerçek virtio tuşu ekler. Her tuş için 1280×800
RAMFB'de istem ile yazının birlikte değiştiğini PSF hücrelerinden
doğrular. İlk çizimden sonra olay bekleyen EL0 sürecinde tuşu yollar.
Her kapanışta süreç tablosu ve boş çerçeve sayısı eski değerine
dönmelidir. Her 1 ve 4 vCPU oturumunda 20 açılış ve 40 tuş geçti.
Ölçüm konak saatiyle yapılır ve ekranı okuma maliyetini içerir.
x86 TSC aşamaları ARM üzerinde ölçülmedi. Yük 25,22 ve 25,57
değerlerine ulaştı. Ortanca süreler ÖLÇÜLEMEDİ.

## 1.0 sonrası

Fiziksel kart, gerçek disk ve dış ağ deneyi yapılmadı.
