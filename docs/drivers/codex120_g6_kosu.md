# G6 masaüstü kabul koşusu

Bu tarif imajı yerel olarak hazırlar ve ham seri kaydı değerlendirir. Fiziksel başlatma ve gözlem Claude'a aittir. Kabul imajını ürün olarak dağıtma.

1. Depo kökünde `D120_SUNUCU` değişkenine yetkili PXE sunucusunun IPv4 adresini ver. `make -j2 masa_imaj120 D120_SUNUCU="$D120_SUNUCU" D120_IMAJ=build/g6-kisa` çalıştır. Komut yalnız yeni bir dizine yazar. Sekiz saatlik koşu için farklı dizin ve `D120_DAKIKA=480` kullan. On dakikalık prova değeri `10`.
2. Oluşan `KEMGU.EFI`, `KEMGU.KGU` ve `KEMGU.RD` aynı yayının parçalarıdır. EFI'nin güvendiği tek kullanımlık deneme anahtarı her derlemede değişir. Üçünü birlikte kullan. İç disk veya USB'ye kurulum gerekmez. Mevcut yetkili açılış düzeninde IPv4 PXE ile yalnız bu yayını başlat.
3. Açılıştan önce 115200 8N1 ham seri kaydı başlat. Tek açılışı `gunluk.txt` içine al. Oturum sırasında klavye veya fare kullanma. Fiziksel ekranda masaüstünü, açılıp kapanan pencereleri ve son terminali ayrıca gözle. Kısa koşu için açılış dahil dört dakika ayır. Uzun koşuda son tam turu bekle.
4. `M120 … SON` satırının tamamını aldıktan sonra depo kökünde `tools/kosucu/masa120.py gunluk.txt` çalıştır. Uzun kayıtta `--dakika 480` ekle. Çıkış 0 eşleşme, 1 sağlam iletide yanlış içerik, 2 ölçülemeyen kayıt anlamına gelir. Eksik kaydı yeniden al.

`KEMGU EFI AG IMZA OK`, `RAMDISK kok /ev salt okunur` ve `KABUK_HAZIR` açılış izleridir. `MASAUSTU HAZIR GxY` ürün bildirimidir. Ardından her kabul satırında `M120 sıra ad veri sağlama` gelir. Kısa koşudaki sekiz `gop…` satırı dolgulu RGB/BGR bellek deneyidir. `ilk` ile `don` arasındaki 21 SHA-256 değeri gerçek GOP'tan okunur. `TUR` ve `SON` alanları sırasıyla geçen ms, iç disk yazma çağrısı, USB yazma çağrısı, canlı heap baytı ve boş sayfadır. İki yazma sayacı da sıfır kalmalıdır. Donanımda QMP yoktur. Kayıt fiziksel tuşları veya panelin ışık verdiğini kanıtlamaz.
