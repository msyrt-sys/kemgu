# Dalga 276 · Yerel ilerleme

Başlangıç 31 Aralık 01.21 TSİ. h0/k121 = fcaaea2be, görev cb439e698.
ARM64 Linux, CPU 19, sinirli.sh, en çok -j2. Ağ, uzak koşucu ve tam
takım kullanılmadı. Seçici önizlemesi tam takıma çıkarsa paralel koşum
ekine göre yalnız kendi kapıları koşulur.

- [x] 1 · Eski tohumdan kurulum geçti. Tabanın iki ayrı kopyasıyla
  34 × 3 işte 81 tekrar, üç kolun çıktı eşliği, iki K kolunda aynı
  dinamik komut sayısı. Önceki ligin 18 işi için üç ayrı IR sayacı
  ve ARM64 profili. Girdi ve hazırlık ayırmaları zaman dışında.
  Seçici eşlenmeyen yeni dosyalarda test_tumu seçti. lig265 (1 sn)
  ve lig217 (15 sn) geçti, atlama yok. 01.24.
- [x] 2 · 18 satırda iki profilin toplamını ve dinamik sayaçların
  çıktı karmalarını doğruladım. Geniş açma denemesi Sobel'de komutları
  iki kattan fazla artırdı. ARM64 Clang coldcc kabul etmedi. İkisi de
  elendi. Seçici test_tumu, çalıştırılmadı. 01.26.
- [x] 3a · En seçimi için ek gövde. Kurucu, LLVM doğrulaması ve üç boy
  eşliği geçti. Büyük boyda seyrek 4.209.447 → 1.769.028, çarpım
  11.026.474 → 6.561.842 komut. Az başlıklı adayda öncelik kuyruğu
  kazanmadı, bu koşul daraltıldı. 01.27.
- [x] 3b · Başlık taşıyan özyineleme. Kurucu, LLVM doğrulaması ve üç boy
  eşliği geçti. Büyük boyda ağaç 35.517.279 → 25.606.796, Sudoku
  7.943.819 → 6.788.827 komut. Yedi dönüşümlü çiftin en kısa süreleri
  sırasıyla %13,9 ve %14,7 azaldı. 01.28.
- [x] 3c · Erken dönüşlü tek dizili küçük döngünün hızlı kolunda üçlü
  açma. Öncelik 6.520.213 → 5.902.280, olay 3.402.379 → 3.294.224
  komut. Dönüşümlü çiftlerde süre oranı 0,950 ve 0,886. Seçici tam
  takıma çıktı. Kurucu ile sınanan üç bağımsız bozma yalnız kendi
  izini düşürdü. İlk kapalı kip denemesi tabanda da yazk buldu.
  Üç erişim biçimini birlikte arayan ölçümle tekrar geçti. 01.32.
- [x] 4 · CPU 18, bir ısınma ve yedi ölçüm. Lig LLVM üretimi 8,05 →
  9,23 ms. Clang 810 → 881 ms. Lig ikilisi +72 bayt. Kendi kaynağında
  LLVM üretimi 449 → 447 ms, eşik altı. Derleyici ikilisi +200 bayt.
  Seçici test_tumu. Kök yapımın ilk günlük yolu hatalıydı. Dizin
  oluşturulduktan sonra yapım 261 sn, sabit nokta 15 sn. İki kuşak
  377.743 satır eşit, 754 tanı eşit (624 hatalı). 01.34.
- [x] 5 · Yedi seride 34 × 3 çıktı eşit. Sayaçta 18 düşüş, 84 eşitlik,
  sıfır artış. LTO kurulurken aynı kurucu IR'ından bağlanan -O0
  derleyiciyle üretilen lig IR'ı son build/kemgu ile bayt bayt aynı.
  Ek yerleşim deneyi 102 satır. Sürelerde iki büyük boy farkı
  yerleşime bağlı. Seçici test_tumu. lig265, lig217 ve lig198 yeni
  ikiliyle de geçti. 01.38.
- [x] 6 · calistir_lig276 geçti (1,24 sn, tavan 60 sn). 102 satır,
  3 üretim, 6 olumsuz ikiz, 4 kapalı kip. -O0 ve -O3'te 12.000'er
  girdi ve 40'ar panik izi. Tek taraflı 7 → 8 arama bozması çıkış 14.
  Üç tohum bozmasında çıktı hâlâ doğru, tam kapı sırayla yalnız
  (0,1,1), (1,0,1), (1,1,0) yüzünden kırmızı. 01.39.
- [x] Ek havuz · FFT, BFS ve karar ağacı. İkinci turda iç döngülere
  2/4 açma isteği, üçüncü turda hot ve 64 bayt hizalama. 2 × 9
  satırda K ve C sayaçları son tabloyla birebir aynı, bütün çıktı
  karmaları eşit. İki işe birden yarayan ek kural çıkmadı. 01.40.
- [x] Ek doğrulama · 5.789 kaynakta tanı eşliği, 3.503 kabul, 2.286 ret.
  3.477 aynı IR, 19 farklı konak IR'ı ve 7 ortak üretim reddi.
  C kâhinine ASan/UBSan, KEMGU işlevlerine ASan eklenen kopyalarda
  taban ve son ikili 12.000 girdi ve 40 panik izini ayrı ayrı geçti.
  C276-001 on satırda tekrarlandı. 01.41.
