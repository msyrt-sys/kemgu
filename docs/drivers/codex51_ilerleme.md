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

## 3. Ağdan indirme ve deneme yuvası

Kabuk ve otomatik açılan masaüstündeki **Ayarlar → Ağ → Güncelle**, aynı
imzalı paket yolunu çağırır. İndirme RAM'e yapılır. ESP kipinde güncelleme
yalnız sağlıklı yuva çalışırken ve otomatik seçim etkinse başlar. Doğrulama
tamamlanınca önce etkin olmayan yuvanın ELF'leri ve program listesi, en
son deneme kaydı yazılır. Büyük ELF'ler ayrılmış FAT sektörlerine yazılır.
Paket içindeki dosyalar konukta ayrı tamponlara kopyalanmadan doğrulanır.

`dalga51-guncel` ile iki derleyicide kesik HTTP gövdesi, bozuk özet ve
tam dolu ESP disk içeriğini korudu. Sağlam paket ikinci yuvaya yazıldı,
ikinci açılışta iyi sayıldı ve paketle gelen program bu yuvadan çalıştı.
`dalga51-grafik` iki derleyicide bağımsız PSF kâhiniyle adres alanını ve
yeniden başlatma mesajını, FAT okuyucuyla deneme kaydını doğruladı.
Deneme sayısını bire düşüren mutasyon diskteki kayıt denetiminde her iki
derleyicide kırmızıya düştü. Lint geçti. Ham kayıtlar `build/dalga51/03-*`
altında. [Ayarlar ekranı](dalga51_ekranlar/03_guncelle.png)

## 4. M900 güncelleme kılavuzu

Kılavuzda iyi çekirdekten ilk ESP yuvalarını oluşturma, büyük ELF'lere yer
ayırma, imzalı paketi ayrı bir yerel sunum dizininde yayımlama ve yeniden
açılışta yuvayı doğrulama adımları var. Konak aracı `esp_hazirla.py` yalnız
yeni bir çıktı dizini üretir. Uygulanacak ESP kopyası kullanıcıya bırakıldı.

İki derleyicinin ELF'iyle hazırlanan dizinlerde iki yuvanın boyutu,
yayınlanan ayar, uygulama alanları ve CRC32 kayıtları Python kâhiniyle
karşılaştırıldı. Var olan çıktı dizini ve geçersiz uygulama adı reddedildi.
Bir baytı dışarıda bırakan CRC mutasyonu iki yuvada reddedildi. Lint
geçti. Ham kayıtlar `build/dalga51/04-*.log`.
