# Dalga 44 ilerleme kaydı

Ölçüm konağı Spark (`spark-3be1`, ARM64), x86_64 konuklar QEMU 8.2.2 TCG ve OVMF ile açıldı.

## 1 — Intel HDA denetleyicisi

- PCI sınıfı 04:03:00 üzerinden denetleyici bulunuyor. Sürücü 256 girişli CORB ve RIRB halkalarını kuruyor, codec işlev gruplarıyla widget bağlantılarını okuyor ve analog stereo dönüştürücüye giden yolu seçiyor.
- `make -f tests/drivers/Makefile.drivers dalga44-hda` C ve öz derleyiciyle aynı sonuçları verdi. QMP kayıt ve DMA dökümlerinde `hda-output` codec `1af40012` (9 yanıt) ve `hda-duplex` codec `1af40022` (14 yanıt) için çıkış yolu 3 → 2. Denetleyici yokken ve codec takılı değilken kabuk normal komut işledi.
- Çıkış pininin widget türünü 4'ten 5'e çeviren mutasyon iki derleyicide de ELF üretti. DMA yanıtları geldiği halde beklenen çıkış yolu kayboldu ve QEMU kapısı kırmızı döndü. Kaynak geri alındı. Ham günlükler `build/dalga44/hda-ikinci.log`, `hda-mut-kemgu.log` ve `hda-mut-codegen.log`. Sürücü lint kapısı geçti.

## 2 — Kesme tabanlı HDA PCM

- 48 kHz, 16 bit stereo akış dört BDL yuvasında dönüyor. MSI tamamlanmasıyla sürücü tüketilmiş yuvayı yeniden dolduruyor. HDA'nın kullanılamadığı durumlarda mevcut AC97 yolu kullanılabiliyor.
- `make -f tests/drivers/Makefile.drivers dalga44-pcm` iki derleyicide geçti. QEMU WAV dosyasındaki farklı sol ve sağ kanallarda 23.968 çerçeve karşılaştırıldı. Sabit gecikme hizalaması iki derleyicide de 0, RMS ve en büyük örnek farkı 0. Kapının sınırları RMS 32 ve tepe 128 örnek birimi. Bozuk WAV ve codec yokluğu açık hata üretti. QMP durdurulmuş akışı ve 0x11 biçim değerini doğruladı.
- İki derleyicide derlenen, sağ kanalı soldan alan mutasyonda RMS 4.459,79 ve tepe fark 12.770 oldu. Mevcut AC97 QEMU sınaması iki derleyicide de 7.000 genlik ve sıfır kare hata ölçtü. Günlükler `build/dalga44/pcm-son.log`, `pcm-mut-*.log` ve `ac97-*.log`.

## 3 — Masaüstü sesi

- Dosyalar, WAV açma isteğini çekirdeğin ses kuyruğuna aktarır. Görev çubuğunda düzey, sessiz ve bildirim sesi ayarlanır. Kurulu oturum `/ayarlar/ses` kaydını kullanır. [QEMU örneği](dalga44_ekranlar/03_masa_sesi.png)
- `make -f tests/drivers/Makefile.drivers dalga44-masa-ses` iki derleyicide çubuk piksellerini, Dosyalar'dan %70 düzeyde stereo WAV'ı, sessiz kipini, bildirim tonunun açılıp kapanmasını, FAT kaydını, yeniden açılışı ve ses aygıtı yokken simgenin gizlenmesini doğruladı.
- Kayıt çağrısının uzunluğunu 3 yerine 2 gönderen mutasyon iki derleyicide de grafik ELF üretti ve FAT kâhininde kaydın bulunamamasıyla yakalandı. ABI ve sürücü lint kapıları geçti. Günlükler `build/dalga44/masa-ses-son.log` ve `masa-ses-mut-*.log`.
