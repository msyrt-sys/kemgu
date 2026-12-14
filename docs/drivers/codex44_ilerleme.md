# Dalga 44 ilerleme kaydı

Ölçüm konağı Spark (`spark-3be1`, ARM64), x86_64 konuklar QEMU 8.2.2 TCG ve OVMF ile açıldı.

## 1 — Intel HDA denetleyicisi

- PCI sınıfı 04:03:00 üzerinden denetleyici bulunuyor. Sürücü 256 girişli CORB ve RIRB halkalarını kuruyor, codec işlev gruplarıyla widget bağlantılarını okuyor ve analog stereo dönüştürücüye giden yolu seçiyor.
- `make -f tests/drivers/Makefile.drivers dalga44-hda` C ve öz derleyiciyle aynı sonuçları verdi. QMP kayıt ve DMA dökümlerinde `hda-output` codec `1af40012` (9 yanıt) ve `hda-duplex` codec `1af40022` (14 yanıt) için çıkış yolu 3 → 2. Denetleyici yokken ve codec takılı değilken kabuk normal komut işledi.
- Çıkış pininin widget türünü 4'ten 5'e çeviren mutasyon iki derleyicide de ELF üretti. DMA yanıtları geldiği halde beklenen çıkış yolu kayboldu ve QEMU kapısı kırmızı döndü. Kaynak geri alındı. Ham günlükler `build/dalga44/hda-ikinci.log`, `hda-mut-kemgu.log` ve `hda-mut-codegen.log`. Sürücü lint kapısı geçti.
