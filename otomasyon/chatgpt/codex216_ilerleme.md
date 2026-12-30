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
3. 09.03 · 8192 öğe sınırı, koşucu başına en az 4096 öğe, kanal havuzu.
   Eşik deneyinde 8192 × 512 için 3,34 → 2,01 ms. Kapıda 100 ms
   boş bekleyişte işçi 0 ns işlemci kullandı. Açma ve katılma eşit,
   ilk ve ikinci açmanın reddi ayrı geçti. Eşiği bir kaydırma 0/0/0,
   parça sayısını yarılama 1/1/18 verdi (beklenen 1/1/34). İkisi de
   kırmızı. C216-001 SIGABRT, C216-002 DRF008. Seçim `test_tumu`.
4. 09.05 · `python3 -B tests/paralel216/kiyas.py` altı iş, dört kip,
   yedi süreç. 168 koşuda boy, sıra özeti ve toplam uydu. Mandelbrot
   sayacına bir ekleyince 9514006 yerine 9710614, kapı kırmızı.
   Seçim `test_tumu`. K4/OMP süre oranında en geride JSON, sözcük,
   n-cisim. K4/K1 oranında sıralama geriledi.
5. 09.06 · `python3 -B tests/paralel216/denge.py` aynı havuzda dört
   ve 32 parça, toplam 2²⁵ adım. İlk çeyrek ağırsa 26,68 → 9,87 ms,
   tek öğe ağırsa 26,42 → 26,40 ms. İki kez 65536 öğe aynı.
   Küçük parçada y+1 bozması ilk dağılımda kırmızı. Seçim `test_tumu`.
6. 09.07 · İki örnek dış modül olarak derlenip çalıştı. Kareyi iki katına
   çevirince 14/10/1 yerine 8/4/-2 geldi, kapı kırmızı. Seçim `test_tumu`.
   KAPSAM bağımsız bir belgeler/ dosyasına izin vermediğinden örneklerin
   sayfası docs/drivers/codex216_kullanim.md içinde. Üretilen sözleşme
   dizini belgeler/stdlib/README.md içinden iki modül de buraya bağlanır.
7. 09.08 · İkinci tur, koşucu başına alt sınır 4096 → 2048.
   Dönüşümlü dokuzar koşuda n-cisim 58,71 → 34,87 ms, tekrarda
   60,03 → 31,33. Sözcük ve JSON için 4 koşucuda bu sınır zaten
   etkin değildi. Kapı yeşil, 8192 öğede 3 açma, 3 katılma, 68 ileti.
   Seçim `test_tumu`.
8. 09.08 · Üçüncü turda n adet sıfır yazımı kalktı. İki ölçümde
   JSON 6,07 → 5,52 ve 6,03 → 5,16 ms. Diğer iki işte tutarlı
   ek kazanç yok. Aynı parçanın hep ilk öğesini yazma bozması 2
   ile kırmızı. Kapı yeşil. Seçim `test_tumu`.
9. 09.16 · Ek bellek denetimi büyük işçi tahsislerini açığa çıkardı.
   Ana görevde ayırmaya geçildi. 262144 öğede tarama ve indirgeme
   sırasıyla 2228776 ve 655656 bayttan 168'er bayta indi. 512 kare
   matris 589944 → 56 bayt. Kalan sızıntı C216-003, bağımsız
   `bellek.py` çıkışı 1. Panelin son satırını üçüncüyle değiştirince
   Python kâhini kırmızı. 2 × 33667 sonuç, eşik üstü sıralama ve
   sekiz derlenir bozma yeniden denetlendi. Kâhin kaydı önerisi
   2 × 2004 girdiyle iki kipte geçti (C216-004). Seçim `test_tumu`.

## Kapanış

İlk doğrulamada kanal ömrü 5/5, görev bölgesi 137 dosya ve 30 ASan
fikstürü, altın sonuç 4080 satır ve 12 bozma, köprü kart + 323 test geçti.
Kitaplık tip ve davranış kapısı, 32/32 modül ithali, kayıt (1072 canlı
satır), kapi178, kapsam (631/631), tarif taşınabilirliği (187 dosya)
geçti. Hiçbirinde atlama satırı yoktu. Harita satırları kaynak
commit'lerinden sonra denetlendi. Ön denetim iki üretilen belge, sabotaj
envanteri ve yalnız 10 yeni altın çıktı satırının güncel olmadığını buldu.

Araçlarla yenilemeden sonra altın çıktı 4595 satırda sıfır fark,
üretilen 65 dosya güncel, sabotaj158 964 kayıt ve sıfır hata. Araç
237 kaydı otomatik çözemedi. Yeni boz.py satırı bunlardan biri,
sekiz bozma ayrıca çalıştırıldı. Geniş takım kaydı olmadığından
yerleşim ve yaş doğrulanmadı. Envanter aracı lig680'in iki eski
satır numarasını da güncelledi. Kaynağı değiştirilmedi.

Belge envanterine önce mevcut sözleşme sayfasını ikinci kez yazmıştım.
Bağ kapısı reddetti. Bu sayfa Dalga 85'te kayıtlı, docs/drivers ise
bu envanterin dışında. Yeni kök veya belgeler/ sayfası olmadığı için
216 envanteri yalnız başlık içeriyor. Tekrarda bağlar (150 belge) ve
belge154 (390 örnek) geçti. Son paralel216 ve lint yeşil, uyarı yok.

Son kontrol 09.20, yaklaşık 24 dakika. Yukarıdaki 17 kapıda son
dönüşler 0, atlama satırı 0. Bağımsız sızıntı deneyi kırmızı kaldı.
Bölüm seçimleri tam takıma düşüyordu. Yeni harita kaydından sonra
seçici 16 hedef gösterdi. Paralel koşum ekine göre test_secili
üzerinden toplu çağrı yapılmadı. Yalnız ilgili kapılar çalıştırıldı.
33 yolun tamamı izinli, git diff --check temiz. Dal değiştirilmedi,
birleştirme, ağdan indirme, push ve PR yapılmadı.
