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
\`build/dalga49/arm/tani.log\` altında.
