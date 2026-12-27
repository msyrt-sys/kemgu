# Dalga 109 bulguları

## Kılavuz ile kapıların eşlemesi

`calistir_kurulum` temiz klonda x86 USB üzerinde ilk oturumun 78
komutunu ve komut dizininin 178 yardım sorgusunu okur. ARM64'te aynı
kapı seri kılavuzun üç örneğini ve yedi dosya işlemini sınar.
`calistir_kilavuz` başvuru kılavuzundan 35 girdi, yalın ve araçlı
imajdaki yardım listeleri, on bir ek yardım yanıtı ve `ileti97`
seçenek örneklerini karşılaştırır. İmajda olmayan komut için doğru
yanıt `HATA bu imajda yok`. Bu yanıt komutun seçeneklerini sınamaz.

İki örnek imajda da kurulu olmayanlar aşağıdadır. Listeyi ikinci imajın
gerçek yardım adlarıyla karşılaştıran kapı her koşumda yeniden yazar.

`bas ciz daha diff dosyalar duzenle fark goster guven head herbiri hesap
hesapla indir kedi kelime_avi kemgu kilitle merhaba nc notlar paket ping
resim sohbet ssh ssh-anahtar sunucu tablo tee tekil teshis tftp tls uniq
wc yilan`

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
