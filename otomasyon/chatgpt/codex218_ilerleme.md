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

## 2 • Hasar

09.03 • Eski alanın açılan şeritleri, değişmeyen görev düğmelerini atlama,
ara şeritleri 8 satıra hizalama. Başlığı tutma 122968 → 88 bayt. Sürükleme
hasarı 2275872 → 2197856 bayt (%3,43). İlk bölme aktarımı büyüttü, hizalama
sonrası 1191776 bayt. Bu aşamada sürükleme komut kazancı yok.
Önceki bileştirici üstten alta görünür aralık seçiyor. ARM64 üzerinde
12 RGB eşliği geçti. Açılan şeritleri silen derlenebilir bozma sürüklemede
(96,64) pikselinde kırmızı. Seçici test_tumu önerdi, koşulmadı.

## 3 • Geniş işlemler

09.05 • 100000 rastgele durumda üç işlem, bekçiler ve örtüşme geçti.
Kopya, dolgu, gri yuvarlama bozmaları sırasıyla 51, 52, 53 ile reddedildi.
ARM64 TCG genis.py, aynı yükte 1157902 → 669892, 2494648 → 1079102,
2097159 → 1638409 komut. Seçici yine test_tumu, başlatılmadı.

## 4 • Metin

09.08 • 256 glif satırı deseni ve son görünür sütun, seçimsiz tek satır
kaydırmada kod ve renklerin taşınması. ARM64 belge 18385598 → 15234031,
kaydırma 6935338 → 6077201 komut. 31752 bayt hücre taşındı.
12 RGB eşliği. Ayrı ELF bozmaları yanlış satır kaynağı (138,196), önbellek
isabetinde sıfır en (136,632), boş glif (52,51) noktalarında kırmızı.
Seçici test_tumu önerdi, çalıştırılmadı.

## 5 • Altı uygulama

09.11 • ARM64 43/43 tam ekran RGB ve uygulama durumları geçti.
1000 gerçek girdi ve f999 doğrulandı. Tek geçici ELF'te altı uygulamada
ayrı bozmalar yapıldı. Zorunlu altı ret ve üç devam hatası görüldü.
Seçici test_tumu önerdi, başlatılmadı.

## 6 • Kapı

09.12 • ARM64 ve x86_64 43'er olay ve tam görüntü, 10 komut tavanı,
sunum/alan/son piksel bozmaları, örtülme ve 100000 rastgele durum geçti.
Hazır çekirdek ve önbellekteki kullanıcı ELF'leriyle iki mimari toplam 27,5 sn.
Harita commit sonrası çift desen bildirdi. Mevcut masaustu.kem eşlemeleri
iki şemsiyeyi de içeriyor. Yinelenen satır kaldırıldı.
