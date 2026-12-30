# Dalga 212 · FAT32 dizinleri

Taban 68fde2000, görev a35e245ff. Başlangıç 04.36 TSİ. Koşum tek QEMU,
make -j1 (konak nesneleri -j2). Her bölümde seçiciye sabit taban verildi.
Seçim tam takımsa paralel ek gereği çalıştırılmadı.

1. 04.41 · ARM ve PC taban imajları, TCG + QMP ve yazıcıdaki sektör
   kopyaları. İki konukta 9/9 yük ve bağımsız içerik kontrolü geçti.
   Bin silme 34.004 / 16.012 okuma, 53.747.712 / 53.747.200 bayt.
   Dalga 209 ARM ve Linux uçlarında nanosaniye raporluyor. Yeni pencerede
   TCG ile ölçülüyor. Seçim test_tumu.

2. 04.44 · Düz imaj ile sektör görünümü 100.000/100.000 eşit.
   Sınırda LFN ve başlangıç yuvasını sıfırlayan iki ayrı derleme
   57722682 tohumu, kod 6 ile reddedildi. Altı FAT32 testi (sektor,
   sektor_yaz, dizin, lfn, harf, oku), ARM 42/42 ve kısa 9 yük geçti.
   Liste 7.528.256 → 6.179.188 komut. Linux 9/9 geçti. Seçim test_tumu.

3. Codex kotası bitti. Kalanı Claude tamamladı: yarım önbellek değişikliği
   düzeltildi (toplu veri okumaları dizin sektörlerini atıyordu), arama ve
   toplu istek yazıldı, mkdir farkı ölçüldü, kapı kuruldu. Sonuçlar
   [bulgularda](../../docs/drivers/codex212_bulgular.md).
