# Codex Dalga 49 bulguları

## C49-001 — ARM64 bilet devrinde host zamanlayıcı gecikmesi

`calistir_arm_smp_asiri` ilk iki dış yük turunda 20 saniyelik konuk
sınırına ulaştı. Kırmızı koşular 13.157 ve 12.389 işlem yayımladı.
Her ikisinde de toplam sayaç, çekirdek başına yazımların toplamına eşitti.
İlk iki dış turda sırasıyla 3 ve 12 QEMU alt turu başlatıldı. Bu yüzden
77,45 ve 94,53 saniyelik tarif toplamları tek konuğun 20 saniyelik
sınırıyla karşılaştırılamaz.

CPU 10 ve 11 üzerinde iki yük konuğuyla yapılan üç eşli tanı turunun
altısı da 16.384 işlemi ve FIFO sırasını doğruladı. Konuk süreleri
0,116–0,129 saniyeydi. Bir sonraki ölçümde C konuğu ilk saniyede 5.784
işlemden 11. saniyede 12.329 işleme ilerledi. Bekleyen altı bilet vardı
ve saniyelik örneklerde kilit sahibi alanı boştu. Son konuk hatası
sırasında 12.954 işlem tamamlanmıştı ve kayıp yazım sıfırdı. Bu 12
saniyede vCPU başına 20,7–33,4 ms işlemci zamanı ve yaklaşık 12 saniye
koşulabilir bekleme kaydedildi. Konuğun sonraki bilet sahibi konakta
geç çalıştırıldığında FIFO devri yavaşlıyor. İnceleme günlüğü
`build/dalga49/arm/tani.log` altında.

## C49-002 — ESP FAT32 aynaları farklı yazma evrelerinde kalabiliyor

28 kesintiden ikisinde FAT tabloları ayrıştı. Kesinti 37'de dizin
eski zinciri, kesinti 40'ta yeni zinciri gösteriyordu. İki tablo da
dizin girdisinin gösterdiği dosyayı eksiksiz okuyabildi. İlkinde yeni
zincirin ayırma yazımı, ikincisinde eski zincirin boşaltma yazımı iki
ayna arasında kesildi. Diğer kesintilerde kalmış kirli bit, sahipsiz
kümeler ve FSInfo sayacı, ayrı sektörlere yapılan yazımların farklı
zamanlarda tamamlanmasından kaynaklanıyor. Tanı ESP yazma yolu
bu işlemi FAT yeniden yürütme günlüğünü kullanmadan yapıyor.

## C49-003 — ext2 dosya inode'u dolaylı adres bloklarından önce yayımlanıyor

600 KiB değiştirme işleminde altı kesinti okunabilir ancak eksik
baytlı dosya bıraktı. 16. sınırda yeni inode yazıldı. İlk dolaylı adres
bloku 19. sınırda, sonuncusu 22. sınırda yazıldı. Bu aralıkta dosya
inode'u henüz yayımlanmayan blok adreslerini gösteriyordu. Ayrıca grup
ve süperblok sayaçları, blok bit eşlemiyle farklı yazma adımlarına
ayrılıyor. Her iki derleyici de aynı 9 sınırda ext2 denetim bulgusu verdi.

## C49-004 — ARM ağ yalıtımında tarif süresi ve atlama tanısı

Sabit kaynak ağacındaki on yüklü turun make çıkış kodu 0 ve QEMU
başlatma kanıtı vardı. Önceki tarayıcı, başarılı konuk çıktısındaki
bir girdi durumu iletisini bütün kapının atlandığı biçiminde yorumladı.
Yeni koşul harness atlama iletilerini satır başından tanır. Eski
koşul geri konduğunda birim kâhini kırmızı verdi.

Aynı ham kayıtlar yeni kâhinle yeniden değerlendirildi. En uzun
kapı tarifi 58,628 saniye sürdü ve 60 saniyelik bütçenin yüzde 97,7'sini
kullandı. Her turdaki tüm ARM QEMU kayıtlarının süre toplamı en çok
6,140 saniyeydi. Sürenin büyük bölümü konak hazırlığı ve derlemede
geçti. Ham kayıtlar `build/x49/build/dalga49/yuk/tara-wnqepkwr/` altında.

## C49-005 — USB klavyeli HTTP kapanışının tekrar ölçümü

Dalga 48'deki iki farklı USB kapanış belirtisini araştırmak için
e1000 ile yerel HTTP kâhini iki sabit Spark CPU'sunda yeniden koşuldu.
Üç yüklü turun tamamında iki derleyici de geçti. Konak CPU doluluğu
her turda %100, tarif süreleri 147,0–152,6 saniyeydi. Güncel kayıtta
önceki ACK veya FIN durması tekrarlanmadı. USB kipindeki iki eski
belirtinin ortak kökü açık. Ham turlar
`build/dalga49/taslak16/http-zdc1gkz8/` altında.

## C49-006 — HDA varsayılan zamanlayıcısında PCM kaybı

Aynı HDA aygıtı ve alarm imajıyla varsayılan zamanlayıcı ile arka uç
geri çağrısı ayrı koşuldu. Varsayılan kipte C derleyicisinin ikinci
alarmında 2.160 örneğin yalnızca 109'u etkin kaldı. Bu alarmda
QEMU iki DAC taşması, 21–46 ms gecikmiş zamanlayıcı aralıkları ve
4.876,4 PCM RMS farkı kaydetti. Aynı imajın üç bağımsız tekrarında
dalga biçimi geçti. Bir tekrar gecikme ve taşma izine rağmen
eksiksiz kaldı. İki derleyici geri çağrı kipinde 4.320 alarm
örneğini doğruladı ve DAC taşması kaydetmedi. Gecikmenin tek başına
bozukluğa yol açtığı gösterilemedi. Ham WAV ve iz kayıtları
`build/dalga49/taslak16/` altında.
