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
