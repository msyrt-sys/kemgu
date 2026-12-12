# Dalga 41 ilerlemesi

## 1 — Boş iç diske kurulum

- `kur nvme0` USB'den açılmış konukta GPT, FAT32 ESP, ELF sistem bölümü ve FAT32 veri bölümü oluşturdu. Açılış diski ve küçük hedef açık hatayla reddedildi. Dolu hedef bu bölümde yazılmadan bırakılıyor.
- `make -f tests/drivers/Makefile.drivers dalga41-kur` x86_64 QEMU/OVMF üzerinde C ve öz derleyiciyle geçti. Konak iki GPT kopyasını ve CRC'lerini, ESP'deki EFI/ELF dosyalarını ve sistem bölümü ELF'sini doğruladı. USB'siz ikincil açılışta kabuk hazır işareti alındı.
- Sistem bölümüne aktarımda ELF'nin ilk baytını sıfırlayan C mutasyonu derlendi ve bağımsız sistem bölümü karşılaştırması başarısız oldu. Temiz kaynakla iki derleyici geçti. Günlükler `build/dalga41/mut1-c.log` ve `build/dalga41/kur-tekkez.log` altında.
- GPT yazımının mevcut kapısı iki derleyicide ve sürücü lint hedefi geçti. LLVM araçları ve mevcut kök derleme hedefleri kullanıldı.
