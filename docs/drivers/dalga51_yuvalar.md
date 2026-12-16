# ESP çekirdek yuvaları

`/EFI/KEMGU/AYAR.TXT` içindeki `cekirdek_yuvasi=A` veya `cekirdek_yuvasi=B`
ilk bakılacak yuvayı seçer. `cekirdek_yuvasi=otomatik` geçerli kayıtlardaki
en büyük sürümü seçer. `KERN-A.ELF` ve `KERN-B.ELF` aynı dizindedir.
Seçilen yuva açılamazsa UEFI diğer yuvanın iyi kaydını dener. Geçerli
bir ESP çekirdeği bulunamazsa kurulumun başlangıç çekirdeği yüklenir.
Seçim satırı eksikse varsa Dalga 41'in ham A/B disk bölümleri kullanılır.

`YUVA-A.DAT` ve `YUVA-B.DAT` birbirinden bağımsız 512 baytlık kayıtlardır.
Dalga 41 ile aynı `KEMAB41` biçimini kullanırlar. Little-endian sürüm `8`,
ELF boyu `16`, kalan deneme `20`, durum `24` ofsetindedir. Son dört bayt
önceki 508 baytın CRC32 değerini içerir. Yayımlanmış yeni yuvada durum
`1` ve kalan deneme `2` olur. İyi yuva `2`, reddedilen yuva `3` durumundadır.

UEFI deneme sayacını çekirdeğe geçmeden önce diske aktarır. Erken açılış
hatası kayıt kesinleşmeden gerçekleşirse sayaç tüketilmiş kalır. Dalga
48'in `MASAUSTU` aşamasına ulaşan normal açılış, yalnız UEFI'nin bildirdiği
yuva ve sürümün kaydını iyi olarak işaretler. Sayaç sıfırken başlayan
bir sonraki açılış yuvayı reddeder. Seçilen ELF biçim denetiminden
geçemezse aynı açılışta iyi yuva devreye girer.
