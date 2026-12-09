# KEMGU-OS karışık yük deneyi

Kısa QEMU kapısı iki derleyiciyle aynı betiği çalıştırır.

```bash
make -f tests/drivers/Makefile.drivers calistir_dalga26_karisik
```

30 dakikalık biçim için süreyi saniye cinsinden verin.

```bash
make -f tests/drivers/Makefile.drivers calistir_dalga26_karisik DALGA26_KARISIK_SANIYE=1800
```

Her tur süreç başlatıp toplar, geçici FAT32 dosyasını oluşturup okur ve
siler, 127.0.0.1 üzerinden TCP bağlantısı kurup kapatır. Kâhin son durumda
canlı heap'i, boş sayfaları, süreç/soket/TCP kayıtlarını ve FAT32 bütünlüğünü
raporlar. C26-011'deki heap büyümesi kısa koşumda da görüldü. 30 dakikalık
kararlılık doğrulaması açık. [Dalga 26 bulguları](../otomasyon/chatgpt/codex26_bulgular.md)
