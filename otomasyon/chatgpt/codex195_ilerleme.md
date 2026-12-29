# Dalga 195 · çalışma kaydı

Taban `entegre/paket118` (4f71b93e6), görev c225d47fa. Başlangıç 30 Aralık 2026 00.10 TRT.
Bu ağaçta yalnız yerel commit. QEMU ve tam takım yok. Her bölümde
`python3 -B tools/kapi/kapi_secici.py --taban entegre/paket118` ile önce seçim denetlenir.
`test_tumu` çıkarsa paralel koşum kuralı gereği `make test_secili` başlatılmaz.

1. 00.14 · Ölçüm. `python3 -B tests/hiz195/olc.py` geçti. CPU 19, yedi tur.
   İlk C / taban ortancaları (ns) JSON 949 / 11686, bayt 224 / 2819,
   sınıf 488 / 9586, UTF-8 55593 / 80364, süzme 808689 / 2032956,
   uyumlu geniş üs 1805 / 1046. Hazır dizide sayma 143 ns, yalnız
   metin dönüşümü 3142 ns. Ayrı seriler, yükten ötürü süreler toplanmaz.
   Seçim `test_tumu`. Ağsız kâhin bağımlılığı yerel pip önbelleğinden
   `build/kahin195` altına açıldı, `python_paketleri.py kahin90` geçti.

2. 00.19 · Uygulama. Her alt işte seçici `test_tumu` verdi.
   - JSON 13079 → 7275 ns. 185 sayı kapısı tabanda da kırmızıydı
     (64 yük, 64 metin). İlk tam bloktan tarama ve 18 rakama kadar doğrudan
     tamsayı dönüşü ile 113 yük ve 61 metin, 400 sonuç geçti. 187 geçti.
   - Regex 8882 → 3843 ns. Canlı Shift-And durumu varken atlama yok. 187 geçti.
   - Metin sayma 3021 → 2595 ns. 185 metin 4142 sonuç geçti.
     Regex'in hazır dizideki sayacı zaten dört bloğu tek toplamla indiriyor.
   - UTF-8 için üç deneme geri alındı. 16 şeridi genişletip sabit indisle
     ekleme 77 → 103 µs, dörtlü döngü 77 → 78 µs, değişken indis 76 → 207 µs.
   - Geniş üs 990 → 342 ns, kısa biçim 949 → 316 ns. Büyük çarpan ve
     işaretsiz bölme denemeleri geri alındı. 187 ile ayrıca 115100 sayı geçti.
   - Süzme 1932 → 1143 µs. Dört bitlik maske, tam blokta doğrudan ekleme.
     Şablonlar kitaplık izninin dışında. Değişiklik seçmeli modülün
     sınama dizininde üretilen kopyasına uygulanıyor.

3. 00.23 · Seçim `test_tumu`. 502500 girdi, altı işte tabanla
   birebir. JSON 297850 geçerli ve 204650 bozuk. 0..200 baytın her biri
   2500 tur, 16 katlarının önünde, üzerinde, ardından 14 sınır dizisi.
   195 kapısı 21,16 s. Denetim baytı, kaçış sonrası kopya, 18. rakam,
   regex başlangıcı ve blokta canlı durum, sayım, UTF-8, süzme, üs
   bozmalarının dokuzu da derlendi ve hedef sonuçta kırmızı verdi.
   Kaçışlı örnekte 2277749 → 862849 yürütülen LLVM komutu.

4. 00.32 · Seçim `test_tumu`. `python3 -B tests/hiz195/secmeli.py`
   yerel modülleri üretip içe aldı. 20480 başlangıç indisi, 20850 çıktı
   geçti. Üst aralık 1000/4096, eski 25 bit kırmızı. Şablonlar ve
   `belgeler/stdlib/README.md` kapsam dışı. Kalıcı kurulum yapılmadı.
   `stdlib90` için iki taban sorunu düzeltildi. D-1326 sonrasında
   1e999 metni sıfır verdiği için gerçek sonsuzluk aritmetikle üretildi.
   Eksik temel/denetli modülü 2004 çiftte kâhinle karşılaştırıldı.
   İki kip ve ASan dahil stdlib90 yeniden koşumda yeşil.

5. 00.33 · `python3 -B tests/hiz195/boy.py`. Yalnız içe alma maliyeti
   dört kurulu modül ve gruplu için 0 bayt. Paralel şablon düz bağlamada
   +28713 bayt ile sınırı aşıyor (C195-001). İşlev bölümleri ve bağlayıcı
   ayıklamasıyla altısı da 0 bayt. Seçim `test_tumu`.
