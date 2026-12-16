# Sürücü başlatma bekçisi

Açılışta sürücü başlatma başlamadan önce mimarinin monoton saatinden
bir bitiş zamanı hesaplanır. Sürücü, bir sonraki donanım adımından veya
yoklamadan önce bu zamanı denetler. Her donanım protokolünün kendi
bekleme sınırı da geçerlidir. Uzun işlemler aralarında süre denetimi
yapılabilecek adımlara bölünür.

Süre aşımında sürücünün durdurma kancası önce aygıt kesmelerini
maskeler, sonra DMA'yı durdurur ve donanım yazımlarını sıralar.
PCI sürücülerinde bağlayıcı ayrıca bus mastering'i kapatır ve
INTx'i maskeler. İşlem bitmeden DMA çerçeveleri başka bir sahibe
verilmez. Yazma veya okuma yoluna eksik başlatılmış aygıt eklenmez.

Bekçi sürücünün bitini o açılışın kara listesine ekler ve
`SURUCU ZAMAN ASIMI` kaydına sürücünün adını yazar. Açılış diğer
aygıtlarla sürer ve bir sonraki açılış kendi listesini oluşturur.
BIOS/UEFI ayarından alınan kara liste ayrıca uygulanır.

| Sürücü | Sınır | Durdurma kancası |
| --- | --- | --- |
| HDA | Codec keşfi için bir saniye. Reset basamaklarında en çok 10 çekirdek tiki. | INTCTL ile CORB ve RIRB kapatılır. |
| Intel E1000 ailesi | Başlatma döngüsünde 500 ms. Reset durumunun kendi yoklama sınırı var. | Kesme maskesi uygulanır, alım ve gönderim kapatılır. |
| NVMe | Denetleyici ve kuyruklar için 2 saniye. Protokolün hazır ve komut sınırları ayrıca uygulanır. | INTMS ve MSI-X maskelenir, CQ1 vektörü bırakılır, CC.EN temizlenir. |

`dalga48-bekci` hedefi aynı QEMU aygıtlarını normal başlangıçta
ve yanıtsız yazmaç deneyinde sınar. QMP PCI yapılandırmasını ve
denetleyici yazmaçlarını, bağımsız FAT okuyucusu ESP günlüğünü okur.
