# Dalga 109 bulguları

## Kılavuz ile kapıların eşlemesi

`calistir_kurulum` temiz klonda x86 USB üzerinde ilk oturumun 78
komutunu ve komut dizininin 178 yardım sorgusunu okur. ARM64'te aynı
kapı seri kılavuzun üç örneğini ve yedi dosya işlemini sınar.
`calistir_kilavuz` başvuru kılavuzundan 35 girdi, yalın ve araçlı
imajdaki yardım listeleri, ek yardım yanıtları, 11 yönlendirme örneği ve `ileti97`
seçenek örneklerini karşılaştırır. İmajda olmayan komut için doğru
yanıt `HATA bu imajda yok`. Bu yanıt komutun seçeneklerini sınamaz.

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

## 1.0 sonrası

Fiziksel kart, gerçek disk ve dış ağ deneyi yapılmadı.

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
atlanan kapı, 0 tüm parçalar başarılı anlamına gelir. Bir sonraki çalıştırma
kırmızı ve atlananları yeniden dener. Sonuçlar ve tekil günlükler
`build/genis109/<commit>/sonuc.tsv` yanında tutulur. POSIX kilidi iki
koşucunun aynı anda aynı çalışma ağacına yazmasını önler.
