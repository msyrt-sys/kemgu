# Dalga 162 çalışma günlüğü

Taban `c81b64986`, dal `codex/dalga162`. Başlangıç 29 Aralık 2026 09.53 (+03).
Makine ARM64. Derleyici ve clang yerel. Kitap 01, 02, 03, 05–07, 09–11, 16 ile
dil tanımının ilgili kuralları ve yerleşik imzaları kullanıldı.

## 1–4 · Program, ilk deneme, kâhin ve iyileştirme

Bu dört ölçüm aynı program üzerinde yapıldı. Her grup için önce kaynak ve
beklenen değerler yazıldı. İlk tip ve LLVM günlükleri `build/g162/*.first`
altında saklandı. Deneme aracı yalnız tamamlanan grubu ölçtü. 40 program
zorunluluğu olan son kapı tüm grupları baştan derler.

- 09.58 · İlk 10 program ve bunların tek dosyalı eşleri, 42 girdi, 168 koşum geçti.
  İlk denemede ret yok. Hesap defteri, takvim, matris, çizge, öncelik kuyruğu,
  ifade, sanal makine, iki sıralama, kesir ve gişe benzetimi.
- 10.00 · İkinci 10 program, 40 girdi, 80 koşum geçti. İki farklı tipin aynı kapta
  ayrı örneklenmesi, iki tarifeye aynı özellik sınırı, yakalamalı kapanışlar, görev,
  kanal, tek kullanım, Türkçe sözcükler, sarma, büyük sayı, sıkıştırma ve CSV dönüşümü.
  37 milyar değeriyle daralma, 12 tekrar ile çok haneli uzunluk denetlendi. İlk ret yok.
- 10.02 · Üçüncü 10 program, 47 girdi, 94 koşum geçti. Dosya, anahtarlı depo,
  üçtaş, ayraç çözümü, para paylaşımı, turnike, düzenleme uzaklığı, genel arama,
  çokgen alanı ve zaman aralıkları. Turnikede üç fazladan noktalı virgül P352
  verdi. İlk kopyayla fark yalnız bu üç karakter. Düzeltilen grupta ret yok.
- 10.04 · Son 10 program, 46 girdi, 92 koşum geçti. Para üstü, ses süzgeci,
  bit maskesi, denge, su hacmi, üç ulaşım tipi, özyineli ağaç, genel halka,
  asansör ve ızgara. İlk ret yok. Toplam 175 farklı program-girdi çifti,
  10 ayrı model dosyası. Ortak yardımcı hariç program başına 100–119 satır.
