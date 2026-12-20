# İmzalı RAM diski yenileme tasarımı

`ram yenile` henüz kabukta yoktur. Bu tasarım yalnız bağlı bir ağ
diski için geçerlidir. Çalışan oturumdaki sürüm eşik olarak tutulur.
Açılışta sürüm KGU ile aynı olmalıdır. Sonradan yenilemede daha büyük
bir sürüm ve aynı güvenilir yayıncı gerekir.

1. Yazıcıları, açık dosyaları, etkin eşlemeleri, çalışma dizinini ve
   Gizli Hat seçimini denetle. Meşgulse işlemi reddet. Etkin veya
   aday FAT kökünde `gizli` varsa yenileme yerine yeni oturum gerekir.
2. Ayrı ve sınırlı geçici alana indir. KEMRAM1 biçimini, Ed25519
   imzasını, tam gövde boyunu, SHA-256 değerini ve sürümü doğrula.
   FAT32 imajını bağımsız bellekte aç. BPB, FSInfo, FAT kopyaları,
   kök zinciri ve bağlama kaydını yeni tabloda denetle.
3. Bağlama kilidi altında meşguliyet, sürüm ve nesil denetimini
   tekrarla. Yalnız başarıda tablo, nesil ve sürümü birlikte değiştir.
   İki yol aynı bağı kullanmalı. Eski okuyucu kalmadığında eski alanı
   temizle. Yazılar taşınmaz. Her ret yolunda eski sürüm ve baytlar
   olduğu gibi kalmalı. Fiziksel disk veya EFI değişkeni kullanılmaz.

`tests/drivers/uart/dalga73_yenile.py` imzalı test verisiyle sürüm,
imza, bütünlük, meşguliyet, aday kök ve eski nesnenin korunmasını
modeller. Kilit yarışını, gerçek TFTP kesintisini ve bellek tükenmesini
uygulama geldiğinde QEMU'da ayrıca sınamak gerekir.
