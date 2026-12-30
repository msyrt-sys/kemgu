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

## Kapanış

Aşağıdaki 18 hedefin son dönüş kodu 0. Günlüklerde atlama bulunmadı.
Ligler, tani269, kapi178, köprü ve lint için kök Makefile ile
tests/drivers/Makefile.drivers birlikte kullanıldı. Kalanlar kök yapımdan.
Tek hedefli make çağrılarında -j1 kullandım. Altın sonuç koşumunda
yalnız bu ağacın QEMU çağrılarını flock ile tekilleştirdim.

| Kapı | sn | Sonuç |
|---|---:|---|
| calistir_lig276 | 1,24 | 3 kural, 6 ikiz ve 4 kapalı kip |
| calistir_lig265 | 1 | 200.000 girdi, 68 panik |
| calistir_lig217 | 12 | 34 iş |
| calistir_lig198 | 28 | 451 genel işlev ve 196 ölçüm işi |
| calistir_esdeger | 164 | 748 kaynak, 4.101 varyant, 20.609 yer |
| calistir_codegen_bootstrap | 15 | İki kuşak eşit |
| calistir_altin_cikti | 4 | 4.634 satır, 0 fark |
| calistir_altin_sonuc | 82 | 4.092 satır, 5 üyelik ve 7 sonuç bozması |
| calistir_tani269 | 7 | 264 ret, 40 onarım, 39 bozma |
| calistir_sabotaj158 | 4 | 1.226 kayıt, 497 çözülemedi, 0 hata |
| calistir_kapi_kayit | 5 | 1.409 canlı satır, 1.080 kapı, 94 istisna |
| calistir_kapi178 | 3 | Kayıt ve seçici bozmaları yakalandı |
| calistir_kapi_kapsam | 2 | 631 çağrı kalıbı, 631 giriş |
| calistir_uretilenler | 5 | 65 dosya güncel |
| calistir_belge_baglari | 2 | 163 belge |
| calistir_tarif_tasinabilir | <1 | 243 dosya |
| lint | 10 | Geçti |
| calistir_chatgpt_kopru | 74 | Dil kartı ve 323 test |

Dalga 211'in 15 eski işi için tests/lig265/eski.py ile 30 nesne
ARM64 ve x86_64'te bayt bayt eşit. ARM64'te ayrıca 45 çalışma sonucu
doğrulandı. 19 değişen konak IR'ı LLVM doğrulamasını ve üç hedefte
tabanla karşılaştırmayı geçti.

Harita ve başvurduğu kaynaklar commit edildikten sonra kayıt kapısı
çalıştı. İlk sabotaj158 ve üretilenler koşumları bekleyen türevleri
reddetti. En sonda python3 -B tools/sabotaj/denetle.py --yaz ve
make -j1 uretilenler_yenile ile iki dosya yenilendi. Statik olarak
çözülemeyen üç yeni satırın tamamı ayrıca çalıştırıldı. Sabotaj158
geniş takım kaydının olmadığını bildiriyor. Kullanıcı talimatı gereği
bu kayıt için geniş takım çalıştırılmadı.

Bölüm 1…6 ve ek havuz sonunda tools/kapi/kapi_secici.py --taban h0/k121
önizlemesi her defasında test_tumu seçti. Bu nedenle test_secili
çalıştırılmadı. Kapanışta h0/k121'e göre 28 yolun biri önceden
commit edilmiş görev dosyası. Kendi 27 yolum kapsam içinde. Yerel
origin/main başka bir tabanda, güncellenmedi. 01.44 TSİ, yaklaşık
23 dakika. Birleştirme, push veya PR yok.

[Sonuçlar, süre farkları ve tekrar komutları](../../docs/drivers/codex276_bulgular.md)
