# Dalga 80 · H5 bulguları

## Sınırlar ve gözlemler

- **C80-001** · Bir aygıtın yazma izni bağlama kipinden bağımsız olmalı.
  Kurulum, günlük kurtarma ve doğrudan DMA dosya sistemi kuralını
  atlayabiliyor. [Envanter](codex80_yazma_yollari.md) ve aralık deneyi
  bu yüzden son fiziksel LBA'yı da denetliyor. Boş veya yabancı iç diske
  kurulum ve ESP güncellemesi eskisi gibi yazamaz. USB ve RAM değişmedi.
- **C80-002** · 36 MiB imajda FAT biçimlendirmesi varsayılan geometriyle
  31 sektör kısa çıktı. 1/1 geometriyle son sektör ve tüm kümeler
  sınanabildi. 4096 bayt sektör desteklenmiyor. NVMe Identify sonrasında
  sıfır yazma ve seri ret ölçüldü.
- **C80-003** · NVMe için QMP flush_operations tek başına yetersiz.
  Yerel NBD yazma önbelleği ve NVMe izi her iki derleyicide aynı 11
  grubu gösterdi. Tohumlu örnekleme tekrarlı. 200 öldürme, 200 farklı
  yazma sırası anlamına gelmez. Sonuç yalnız kısa FAT32 işlemi, NVMe ve
  FLUSH sözleşmesine uyan aygıt modeli için geçerlidir.
- **C80-004** · USB takma sırasında geçici bellek 65.584 baytlık
  adımlarla artıyor. İlk tahliye sonrası ve 100 tur sonra eş evrede
  serbest liste düşülünce fark 0. Gerçek USB portu, uyku ve güç
  kesintisi denenmedi. Bileşik aygıt ve kimlikli fare kayıttan sınandı.

## Sahibinin kararı gereken işlem

Bu dalda gerçek bir disk seçilmedi. Fiziksel bölüm açma izni yok.
[İmaj aracı](codex80_bolum.md) gerçek diskleri reddeder ve bu iş için
kullanılmamalıdır. İleride sahibinin açık kararıyla yapılabilecek plan şu
sırayı izler.

1. Sahibi hedef disk kimliğini, ayrılacak boş aralığı ve boyu belirler.
   Bağımsız tam yedek ve iki GPT'nin kurtarma kopyası alınır. Geri yükleme
   ayrı bir kopyada sınanır. 512 bayt mantıksal sektör, sağlıklı çift GPT
   ve ayrılmamış alan yoksa durulur. Mevcut dosya sistemi küçültülmez.
2. Çevrimdışı kopyada bölüm planı ve diğer bölümlerin özetleri doğrulanır.
   Çakışma, yanlış disk, hibrit tablo, bozuk yedek veya farklı GUID sonucu
   reddettirir. CRC kasıtlı olarak yeniden yazılmış bir tabloyu doğrulayamaz.
3. Ayrı onay ve gözetimle güvenilir bir bölüm yöneticisi yalnız yeni
   aralığı ayırır. [Başlık ve veri yerleşimi](codex80_bolum.md) korunur.
   İlk sektör kimliğe aittir. FAT32 ikinci sektörden başlar. Bölümün
   tamamını biçimlendirmek imzayı siler. Önce salt okunur geri okuma,
   iki tablo karşılaştırması, diğer bölüm ve boşluk özetleri gerekir.
4. Hata veya elektrik kesintisinde yazmalar durdurulur. Kurtarma
   ortamından eski GPT çiftine ve kaydedilmiş özetlere dönülür.
   Tek başına bölüm girdisini silmek üzerine yazılmış veriyi kurtarmaz.
   Özet farkı varsa tam yedek geri yüklenir ve yeniden doğrulanır.

## 1.0 sonrası

4096 bayt mantıksal sektör, fiziksel güç kesintisi düzeneği ve
genel HID alan eşleme desteği ayrı değerlendirme gerektirir.

## Önerilen LOOP metni

H5 ortak disk için x86 QEMU'da KEMGU GPT kimliği, başlık ve aralık
denetimi var. C ve self ile NVMe ve AHCI ortak imajı, NVMe üzerinde
200 kesinti, xHCI'de 100'er tur sınandı. Fiziksel disk kararı sahibinde.
Gerçek makineye geçmeden önce yedek ve geri dönüş provası gerekiyor.

## Eski deneylerin uyarlanması

**C80-005** · USB çıkarma deneyinde yabancı NVMe /ev bölümüne otomatik
geçmiş kaydı reddedilince kabuk temiz kapanamadı. /ev okunabilir kalıyor.
Otomatik günlük ve ESP tanısı yazılabilir alanı önceden soruyor. Eski USB
testinde iki derleyicide de S5 ve sıfır beklenmedik ret doğrulandı.

**C80-006** · Bazı ağ ve dosya sınamaları geçmişte normal FAT bölümüne
kullanıcı onayıyla yazıyordu. Yeniden üretmek için sıradan DATA türünde
bir GPT imajında `bagla --yazilabilir nvme0p1` verilir. 2048 başlangıcında
C ve self seri çıktısı `BOLUM RET nvme0 lba=2054 adet=1` ardından
`HATA ic disk salt okunur`. Yazma gereken testler artık açıkça KEMGU
fikstürü istiyor. MBR iç diskinde reddi, tüm imaj özetini ve RAM'e
yazıp geri okumayı denetliyoruz. USB MBR yazımı sürüyor.
