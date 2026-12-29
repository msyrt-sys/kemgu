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

## Kapanış ve ek sınamalar

00.43 TRT · Son ölçümde geniş üs 3,04×, sabit regex 2,20×, seçmeli
süzme 1,68×, JSON 1,65×, metin.say 1,03×. C'nin %80'ine yalnız geniş
üs ulaştı. Değişmeyen 187 bayt sayacında %0,5 ve UTF-8'de %2,1 daha
uzun süre görüldü. Tüm işlerde gerilememe ölçütü doğrulanamadı.
[Ayrıntılı sonuçlar ve C195-001…003](../../docs/drivers/codex195_bulgular.md).

Görev ayrı bir ek liste vermediği için 187 üreticileriyle 150280 JSON,
20000 regex ve 115100 sayı da sınandı. JSON ve regex çalışma dalının
ilk tabanı 4f71b93e6 ile birebir çıktı verdi. Sayı kâhini geçti.

- `make -j2 -f Makefile -f tests/drivers/mk/195-hiz.mk calistir_hiz195`
  son koşum 28 s. Komut tavanları, 502500 × 6 eşlik, 10 bozma,
  seçmeli ithalat ve boy denetimi geçti. Düz paralel ithalatında
  4 KiB ölçütü sağlanmadığı için yalnız ayıklamalı tüketici kullanıldı.
- `calistir_hiz172`, `calistir_hiz187`, `calistir_asan_matris` (17/17),
  `calistir_stdlib_check`, `calistir_stdlib_ithal`, `stdlib90`,
  `calistir_std110`, `calistir_std113`, `regex-kahin` geçti.
  ASan için sanal adres alanı yerine 4 GiB bellek grubu sınırı kullanıldı.
- `calistir_kapi_kayit` (1001 kapı), `calistir_kapi178`,
  `calistir_kapi_kapsam`, `calistir_tarif_tasinabilir`, `calistir_uretilenler`,
  `calistir_belge_baglari`, `calistir_belge154`, `calistir_chatgpt_kopru`
  (kart ve 322 test) ve `lint` geçti. `calistir_kapi_butcesi` geçti,
  58 sınamadan biri ShellCheck bulunmadığından atlandı.
  `calistir_sabotaj158` 858 kayıt, 133 çözülemeyen, 0 hata.
  Geniş takım ölçüm kaydı yok. İki C dosyası Clang -Wall -Wextra -Werror
  ile uyarısız. Her bölümde ve kapanışta seçici tam takım istediği için
  yalnız ilgili kapılar koşuldu. QEMU, tam, geniş ve dayanıklılık
  takımları çalıştırılmadı.

### Dalda kırmızı kalan üç kapı

- `calistir_hiz185` ilk NEON yükünü bulamıyor. Kapsam dışındaki özgün
  dosyalar korunarak `python3 -B tests/hiz195/incele185.py` ile geçici
  kopyada dokuz denetim aynı eşiklerle geçti (C195-003).
- `calistir_altin_cikti` 4545 satırda 17 eski kaynak farkı bildirdi.
  Dizi, matris, sirali, tablo ve tc166_04 girdileri bu dalda değişmedi.
  Araçla yalnız JSON, metin ve regex için 12 satır yenilendi.
- `calistir_altin_sonuc` ön denetimde tc166_04_vektor_donusum_red.kem
  kaynak özetinde durdu. Ayrı yerel karşılaştırmada 4014 satırda yalnız
  bu özet farklı, dört tanı aynı. Dört x86_64 örneği yalnız nesneye
  derlendi. 16 çekirdek biriminin yapı denetimi geçti.

Koşum sırasında entegre/paket118 üzerindeki 07f1b2802 üretim kaydı
geldi. Salt okunur karşılaştırmada o kaydın kapsam dışı satırlarıyla
bu dalın 12 satırı geçici tabloda 4545/4545 eşleşti. Aynı kayıtta
sonuç ön denetimi geçti ve tek farklı konak satırı da eşleşti.
Dal tabanı değiştirilmedi. Üretilen üç dosya son ayrı commit'e ayrıldı.
