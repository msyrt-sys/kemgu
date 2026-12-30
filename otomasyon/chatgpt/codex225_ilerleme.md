# Dalga 225 · H0

Dal codex/dalga225, taban h0/k119-onar (a208d3a1d), görev b2913cd9b.
30.12, ARM64, Clang 18.1.3. Komutlar kökten /home/msyrt/sinirli.sh
altında. En çok -j2. Tam, geniş ve dayanıklılık takımı yok.

## 1 · 09.58–10.05

- Taban ikilisi build/d225/taban. tests/lig217/olc.py --tur 31
  ile 34 × 3 × 4 sonuç eşit. Büyükte C11 karşısında 11 önde,
  5 yakın, 18 geride. bagac, lz4, lu ve satranc bu turda %3 içinde
  veya önde. sozcuk sınırda geride. Tam sayılar codex225_once.tsv.
- tests/lig217/deney.py --boy 2 --tur 41 --kollar D R RG STB U S G W F M STYB T B
  ile 34 × 14 karşılaştırma, codex225_tavan.tsv. Deneyler yalnız
  bilinen verinin tavanı. Özel varsayımlar ürüne taşınmadı.
- make -j1 test_secili TABAN=h0/k119-onar geçti. Belge 9/9, BELGE15
  8 kaynak ve 178 komut, atlama yok. selfhost/* seçimi test_tumu
  olduğundan sonraki seçimlerde yalnız önizleme ve doğrudan kapılar.
- Taban calistir_lig217 rc=2. Eşlik, 12 × 4 olumsuz, tablo bozması,
  34 LLVM tavanı geçti. ARM64 tavanında ilk duruş lz4 11689 > 6901.
  34 satırı ayrı karşılaştırınca bulanik ve sobel de tavan dışında.
