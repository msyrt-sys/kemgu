# Dalga 104 bulguları

H6 masaüstü ve H7 ARM64 eşliği. Disk, ekran ve süreç ölçümleri yalnız yerel QEMU konuklarına aittir.

## A — Kalıcı ayarlar

`kem_os_vfs_ortak.kem` kişisel ayarı, sistem kayıt biçimlerini, kilidi ve renk hesabını paylaştırıyor. 105 için erişim, pencere, kısayol, ses ve ekran dosyaları aynı sınır denetiminden geçiyor. ARM açılışında tek bir KEMINST işaretli ESP ve etkin FAT32 kökünde `/ayarlar` bulunması gerekiyor. Yönetici sistem ayarını, oturum sahibi kendi ayarını yazıyor. 107 kilit denemeleri ortak. 112 görüntü kanallarını %25–100 aralığında ölçekliyor. Ekran donanımının arka ışığı değişmiyor.

ARM64'te GOP kip değiştirme, x86 güç ve aygıt denetimi, EFI açılış kaydı ve çıkarılabilir USB yönetimi bu yolda desteklenmiyor. Desteklenmeyen donanım isteği -95 döndürüyor. Dört kesinti noktası FAT yazma ve flush sınırlarını sınar. Fiziksel depolama önbelleğindeki kesintiler bu deneyin dışında.

## B — Oturum ve eski işleyiciler

KEMINST işareti, RAMFB, başarılı giriş ve kurulu `/ev/bin/masaustu.elf` birlikteyse ön plan süreci açılıyor. Seri açılış ve ELF bulunmayan eski imajların yolu korunuyor. EL0 masaüstünde dosya, düzenleme, resim, izleyici, klavye, terminal, on pencere, yüz aç-kapat, kilit ve iki açılışlı ekran denetimleri ayrı ayrı sınanıyor.

Silinen eski uygulama satırı **0**. `runtime/mimari/arm64/kem_vfs_hw.kem` içinde `arf_masa_yeni` başlangıcından `arf_png_ciz` öncesine kadar 2.826–5.082 arasında 2.257 satır kaldı. Bu ölçüye ortak kullanılan RAMFB çizim ve virtio girdi yordamları da dahil.

Dalga 102'deki `calistir /ev/bin/bir.ks` işini başlatma ve iki betiği izleyiciden yönetme henüz eş değil. En küçük girdi tek satırlık `echo deneme` dosyası. EL0 terminalindeki `term_baslat` iki boru açıp 70 numaralı ELF başlatma çağrısını kullanıyor. Eski RAMFB yolu aynı metni kabuk betiği olarak yürütüyor. Aynı FAT üzerinde seri kabuk `deneme` yazdı. `masaustu.elf` terminalinde (72, 108) konumundaki PSF hücrelerinde `Program acilamadi` okundu. ELF yolunun desteklemediği senaryo nedeniyle eski kod korundu.

## C — Soket kapsamı

Ortak `ksv_dagit` ağ numaralarını `kv_abi_ag` üzerinden iletiyor. ARM64 sürümü bir dinleme ucu ve aynı anda bir TCP veri akışı taşıyor. Birden çok eşzamanlı istemci kuyruğu ve x86'daki tüm soket seçenekleri bu ölçümün dışında. UDP bu yolda konuk içi 127.0.0.1 adresinde iki ELF arasında çalışıyor. Soket tablosu ve TCP aktarımı mimariye özgü. DNS yerel adı, geri döngü pingi, nc, indir ve sunucu komutları aynı betikte. Dış DNS ve İnternet sınanmadı.

`ag104.py` kullanıcı ağına `restrict=on` koyuyor. Sanal uç 10.0.2.100 üzerinden QEMU'nun çalıştırdığı nc yalnız 127.0.0.1 üzerinde geçici portlara bağlanıyor. Konuk sunucusuna yönlendirme de aynı adreste. ARM'da ayrıca QMP iş ve FD kayıtları okunuyor. Her turda TCP 9124 ve UDP 9123 yeniden bağlanıyor. Dinleyeni sonlandırma ve bekle sonrasında hem açık soket sayısı hem canlı iş sayısı sıfır.

### Kullanıcı programları

`program103_iki_mimari` 74 programın her birini iki hedefte derleyip çıktı ve çıkış kodunu karşılaştırdı. 73 eşleşme ve bir fark var. İki tarafta da aynı hatayı döndüren geçersiz komut satırları da karşılaştırmaya dahil. Zaman aşımı eşleşme sayılmıyor.

