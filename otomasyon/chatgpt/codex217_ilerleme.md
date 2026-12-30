# Dalga 217 ilerleme

Yerel dal codex/dalga217, görev b8b5622eb (ebeveyn e19e1e199).
30 Aralık 2026, TSİ. Tüm üretilen programlar sinirli.sh kapsamında.
Son paralel koşum eki nedeniyle seçici test_tumu önerdiğinde yalnız
önizleme ve kendi kapıları kullanıldı. Tam, geniş ve dayanıklılık takımı yok.

## 1. İşler

08.55–09.03 · 34 iş, üç boy. build/kemgu --check ve --llvm, Clang -O3
ve Python kâhiniyle 102 tam çıktı eşleşti. İlk denemede bayt girdisini
array('i', bytes) dört baytlık sözcüklere ayırdı. iter ile düzeltildi.
LZ4'te 319 baytlık dizinin kâhini 315'te kesiliyordu. Tekrar üst sınırı
22 oldu. İlk seçim test_tumu. perf erişimi kapalı (paranoid=4).

## 2. Üç dil

09.05 · sinirli.sh python3 -B tests/lig217/lig.py ile 34 × 3 × 4
eşleşti. C11, C++20, C11 -march=native, KEMGU. Tümünde -O3 ve
-ffp-contract=off. Seçim test_tumu. C ve C++ ortak gövdeyi kendi
dizi türleriyle derliyor. C++ öbek, kopyalama ve sıkıştırma sınırı
için standart kitaplığı kullanıyor.

## 3. Ölçüm

09.06 · sinirli.sh python3 -B tests/lig217/olc.py. CPU 19, yük 19,19.
102 satır, dört kol, bir ısınma ve 11 sayaçsız tekrar, ayrı blok sayımı.
Çıktı her tekrarda doğrulandı. Üç büyük süre oranı seyrek 2,61,
fark 2,58, fft 1,59. Seçim test_tumu.
