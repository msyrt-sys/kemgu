# Dalga 212 · FAT32 dizinleri

Taban 68fde2000, görev a35e245ff. Başlangıç 04.36 TSİ. Koşum tek QEMU,
make -j1 (konak nesneleri -j2). Her bölümde seçiciye sabit taban verildi.
Seçim tam takımsa paralel ek gereği çalıştırılmadı.

1. 04.41 · ARM ve PC taban imajları, TCG + QMP ve yazıcıdaki sektör
   kopyaları. İki konukta 9/9 yük ve bağımsız içerik kontrolü geçti.
   Bin silme 34.004 / 16.012 okuma, 53.747.712 / 53.747.200 bayt.
   Dalga 209 ARM ve Linux uçlarında nanosaniye raporluyor. Yeni pencerede
   TCG ile ölçülüyor. Seçim test_tumu.
