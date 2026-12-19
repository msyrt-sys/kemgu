# Dalga 67 · Raspberry Pi

20 Aralık 00.08, Spark aarch64, QEMU 8.2.2 TCG. Görev dfba7f13.
Kurulum af85c634 ile kök Makefile kaydı ayrı yapıldı (Makefile seçimi zorunlu tam takım).
Kapı kayıt ve seçici denetimi geçti. Bölüm kapısı `make calistir_rpi`,
seçici `make test_secili TABAN=<önceki bölüm sonu>`. Saatler İstanbul.
- **1** · C ve self-host ile Pi 3/4, iki memory düğümünde üç bölge, stdout-path, UART, kesme, SD ve bozuk ağaçlar geçti. ranges iptali UART adresinde kırmızı.
- **2** · Kök compatible listesi ve PLATFORM satırları iki derleyicide geçti. Eksik DTB için virt döndürülünce rc=2. Seri komut bölüm 6 ile bağlanacak.
  Seçici a94c591e · 1 hedef, rc=0 · 00.19
- **3** · 0x80000 giriş, BSS ve EL2 → EL1. QMP iki derleyicide 134217728 adresindeki gerçek ağacı okudu. X0 kaydını sıfırlama kırmızı.
  Seçici 927a3b8d · 1 hedef, rc=0 · 00.20
- **4** · C/self, QMP dört CPU, üç release adresi ve MPIDR kaydı doğrulandı. Üçüncü AP atlanınca CPU 3, rc=2.
  Seçici ca78aa96 · 1 hedef, rc=0 · 00.21
- **5** · make rpi_imaj ve paketle QEMU geçti. Yalnız imaj, config.txt ve dosyalar.txt. arm_64bit=0 mutasyonu reddedildi.
  Seçici 3d3cbf4d · 1 hedef, rc=0 · 00.22
