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

## 2. İmzalı güncelleme paketi

Dalga 41'in Ed25519 ve SHA-256 doğrulaması yeniden kullanıldı. `KEMUPD2`
çekirdek ve kullanıcı ELF'lerinin dosya adlarını, boylarını ve bağımsız
SHA-256 özetlerini imzalı gövdeye bağlar. `tools/guncelleme/paketle.py`
imzalı paketi üretir. Bu bölümde kullanılan geçici yayıncı anahtarı
`build/` altında üretildi.

`make -f tests/drivers/Makefile.drivers dalga51-paket` geçti. Python
üretilen paketi etkin KEMGU kodundan bağımsız açtı. C ve self-host geçerli
paketi, kesik gövdeyi, hatalı dosya özetini, geçersiz adı ve hatalı imzayı
aynı sonuçlarla işledi. Dosya özeti karşılaştırması kaldırıldığında her
iki ikili de üçüncü denetimde çıkış 3 verdi. Ham kayıtlar
`build/dalga51/02-paket.log` ve `02-mutasyon-{kemgu,codegen}.log`.
