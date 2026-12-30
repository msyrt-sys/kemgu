# Dalga 216 · yerel ilerleme

Taban b28f6de8d (h0/k118-onar e19e1e199). ARM64, 30 Aralık, başlangıç 08.56.
Paralel koşum eki gereğince tam, geniş ve dayanıklılık takımları çalıştırılmadı.
Seçici önce çalıştırmasız denetleniyor. Tam takımı seçtiğinde yalnız bölüm kapıları koşuluyor.

1. 08.58 · `python3 -B tests/paralel216/olc.py` beş genişlikte üçer
   ölçüm, yedişer süreç geçti. İki kez artırma bozması 258 yerine 515 verdi.
   Seçim `test_tumu`. İlk koşuda bir görev 816298 ns, tekrarda 15861 ns.
   Yük altında süreyi doğruluk koşulu yapmıyoruz.
2. 09.01 · Kurulu iki modül, 14 sözleşme, 443/443 genel bildirimde test bağı.
   `make -j2 -f Makefile -f tests/drivers/mk/216-paralel.mk calistir_paralel216`
   yeşil (48 dizi, 5 büyük sıralama, tablo, L002). `boz.py` dolu tablo,
   kırpma, dört öğe, kesirli sınır, eşleme, indirgeme ve taramada yedi
   derlenir bozmaya sırasıyla 2, 4, 5, 7, 2, 3, 2 verdi. Seçim `test_tumu`.
   Dalga 185'in .in örnekleri tarihsel kıyas ve çağrı sayacı için korundu.
