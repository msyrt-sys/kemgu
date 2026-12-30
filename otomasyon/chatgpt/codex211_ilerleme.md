# Dalga 211 koşum notu

30 Aralık 2026, 04.15 TRT. Taban b8a894750 (üstü c2c4ee981), ARM64 Linux.
Son paralel koşum eki geçerli. Tam, geniş ve dayanıklılık takımları,
QEMU ve uzak erişim yok. Üretilen haritalar en son yenilenecek.

## 1. Programlar

04.19 · 15 bağımsız çift, üçer boy. Clang -O3, ayrıca C -O1 UBSan
ile 45/45 çıktı eşit. İlk sanal makine sürümünde üç son yazmaç aynıydı.
Tur sonlarını topladıktan sonra üç sonuç ayrıştı. Küçük bilinen
örneklerde 8 vezir 92, fannkuch(8) sağlama 1616 ve tepe 22.
İlk `make -j2 test_secili TABAN=b8a894750` rc 2 verdi. Kayıt
henüz izlenmeyen yolları göremedi, yüzey haritası bayat bulundu.

## 2. Taban ölçümü

04.22 · CPU 19. Donanım sayacı kapalı (paranoid 4). 45 × 3 kol,
bir ısınma ve yedi örnek, 135 sayaçlı koşu ayrıca eşit. Saat ve tepe
RSS için tools/hiz/sayac.c kullanıldı. İlk bölümün ikinci seçimi
kök grafiğin alt yapımdaki .kem girdilerini görmediğini de gösterdi.
172 düzeninde tek dosyalık .kem.in girdileri doğrudan derleniyor.
