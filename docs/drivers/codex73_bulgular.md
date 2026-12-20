# Dalga 73 bulguları

## Ölçülen davranış

- Standart KEMUPD2 kayıtları ELF içindir. EFI ağ yolu tek kayıt
  bekler. Disk için ayrı KEMGU.RD kullanmak çekirdek güncelleme
  biçimini korudu. Diskte ret oluştuğunda kabuk çalışmayı sürdürdü.
- Dizin üretiminde dosfstools içindeki mkfs.fat gerekir. 64 MiB
  FAT32'nin son sıfırları aktarılmaz. Dolu bölgeler arasındaki boş
  alan aktarım sınırına dahildir. Sınır 16 MiB − 4096 bayttır.
- KEMGU.RD açık içerik taşır. Test PSK'sı ve defter yalnız yalıtılmış
  ağdaki tek deneme içindir. EFI girişi ayrıca güvenilir olmalıdır.
- Aynı FAT imajını geri koymak RAM'deki her kaydı geri alır.
  x86'da EFI açılışta işaretli A kimliğini kalıcı değişken deposunda
  harcar. Bu nedenle seçim yapılmadan kesilen açılışta dahi yeni
  çift gerekir. RAM'de yalnız konak aracının işaretli, ilk kez açılan
  A defteri OTP için kullanılabilir. Kabukta üretilen işaretsiz
  çift bu koşulu karşılamaz.
- Kalıcı liste 64 kimlik tutar. Dolu veya yazılamayan depoda
  OTP reddedilir. UEFI değişkenlerini geri almak, başka makineye
  geçmek veya sanal makineyi eski anlık görüntüsüne döndürmek
  koruma kapsamı dışındadır. İki uçtaki tüm kopyalar kaldırılmalıdır.
- OVMF ve QEMU kullanıldı. Fiziksel G6, Pi, SOL, canlı PXE ve
  gerçek diskler üzerinde sınama yapılmadı.

## Entegrasyon

Dalga 70 ile gelen ortak okuyucunun kalıcı bölüm seçimi ayrıldı.
MAVLink kalıcı bölümü kullanmayı sürdürür. Gizli Hat açıkça seçilen
bölümü kullanır. Dalga 71'in taşıdığı tablolarda ana dal çakışmaları
aynı iki ebeveyni birleştirmiş Dalga 71 sonucu 48d12028 ile çözüldü.
Bu sonuca göre tools/kapi altında Dalga 73 farkı yok.

Derleyici kusuru gözlenmedi. Derleme belleği tavanları değiştirilmedi.

## Son takımın ölçümleri

Paket kapısında kaldırılmış programın hatası algılanınca beklenen
çıktı kaydediliyor, ancak kabuğun sonraki hazır satırı bu kayıttan
sonra gelebiliyordu. Günlükte son fark tam olarak `KABUK_HAZIR`
satırıydı. Bekleme şimdi yalnız son komutun seri aralığındaki hata
ve yeni istem tamamlanınca biter. Önceki koşul kısmi akışı kabul
etti. Yeni koşul tüm eksik önekleri ve hatasız istemi reddetti.
Kapanışın tam eşitlik denetimi korunuyor.

Diğer üç kapı yük altında zaman ölçümü sınırlarını geçti. Aynı takımda
açılış kâhini 1203 saniye sonra sessizliğin sağlanamadığını raporladı.
Ölçümlerden tek başına nedensellik çıkarılamaz. Eşikler, CPU ayarları
ve kâhinlerin yeniden ölçüm politikası değiştirilmedi.
