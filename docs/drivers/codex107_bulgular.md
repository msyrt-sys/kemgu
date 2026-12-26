# Dalga 107 ölçümleri

## A — Ağdan açılan sistem

Q35, TCG, 512 MiB, e1000e, OVMF, GOP 1280×800. Açılış, durdurulmuş
konuğu başlatma ile ilk seri `KABUK_HAZIR` arasındaki konak süresidir.
Önceki imajda yalnız masaüstü vardı. Sonraki imaj ayrıca üç ELF ve iki
betik taşır. Aynı makinedeki tekil sürelerden hızlanma sonucu çıkarılamaz.

| İmaj | KEMGU.RD bayt | Açılış sn |
|---|---:|---:|
| Önce, 8042 kapalı | 2.414.961 | 21,32 |
| Sonra, 8042 kapalı | 3.001.201 | 28,69 |
| Sonra, uzun koşu | 3.001.201 | 21,62 |

İmzalı FAT'ta BIN dizini varsa VFS kökü ve /ev aynı salt okunur bağa
gider. Bağ kaydının yazma hakkı veren kök biti kapalıdır. /ram başka
bir geçici dosya sistemidir. Eski BIN içermeyen imajlarda /mnt/agram
yazılabilir kalır. İmzalı sistemde kısa program adları yalnız /ev/bin
içinde çözülür. USB'den çalıştırma açık yol gerektirir.

Eski çekirdekte aynı USB ELF'i ve DHCP kirasıyla 8042 varken HTTP 200
alındı. `q35,i8042=off` ile seri bekleme döngüsü ağ paketlerini işliyor,
hazır çocuğa dilim vermiyordu. PID 1 sekiz saniye sonra hâlâ hazır,
0 dilim, 0 FD ve 0 soket gösterdi. Bağlantı kapandı. Onarımdan sonra aynı
döngü zamanlayıcıyı da ilerletiyor. İlk dilimden sonra 1 FD ve 1 soket
görüldü. Donanımdaki olayla aynı neden olduğu fiziksel olarak doğrulanmadı.

Aralıksız 33. bağlantı 32 kayıtlı TCP tablosunun TIME_WAIT sınırına
geldi. Kapı her 25 istekten sonra `ag tcp liste` ile kapanışı bekliyor.
200 ayrı bağlantının hiçbiri tekrarlanmıyor. Konak durum satırını,
başlık sırasını, satır sonlarını ve gövdeyi tek bayt dizisiyle denetliyor.
