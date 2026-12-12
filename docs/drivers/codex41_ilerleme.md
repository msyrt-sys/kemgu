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

## 4 — Kalıcı ayar dosyası

- Kurulu x86 sistem açılışta veri bölümünden `/ayarlar/sistem.cfg` okur. Tuş düzeni, sabit saat farkı, ekran kipi, DHCP/sabit IPv4 ve DNS seçimi doğrulanır. Bozuk alan tüm dosyayı varsayılanlara döndürür ve uyarı verir.
- `make -f tests/drivers/Makefile.drivers dalga41-ayarlar` iki derleyicide ayrıştırıcıyı ve gerçek QEMU'da US tuş dizilimini, +03:00 saat farkını, 800×600 ekran kipini, sabit IPv4 adresini ve DNS seçimini doğruladı. FAT okuyucu SSH ve TLS yollarındaki tanık dosyalarının `/ayarlar` altında olduğunu gördü. Yinelenen anahtarla yeniden açılışta varsayılanlar yüklendi.
- Yinelenen anahtarı kabul eden mutasyon birim kapısında çıkış 4 verdi. Normal günlük `build/dalga41/ayarlar.log`, mutasyon günlüğü `build/dalga41/mut4.log` altında. Lint, kapı-yüzey ve seçici kapısı geçti.

## 5 — Kurulu diskte `/ev` kalıcılığı

- `make -f tests/drivers/Makefile.drivers dalga41-kalici` C ve öz derleyiciyle boş NVMe ve AHCI disklerine kurulum yaptı. USB çıkarıldıktan sonra `/ev` içinde yazılan dosya S5 ile kapatılıp açılan konukta aynı baytları verdi.
- Dört hücrede konuk ve bağımsız FAT okuyucusu SHA-256 değerini `2ed8d234e67e6a713370d5782aa0e65f02d65ccc549758e8f12e0810301d4297` olarak ölçtü. Ana/yedek FAT ve FSInfo eşleşti, sekiz `fsck.fat -n` denetimi temiz çıktı.
- Veriye bir bayt ekleyen C mutasyonu konuk özetinde `659d74ea84d2a670bbf9a77fec8fd065c2b84ee8ae6a04ff06e12a85a2e88ab5` ile yakalandı. Günlükler `build/dalga41/kalici.log` ve `build/dalga41/mut5-c.log` altında.

## Ara tam takım 5

`make -k -j10 --output-sync=target test_tumu_hizli` temiz `fe2b87a4` üzerinde yerel makine ve yapılandırılmış ağ koşucusuyla tamamlandı. Duvar süresi 20 dk 32 sn, birleşik çıkış 0. Zaman raporu 263 ölçülen kapı bildirdi. Yerel disk denetiminde geçici dizin kalmadı. En uzun ölçüm düzenleyici kapısında 12 dk 17 sn sürdü ve süre bütçesi uyarısı verdi. Günlük `build/dalga41/ara5.log`, rapor `build/dalga41/ara5.rapor.txt` altında.

## 6 — FAT32 güç kesintisi

- `make -f tests/drivers/Makefile.drivers dalga41-guc-kes` USB'den gerçekten kurulmuş NVMe'nin bağımsız kopyalarında 100 güç kesintisi uyguladı. C tohumları 410600–410649 ve öz derleyici tohumları 410650–410699. USB, kesinti ve onarım açılışlarında yoktu.
- Tüm konuklar yeniden kabuğa ulaştı. FAT kopyaları, FSInfo, iki temiz bit ve `fsck.fat -n` doğrulandı. Yazılan dosya eski veya tamamlanmış yeni baytlarını verdi ve kardeş dosya değişmedi. İki FAT kopyasına kasıtlı olarak bozuk zincir yazıldığında dosya okuması `HATA fat bozuk zincir` verdi, kardeş dosya okunabildi.
- Etkin günlüğün yeniden oynatılmasını atlayan mutasyon iki derleyicide de FAT kopyası farkı ve 25 sahipsiz küme üretti. Günlükler `build/dalga41/guc-kes.log`, `build/dalga41/mut6-c.log` ve `build/dalga41/mut6-self.log` altında.
