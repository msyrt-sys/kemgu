# Dalga 215 · Yerel çalışma kaydı

Başlangıç 30 Aralık 2026 08.55 (İstanbul). Görev tabanı 0470e4f03, ebeveyn e19e1e199.
Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.
Seçiciyi önce çalıştırmadan sorguluyorum. Tam takım seçilirse bölüm kapılarını doğrudan koşuyorum.
Elle çalıştırılan ikililer sinirli.sh kapsamında, make en çok iki işli.

- [x] 1 · 08.59 · clang -O3, ARM64 çekirdek 18. İlk 21 iş × 3 boyda C, taban ve güncel
  sonuçları eşleşti. Kesirli okumada bitleri karşılaştırdım. En yavaş iki uzun iş sekiz parçayı
  birleştirme ve küme. Seçici test_tumu döndürdü. Taban hiz180 geçti.
- [x] 2 · 09.02 · 1.000.000 tur, sekizinci üyeyi, üçüncü konumu ve canlı tablo eşleşmesini
  bozan üç değişiklik sırasıyla 9, 8, 6. turlarda kırmızı. İlk bozma önce metin kolunda
  yakalandı, tamsayı girdisine ayırt edici arama ekledim. 2 KiB küme 3,56×, eşlem 1,14×,
  zincir 2,32×. 64 B küme 0,86×. Kapasite maskesi hiz180'in bir kalan işlemi şartını
  bozdu (4–8), çıkardım. hiz180 geçti. Seçici tam takıma düştü.
  Tabanda hiz176, lig198, lig202, lig206 da rc=0, atlama yok.
