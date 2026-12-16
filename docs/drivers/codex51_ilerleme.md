# Codex Dalga 51 ilerleme kaydı

## 1. ESP çekirdek yuvaları

Dalga 41'in UEFI ham bölüm yolu ve Dalga 48'in açılış günlüğü incelendi.
`AYAR.TXT`, iki bağımsız ESP kaydı ve UEFI devir bilgisiyle A/B seçimi
kuruldu. Seçim için varsayım, `otomatik` kipte geçerli en büyük sürümü
önce denemek. Elle seçim için `A` ve `B` geçerli.

`make -f tests/drivers/Makefile.drivers dalga51-yuva` iki derleyicide
beşer OVMF açılışını geçti. Bozuk B iki deneme tüketti, üçüncü açılışta
reddedildi. Sağlam B `MASAUSTU` aşamasında iyi oldu ve bir sonraki
açılışta deneme tüketmedi. Bağımsız FAT okuyucu, iki çekirdeğin baytlarını,
kayıtların CRC32'sini ve açılış günlüğünü doğruladı. `fsck.fat -n` ve
sürücü lint kapısı geçti. UEFI kopyasında deneme azaltımı kaldırıldığında
iki derleyicide de B kaydı karşılaştırması kırmızıya düştü.
Ham kayıtlar `build/dalga51/01-yuva-tekrar.log`, `01-lint.log` ve
`01-mutasyon-{kemgu,codegen}.log`.
