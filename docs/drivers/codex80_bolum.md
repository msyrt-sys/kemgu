# KEMGU veri bölümü

Tür GUID'i `9A601CA3-37DD-5890-B72D-64972F96F29D`. Python'da
`uuid.uuid5(uuid.NAMESPACE_DNS, 'kemgu.os.h5.partition')` ile üretildi.
Bu bir biçim kimliğidir. CRC kazara bozulmayı gösterir. İmajı ve iki
GPT'yi baştan yazabilen bir tarafın kimliği bu yolla doğrulanamaz.

| İlk sektör ofseti | Uzunluk | İçerik |
|---|---|---|
| 0 | 8 | ASCII KEMGU801 |
| 8 | 16 | GPT disk GUID'i, diskteki bayt sırasıyla |
| 24 | 16 | GPT bölüm GUID'i, diskteki bayt sırasıyla |
| 40 | 8 | İlk LBA, küçük uçlu |
| 48 | 8 | Son LBA dahil, küçük uçlu |
| 56 | 452 | Ayrılmış, üretici sıfırlar |
| 508 | 4 | İlk 508 baytın CRC32 değeri, küçük uçlu |

512 bayt sektör, koruyucu MBR, GPT 1.0, iki tutarlı tablo ve tam bir
KEMGU girdisi gerekir. İzin ve FAT32 kökü ikinci sektörde başlar.
Örnek yol `/diskler/nvme0p4`. İki kopyadan biri bozuksa yedeği seçerek
yazmak yasaktır. Dosya sistemi günlük denetimi başarısız olursa izin kapanır.

Yalnız çalışmayan bir QEMU'nun önceden yedeklenmiş imajında
`python3 tools/disk/kemgu_bolum.py build/ortak.img --mib 36` çalıştırılır.
Araç en az 36 MiB, 1 MiB hizalı aralık, 128 × 128 bayt girdi ve
disk sonunda yedek tablo ister. Açılacak dosya normal, tek bağlantılı
ve build altında olmalıdır. Başlık ve FAT32, yedek tablo, birincil tablo
sırasıyla kalıcılaştırılır. Kesinti iki tabloyu farklı bırakabilir.
Bu durumda imaj yedekten geri getirilmelidir.

## Kalıcılık ve sayaçlar

`bolum durum` bağlı her bölümün yolunu, bölüm GUID'ini ve FSInfo boş/dolu
küme sayısını gösterir. Alt satır bütün iç disklerin açılıştan beri kabul ve
ret toplamını verir. Son boşaltma başarılı FLUSH sırasındaki kabul sayısıdır.
Başlangıç değeri 0, başarısızlık değeri -1. `sync` süreç eşitlemesiyle aynı
kd_sync işlevini çağırır. Donanım kabulünde bölüm yoksa her iki sayaç 0
olmalıdır. Yazma ölçümü yoksa sonuç ÖLÇÜLMEDİ kalır.

Kısa FAT32 işlemlerinde günlük 8. göreli sektörde, yeniden yürütme verisi
9–31 arasındadır. Testteki ikinci dosyanın işlem sırası veri, günlük
görüntüleri, etkin başlık, iki FAT, dizin, FSInfo ve açık başlık şeklindedir.
Her grup kalıcılaştırılır. Etkin başlık kalıcıysa açılış yarım kalan meta
veriyi yeniden yürütür. Bu noktadan önce kesilen yeni dosya görünmez.
Deney bir sektörün fiziksel olarak parçalanmasını veya 23 kayıtlık günlüğü
aşan işlemleri kapsamaz.

## Dosyalar penceresi

Diskler sütununda doğrulanmış ve yazılabilir bölümler `KEMGU %2` gibi
görünür. Tıklanınca başlıkta gerçek bağlama yolu görünür. Dizin açıldığında
ve USB listesi yenilendiğinde yüzde de yenilenir. `%?` işareti FAT32
FSInfo sayacının okunamadığını veya geçersiz olduğunu belirtir.

Sistem ölçümü çağrısının 472 baytlık biçiminde ilk 216 bayt korunur.
Devamında en çok sekiz kayıt bulunur. Her kayıt 24 baytlık sıfırla
sonlandırılan bağlama yolu ve 64 bit işaretli doluluk yüzdesi içerir.
Boş yol listenin sonudur. Yüzde, kullanılan veri kümelerinin toplam veri
kümelerine oranının aşağı yuvarlanmasıyla elde edilir. Bilinmeyen değer
-1'dir. Sığmayan yollar ve ek kayıtlar eski adlarıyla görünür.
