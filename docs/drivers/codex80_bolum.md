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