| Önceki fark | Uygulanan girdi | Gözlem |
| --- | --- | --- |
| cozumle | NIC kapalı, `--yardim` | İkisi de DNS -2, çıkış 1. Yerel adın başarı yolu ağ kapısında. |
| dosyalar | /ev/veri ve Q | 0 |
| duzenle | /ev/veri/g.txt ve Ctrl+Q | 0 |
| ekranden | Sol üst köşe, ardından 12×7 ve sol düğme | EKRAN_HAZIR, 0 |
| isden | İkinci ELF'ten geri döngüde UDP 9123 | IS HAZIR, arka çıktı, 7 |
| kaynakden | A bas ve bırak | 17 |
| merhaba | `baslat merhaba iki` | İkisi de 2. İlk satır ARM'da `merhaba.elf`, x86'da `/diskler/usb0p2/bin/merhaba.elf`. İkinci satır ikisinde de `iki`. |
| saat | A | 0 |
| sinyal | Arka planda SONLANDIR | Hazır, 15, dönüş, 0 |
| tus | Shift+A, ardından sol köşeli parantez tuşu | Beş aynı olay, 0 |

`merhaba` argv dizisini olduğu gibi basar. ARM'da `av_elf_baslat` sekiz baytlık /ev/bin/ önekini çıkarıyor. x86'da kabuk çözümlenmiş disk yolunu aktarıyor. Dalga 103 ve x86 kabuk testleri kendi yollarını ayrıca doğruluyor. Karşılaştırmada bu alan çıkarılmadı.

## D — Ortak kod ve kalan ayrımlar

`runtime/kem_gorev_cekirdek.kem` içindeki 483–523 aralığı dolu kayıt bulmayı, PID ile aramayı, hazır iş ve boş yuva seçimini, son CPU ile çalışma durumu kaydını ortaklaştırıyor. Kayıtların bellekteki yerleşimi ve yaşam döngüsü hâlâ ayrı. Aşağıdaki aralıklar son kaynaklardaki fiziksel satırlardır.

| Dosya | Satırlar | Kalan iş |
| --- | --- | --- |
| `arm64/kem_surec_hw.kem` | 285–360, 373–416 | BSP hizmeti, işlemci kuyrukları, kilit ve yürütme |
| Aynı | 456–529, 580–632, 676–759 | Çerçeve sahipleri, işaretçi tablosu, yayınlama, kapatma, ELF dilimi |
| `arm64/kem_vfs_hw.kem` | 2516–2525, 5868–6046, 6054–6090 | Arka plan adımı, çocuk, sinyal, ön plan ve ekran sahibi |
| `x86_64/kem_surec_hw.kem` | 76–98, 265–332 | Bitişik kayıtlar, yuva ayırma, süreç ağacı ve ağırlık |
| Aynı | 440–564, 641–819 | Süreç hazırlama, dilim ve sonuç, yakınlık, kilitli kuyruk, iptal ve BSP |

ARM ELF işleri açılış işlemcisinde kalıyor. ARM çok işlemcili gömülü iş kuyruğunda ve x86 SMP kuyruğunda aynı hazır bit seçimi kullanılıyor. Çerçeve sahiplik haritası ve CPU sahipliği ayrı ölçülerdir.

### Masaüstü süreci

`make olcum104_iki_mimari` ile her mimaride aynı oturumda 20 ardışık açılış. İlk süre son seri satır sonundan QMP'de yayımlanan süreç kaydına kadar. İkinci süre aynı başlangıçtan ilk Terminal 1 başlığının PSF piksellerine kadar. Çerçeve sayısı, pencere açıkken ve komut öncesinde okunan boş 4 KiB çerçevelerin farkı. Her çıkıştan sonra ilk değer geri geldi.

| Ölçü | ARM64 KVM ortanca | ARM64 en kötü | x86_64 TCG ortanca | x86_64 en kötü |
| --- | ---: | ---: | ---: | ---: |
| Süreç açılışı (ms) | 59,50 | 77,49 | 227,22 | 690,94 |
| Çerçeve | 867 | 867 | 3.594 | 3.594 |
| İlk pencere (ms) | 80,81 | 102,05 | 687,56 | 1.149,64 |

Konak saati QMP okumasını, ekran örneklemesini ve paylaşımlı makinenin yükünü içeriyor. KVM ve TCG farklı yürütme yöntemleri kullandığından bu değerlerle fiziksel işlemci hızları karşılaştırılamaz.

## Derleyici

Tekrarlanabilir derleyici veya ayırıcı kusuru gözlenmedi. C104 kaydı yok.

## 1.0 sonrası

H6/H7 dışına çıkan özellik eklenmedi. Eski işleyiciler ve yukarıdaki süreç ayrımları 1.0 için açık işlerdir.
