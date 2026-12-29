# H0 · Üretilen programın C karşısındaki hızı

29 Aralık 2026 · Cortex-X925 (CPU 19), Linux AArch64, Clang 18.1.3.
Üç koşunun en düşük kullanıcı süresi ms. **C** düz `-O2`, **G** aynı C'ye
elle indis denetimi ve `-fwrapv` eklenmiş biçim, **K** KEMGU LLVM + `-O2`.
K/C, C'ye uzaklığı ölçer. K/G, bu iki güvence eşlendikten sonra kalan farkı gösterir.
1'in altı KEMGU lehine. [Örnekler, yayılım, RSS ve ikili boyu](codex172_olcum.tsv).

| İş | C | G | K | K/C | K/G | Ölçülen yol |
|---|---:|---:|---:|---:|---:|---|
| Tamsayı döngüsü | 75.28 | 75.57 | 75.75 | 1.01 | 1.00 | Park–Miller, 64 bit kalan |
| Özyineleme | 63.37 | 61.76 | 517.80 | 8.17 | 8.38 | Her fib çağrısına bölge |
| Bit işlemleri | 76.86 | 76.57 | 73.80 | 0.96 | 0.96 | Üç kaydırma ve XOR |
| Elek | 71.57 | 75.09 | 106.94 | 1.49 | 1.42 | Ekleme ve indis dalları |
| Matris | 74.77 | 89.27 | 458.72 | 6.14 | 5.14 | İç döngü skaler, üç indis |
| Hızlı sıralama | 72.22 | 73.40 | 106.78 | 1.48 | 1.45 | Bölümlemede dizi yardımcıları |
| İkili arama | 77.77 | 96.12 | 95.87 | 1.23 | 1.00 | Denetimli C ile yakın |
| Yapı dizisi | 71.28 | 73.64 | 481.49 | 6.76 | 6.54 | Öğe genişliği ve indis dalları |
| İç içe yapı | 72.28 | 71.67 | 453.67 | 6.28 | 6.33 | Aynı dallar, aynı yerleşim |
| Bağlı liste | 73.26 | 76.79 | 81.44 | 1.11 | 1.06 | Dizinle bağlı 8192 düğüm |
| Karma tablo | 71.67 | 72.75 | 124.34 | 1.73 | 1.71 | Yoklama dalları, işaretli kalan |
| Birleştirme | 80.33 | 79.43 | 74.54 | 0.93 | 0.94 | Bölgeye ayrılan metinler |
| Metin tarama | 173.40 | 167.30 | 78.83 | 0.45 | 0.47 | Önbellekli bayt erişimi |
| Sayı ↔ metin | 120.78 | 119.62 | 73.99 | 0.61 | 0.62 | Kısa sayı yolu, yüksek RSS |
| JSON altkümesi | 82.22 | 91.68 | 113.75 | 1.38 | 1.24 | Bayt erişiminde ikinci sınır |
| Seçimlik ve sonuç | 80.96 | 82.46 | 89.53 | 1.11 | 1.09 | İki etiket, üç dönüş yolu |
| Durum makinesi | 77.16 | 77.92 | 77.89 | 1.01 | 1.00 | Dört eşleşme dalı |
| Genel kap | 77.43 | 78.54 | 83.67 | 1.08 | 1.07 | Özelleşen değiş tokuş |
| Kapanış | 80.27 | 80.87 | 85.32 | 1.06 | 1.06 | Yakalanan sabit |
| SHA-256 | 86.59 | 90.71 | 89.03 | 1.03 | 0.98 | Dört bayt, 64 tur, zincirli |
| Dosya okuma | 77.37 | 80.97 | 85.21 | 1.10 | 1.05 | 8 KiB okuma ve sağlama |
| Görev ve kanal | 95.76 | 92.31 | 107.92 | 1.13 | 1.17 | 1024 gözlü FIFO, tek CPU |

[IR karşı deneyleri, maliyet sırası ve yeniden ölçüm](codex172_bulgular.md).
Sayı dönüşümünde düşük kullanıcı süresine karşın K yaklaşık 142 MiB,
C yaklaşık 1,3 MiB tepe bellek kullandı. Sistem süresi oranlara dahil değil.
