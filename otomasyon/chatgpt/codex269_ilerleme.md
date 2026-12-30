# Dalga 269 · Yerel koşum

Taban h0/k121 (0cb08bb52), görev e91b625fa. ARM64, 31 Aralık 2026, başlangıç 00.04 TSİ.
Paralel koşum eki gereği bölüm kapıları doğrudan çalıştırıldı. Seçici selfhost/* için test_tumu seçiyor. Tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 00.07 · Taban ikilisiyle 264 ret, 264 konum ve kaynak satırı, 40 onarım doğrulandı. İlk puan dağılımı 43 × 4, 26 × 5, 195 × 6. Dört puanlı üç T001 üçüncü bölüme ayrıldı. İlk onarım denemesinde dizi_uzunluk kapsam dışı kaldı, dizi_boyut ile sınandı. NUL satırında gösterilen metin NUL öncesinde bitiyor.

2. 00.10 · Eski kurucudan -O0 adayla 40/40 ipucu ve 40/40 onarım, 264/264 konum. İlk geçiş 39/40 idi, adas-ret iç adını düzelttim. Aynı test tabanda 0/40. Tani136 37 ek program ve 256 kılavuzu 10/10 geçti. Bozmalar kapanış kapısında birlikte sınanıyor.

3. 00.11 · Üç eksik T001 ile çift noktalı desen düzeldi. 239'da 15 ikinci konum. Altı ek çiftte tip ve bildirim 0/6 → 6/6, üç kipte kod/konum ve onarımların IR üretimi doğrulandı. 256'nın 11 çifti geçti.

4. 00.12 · Yedi ad onarımı 0/7 → 7/7, beş belirsiz veya kısa ad önerisiz. Tani136 geçti. Kurulumda aynı yanlıştan doğan T017 ve T012 dökümde korunuyor.

5. 00.13 · İki hata zincirinde tam başlık sayısı 4 → 2 ve 2 → 1. Döküm 4 ve 2 satır. İlgisiz T002 ve başka bir eksik alanın T012'si korundu. 264 ret aynı puanda.

6. 00.14 · 60 saniye sınırındaki kapı tabanda B32 ile kırmızı (rc 1). Geçici derleyicideki ilk T041 bozması çağrı aritesini bozdu, sayılmadı. İki argümanla yeniden kuruldu. 26 ayrı kaynak noktası bozuldu ve ilgili tanıklarda yakalandı.

Ek tur 2 · 00.15 · En çok eksik ayrıntı L001 (9), E004 (5), T003 (3). Altı tüketilmemiş bağlama, beş daraltma ve üç ikili işlem ayrıntı kazandı. 239 → 253 tam puan. Tani136 ve İlkGün159'un 80 çifti geçti.

Ek tur 3 · 00.16 · L001'de üç ek ayrıntı, E004'te vektör ve sabitsüre sarmalının üç örneği, T003'te üç somut düzenleme. 256 tam puan. Köprü ön denemesinde T123_4_sifir yerel adı için gereksiz öneriyi yakaladı. Yerelde sadeleştirmeden sonra sıfır fark yeniden dışarıda. TANI123 57 örnek ve 591 dosya geçti.
