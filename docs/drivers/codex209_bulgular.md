# FAT32 yazma yolu

## 1. Değişmez kalıcılık sözleri

Satırlar 39b62c256 sürümüne aittir. ARM yolları runtime/mimari/arm64,
PC yolları test/ornekler altındadır. Burada yerel, yazılabilir FAT32
bölümünü ve başarılı dönüşleri ele alıyoruz. Aygıtın tamamlanma ve
boşaltma sözünü tutması gerekir. Sektör içinde yırtılma kapsam dışıdır.

| Olay | Dönüşteki durum | Kaynak (.kem) |
|---|---|---|
| ARM normal yazma, ekleme | En çok 4096 bayt, sonuç dosyası en çok 65536 bayt. Kirli BPB kopyaları, yeni veri, yeni iki FAT, dizin, eski zincirin bırakılması ve değişen FSInfo, temiz BPB kopyaları sırasıyla tamamlanır. Yazılan her aşama boşaltılır. Başarısızlıkta konum ilerlemez. | kem_fd_hw 296–316, kem_vfs_hw 334–401, 425–464, 532–546 |
| ARM kesik yazma | Hata bağa işlenir. Kirli açılışta zincir taraması ve onarım planının ardından temiz işareti yazılır. | kem_vfs_hw 403–423, 525–544 |
| PC normal yazma, ekleme | Aynı boy sınırları. Kirli işaretinden sonra uygun günlükte veri, günlük gövdesi, etkin başlık, asıl üstveri ve açık başlık sırası korunur. Günlüksüz yolda da aşamalar ayrı boşaltılır. Bağ kirli kalabilir. Tanı yolunun özel veri ve gövde ortak boşaltması normal FD yoluna uygulanmaz. | kem_os_x86_vfs_ortak 278–314, kem_os_x86_kabuk 1202–1327, 1352–1361 |
| Oluşturma, değiştirme, silme | Eski zincir yeni dizin kaydından önce bırakılmaz. Silmede önce dizin kaydı kalkar, ardından iki FAT ve FSInfo yazılır. Kesintide erişilemeyen kümeler veya farklı FAT kopyaları kalabilir. | drivers/fs/fat32_sektor_yaz 249–320, 341–375 |
| Akış | Yazma belleğe gider. Yayın noktası çağrı 89 kip 3'tür. ARM 1 MiB, PC 64 MiB sınırına ve ayırma başarısına bağlıdır. | kem_fd_hw 1014–1046, kem_os_x86_vfs_ortak 2039–2058, 2199–2267, 2304–2333 |
| Kapatma | FD ve geçici kaynaklar bırakılır. Ek boşaltma ya da tamamlanmamış akışı yayınlama sözü yoktur. | kem_fd_hw 818–825, kem_os_x86_vfs_ortak 1913–1923 |
| Eşitleme (54) | ARM VirtIO boşaltma ister. FLUSH özelliği yoksa komut gönderilmeden başarı döner. PC bağlı kirli bölümleri temizler, kesik bağda hata verir. | kem_fd_hw 782–784, kem_vfs_hw 503–506, runtime/kem_virtio_blk 229–236, kem_os_x86_vfs_ortak 460–465, kem_os_x86_kabuk 1145–1157 |
| Yeniden adlandırma | FAT dosyasında hedef kalıcı olduktan sonra kaynak silinir. Arada iki ad birden bulunabilir. İki adı tek işlemde değiştirme garantisi yoktur. | kem_fd_hw 892–897, kem_vfs_hw 627–641, kem_os_x86_kabuk 1653–1670 |

## 3. Maliyet nereden geliyor?

- ARM FD ve PC ksv_yaz küçük bir değişiklik için eski dosyayı okur. Yeni diziyi sıfırlayıp eski içeriği kopyalar, ardından kullanıcı baytlarını üzerine yazar. fsy_veri_kur her sektörü bir daha sıfırlayıp doldurur. Eksik FAT aynası veya FSInfo için plan baştan kurulduğunda bu iş de tekrarlanır. PC tabanında 32 rastgele yazmada yalnız fsy_veri_kur 242.760.320, bayt_sifir_doldur 157.586.096 komut tuttu.
- fsy_dizin eksik bir sonraki sektör için dönerken hazır öneki zaten kopyalamıştı. Bin silmede fsy_sektor_ekle 2.144.968.000 komut tuttu. fsy_duzenle aynı aşama ve LBA için aynı değişikliği döndürür. LFN yuvaları zaten tek dizin yazısıdır. Fakat sonlandırıcı bir sonraki sektörde zaten sıfır olsa da o sektörü plana ekliyordu.
- fsy_tahsis mevcut FSInfo ipucunu FAT'tan doğrulayıp planın yeniden denemelerinde taramayı sürdürür. 128 girdi sınırı aşılınca iki kopyanın sektörleri ana, yedek, ana, yedek biçiminde plana girer. Eski zincirlerin bırakıldığı aşama ayrı tutulmalıdır. PC büyük akışındaki ksa_uzun_yaz (2208–2219) doğru boş sayısı için tabloyu tarar.
- ARM her 512 baytta ayrı istek verir. PC'de bd_koy LRU başındaki kirli sektörü çıkarmak için ara boşaltma yapar (kem_os_x86_blok_ortak 742–754). 32 üstüne yazmada 2276 boşaltma ölçüldü. Aşama boşaltmalarını kaldırmadan, yeni veri için kirli yuva baskısını önlemek mümkün. PC büyük akışında çok sektörlü ksa_disk zaten var.
