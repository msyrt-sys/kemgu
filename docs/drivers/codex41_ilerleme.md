# Dalga 41 ilerlemesi

## 1 — Boş iç diske kurulum

- `kur nvme0` USB'den açılmış konukta GPT, FAT32 ESP, ELF sistem bölümü ve FAT32 veri bölümü oluşturdu. Açılış diski ve küçük hedef açık hatayla reddedildi. Dolu hedef bu bölümde yazılmadan bırakılıyor.
- `make -f tests/drivers/Makefile.drivers dalga41-kur` x86_64 QEMU/OVMF üzerinde C ve öz derleyiciyle geçti. Konak iki GPT kopyasını ve CRC'lerini, ESP'deki EFI/ELF dosyalarını ve sistem bölümü ELF'sini doğruladı. USB'siz ikincil açılışta kabuk hazır işareti alındı.
- Sistem bölümüne aktarımda ELF'nin ilk baytını sıfırlayan C mutasyonu derlendi ve bağımsız sistem bölümü karşılaştırması başarısız oldu. Temiz kaynakla iki derleyici geçti. Günlükler `build/dalga41/mut1-c.log` ve `build/dalga41/kur-tekkez.log` altında.
- GPT yazımının mevcut kapısı iki derleyicide ve sürücü lint hedefi geçti. LLVM araçları ve mevcut kök derleme hedefleri kullanıldı.

## 2 — Kurulumun yeniden denenmesi

- Hedefte CRC32 korumalı kurulum kaydı ilk kalıcı yazımdır. Yeniden deneme hedef geometrisini ve kaynak ESP kimliğini eşleştirir. ESP, sistem ve veri yazımları kalıcı olduktan sonra iki GPT kopyası, ardından koruyucu MBR yayımlanır.
- `make -f tests/drivers/Makefile.drivers dalga41-kur-saglamlik` C ve öz derleyicide sistem, ESP ve veri aşamalarında QMP `quit` uyguladı. Altı kesintide MBR yayımlanmamıştı. Her yeniden deneme üç bölümü doğrulanabilir durumda bıraktı. Bozuk GPT, EROFS döndüren sanal aygıt ve içinde tanık verisi bulunan disk yazılmadan kaldı.
- Kurulum kaydını sıfırlayan C mutasyonu ilk kesintide kayıt imzası/CRC denetimine takıldı. Normal günlük `build/dalga41/kur-saglamlik.log`, mutasyon günlüğü `build/dalga41/mut2-c.log` altında.

## 3 — Firmware açılış sırası

- ESP, standart `\EFI\BOOT\BOOTX64.EFI` ve üretici yolu `\EFI\KEMGU\KEMGU.EFI` içerir. İlk iç disk açılışında EFI köprüsü kurulum işaretini okur, GPT bölüm kimliğine bağlı bir `Boot####` girdisi ekler ve `BootOrder` başına taşır.
- İki derleyicide USB'siz ilk açılış ve aynı OVMF değişken kopyasıyla USB takılı ikinci açılış iç NVMe diske ulaştı. Konak kâhini `BootOrder`, `Boot####`, bileşen yolu, uç düğümü ve GPT kimliğini değişken dosyasından bağımsız okudu. İkinci açılış değişkeni yeniden yazmadı.
- `BootOrder` yazımını çıkaran EFI mutasyonu derlendi. Konuk kabuğa ulaştı ama kapı beklenen firmware sıra kaydının bulunmadığını bildirdi. Normal günlük `build/dalga41/kur-3.log`, mutasyon günlüğü `build/dalga41/mut3-c.log` altında.
