# Dalga 269 · Yerel koşum

Taban h0/k121 (0cb08bb52), görev e91b625fa. ARM64, 31 Aralık 2026, başlangıç 00.04 TSİ.
Paralel koşum eki gereği bölüm kapıları doğrudan çalıştırıldı. Seçici selfhost/* için test_tumu seçiyor. Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 00.07 · Taban ikilisiyle 264 ret, 264 konum ve kaynak satırı, 40 onarım doğrulandı. İlk puan dağılımı 43 × 4, 26 × 5, 195 × 6. Dört puanlı üç T001 üçüncü bölüme ayrıldı. İlk onarım denemesinde dizi_uzunluk kapsam dışı kaldı, dizi_boyut ile sınandı. NUL satırında gösterilen metin NUL öncesinde bitiyor.
