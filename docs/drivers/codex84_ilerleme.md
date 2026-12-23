# Dalga 84 ilerleme kaydı

## A · Takım dışı ölçümler

Başlangıç `36287d06`, Dalga 83 sonu `33abe9de`. ARM64 konakta kök ve
sürücü make veritabanlarını ayrı okudum. Kökten erişilmeyen, yalnız
sürücü dosyalarında tarifli 132 `calistir_*` ve ayrıca kaydın bakmadığı
299 `dalgaNN-*` adı çıktı. Her adı ayrı make sürecinde, aynı makinede
eşzamanlı işlerle ölçtüm. GNU time kullanıcı ve sistem sürelerini topladım.
Süreler tek işin süreç ağacına ait, makine yalıtılmış değil.

### Kopyalama ve silme sırasında kabuk belleği

İlk QMP ölçümünde pencere turunda 0, kopyala ve sil adımında +13.152 bayt
gördüm. Bölge dökümündeki yinelenen GUID metinlerini kaldırınca artış 5.184
bayta indi. Sistem ölçümünün FAT FSInfo okumalarını geçici bölgede tutunca
artış 0 oldu. Kullanıcıya yalnız tampon içeriği kopyalanıyor.

- `bash otomasyon/chatgpt/dogrula.sh tests/drivers/disk/kemgu_kimlik_test.kem`
  geçti. Boy, on altı ayrı bayt ve doğru kimlik sınandı. Yalıtılmış kopyada
  son dört baytın karşılaştırması çıkarılınca test 10 ile durdu.
- `make -f Makefile -f tests/drivers/Makefile.drivers dalga47-dayanik-kisa`
  ve `dalga48-dayanik-kisa` geçti. Dört turda kabuk 81.168 ve 81.152 bayt,
  iki blok, 41.292 boş çerçeve. Önceki çekirdekli uzun denemeyi 16. turda
  296.392 baytta sonlandırdım. Düzeltilmiş çekirdekle ayrı ölçüm başlattım.
