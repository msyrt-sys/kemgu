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
- [x] 3 · 09.03 · Genel artan ve sıkı azalan yollarda 32 KiB 24,98× ve 13,46×.
  İstatistikte işaretli 256 tabanlı sıralama 6,96×. 1.000.000 eski/yeni tur geçti.
  Ters çevirmeyi ve üst baytı bozanlar kırmızı. NaN bozması önce sessizdi, iki artan
  parçanın arasına NaN koyunca 22. turda kırmızı oldu. Seçici tam takıma düştü.
  Genel sıralama metinle T003 veriyor. Bayt sırasını metin karşılaştırıcısında ele alıyorum.
- [x] 4 · 09.05 · 1.000.000 tur ve sekiz bozma geçti. Kısa yokluk araması, ilk bayt,
  I/i, bölme, liste, tekrar ve UTF-8 genişletme. 32 KiB liste 36,98×, tekrar 1,71×,
  bölme 1,47×. Uzun aramada koşulsuz yerleşik yokluk denemesi 0,25×, kaldırıldı.
  Seçici tam takıma düştü. Önceden boyutlandırılan tamponun yanında son metin
  kopyası var. Genel tek ayırma açık.
- [x] 5 · 09.07 · 1.000.000 tur, beş bozma. Basamak çifti, tam64 sınırı, tam ve kesirli
  işaretler, nokta konumu kırmızı. Sonlu değerlerde strtod ile bit eşliği de geçti.
  Büyük tamsayı yazımı 1,58×, 19 hane okuma 2,30×, kesirli yazma 1,64–2,72×.
  Seçici tam takıma düştü.
- [x] 6 · 09.09 · JSON, regex ve dosyada 1.000.000'ar tur. Yalın dilim başlangıcı,
  regex üçüncü parçası, dosyada NUL ve LF atlama kırmızı. LF'den bir önceye inmek
  sessizdi, çünkü sonraki döngü LF'yi buluyor. Bir sonrasına inmek 65533 baytta kırmızı.
  Regex ilk deneme 32 KiB 0,79×, onu kaldırıp mevcut yükleri dörde ayırdım (1,08×).
  32 KiB kısa satır 1,24×, JSON 1,17×. Seçici tam takıma düştü.
- [x] 7 · 09.10 · İlk lig215 kapısı 34,5 sn. 84 canlı kıyas, altı grupta 2048'er
  tur, 23 derlenebilen tek taraflı bozma ve üç tablo bozması. Seçici tam takıma düştü.
  Uzun eşlik koşuları bölüm notlarında, son gövdeler ayrıca tekrar edilecek.
- [x] Ek tur 2 · 09.11 · İlk turun 2 KiB C yüzdesiyle son üç iş seçildi.
  03ce71694 ile yan yana kümede 16'lı grup 0,76 / 1,04 / 1,35×. Korundu,
  1.000.000 tur ve üç bozma geçti. Tabloya iki tekil yoklama 1,01 / 1,015 / 1,056×
  ama kısa zincir 0,82×. i → İ ön değiştirmesi 0,95 / 0,89 / 0,91×.
  Bu ikisi kaldırıldı. Seçici tam takıma düştü.
- [x] Ek tur 3 · 09.12 · 2eb8d30af ile yan yana kısa kümede 1,845×. Kısa yolda ilk
  öğeyi tekrarlama 2. turda kırmızı. 1.000.000 tur ve dört bozma geçti.
  Aritmetik işaret maskesi 1,002 / 0,997 / 0,98×. i sayıp genişleten tampon
  0,959 / 0,419 / 0,417×. İki deneme kaldırıldı. Seçici tam takıma düştü.
