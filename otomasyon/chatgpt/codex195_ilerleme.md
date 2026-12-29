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
