# Dalga 218 • Yerel koşum

Taban 5490af7db (ebeveyn e19e1e199), codex/dalga218. Başlangıç 30 Aralık 08.55 TSİ.
VARSAYIM • Son paralel koşum kuralı gereği seçiciyi önce yürütmesiz denetliyorum.
Tam, geniş, dayanıklılık ve fiziksel hedefler çalıştırılmayacak. Tek QEMU, en çok -j2.
Önceden kurulu zincirle, dış bağlantı olmadan çalışıldı.

## 1 • Ölçüm

09.00 • ARM çekirdek açılışı ve iki TCG koşusu geçti. 12 olay × 2 mimari.
QEMU 8.2.2, bir vCPU. x86 ilk denemede nesneler eksikti, X86_KAHIN_ON
nesneleri hazırlandı. İlk açılışta PANIK sözcüğü kabuk öncesindeki sınama
izinde de var. Denetim kabuk işaretinden başlatıldı. İki mimaride aynı alanlar
ve aynı sunum boyları çıktı. Boşta sıfır, listede 1000 girdiden yalnız 512'si.
Seçici henüz eşlenmeyen ölçüm dosyası yüzünden test_tumu önerdi, başlatılmadı.
