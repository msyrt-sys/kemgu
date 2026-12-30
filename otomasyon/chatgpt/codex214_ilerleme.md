# Dalga 214 ilerleme kaydı

Başlangıç 30.12.2026 08.54 TRT. Dal `codex/dalga214`, görev e87894f07, taban e19e1e199.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları kapalı.
Seçimi her bölümde `TABAN=e19e1e199 python3 -B tools/kapi/kapi_secici.py`
ile önceden denetliyorum. `test_tumu` seçilince `make test_secili` de bu takımı
başlatacağından yalnız bölüm kapılarını çalıştırıyorum.

1. 08.58 · Seçim tam takım. Linux ARM64, CPU 19, beş tekrar, on girdi.
   Ön yüz ve IR için 442,621 ms, 93008 KiB. T002 için 1000/2000/4000/8000
   tanı 11,814/34,483/114,349/416,180 ms. İlk ölçümde Python'un RSS tabanı
   küçük süreçlere yansıdı. GNU time ile çocuk sürecin tepesini ayrı aldım.
   50 derlemede 1864 örnek, kh_ara 255. perf izin vermedi.

2. 09.01 · Seçim tam takım. Kurucudan derlenen aday ve taban, 754 dosyada
   iki kipte eşit (durum ve iki akış). İki kapı testi geçti. Yineleme
   denetimini kapatmak 45 dosyayı ve T022 testini, satır başını bir
   geriden almak karışık satır sonları testini kırdı. Sabotajlar yalnız
   build içindeki kopyalarda. T022 dökümünde stderr iki, stdout tek kayıt.

3. 09.07 · Seçim tam takım. İlk üç deney birlikte 460,061 → 451,601 ms
   (%1,84, kazanç sayılmadı). Son ad önbelleği ve satır sonu denemesi
   çıkarıldı. 41 ad için geçici listeyi kaldırmak, tabanın aynı IR'da
   sayılan 61.505 liste kuruluşunu ortadan kaldırıyor. Üç kapı testi
   geçti. Bir ayrılmış adı değiştirince T024 dizisi kırmızı oldu.

4. 09.08 · Seçim tam takım. Dört test geçti. İki olumlu ve sekiz olumsuz
   gövde, iki kip, çıplak hedefte eski yol. Kanıtı kaldırmak sabit veri
   başvurularını 4'ten 18'e çıkardı, kapı reddetti. 768 öğede 15000 çağrı
   6,983 → 0,375 ms (7 koşunun en küçüğü).

5. 09.08 · Seçim tam takım. Beş test geçti. Yerel ve tek sahipli
   dizi için ilk kapasitenin saklı NUL payı ve büyüme sonrası boş
   kapasite denetlendi. Bölge karşılaştırmasını etkisiz yapmak kapıyı
   kırdı. 4096 baytta 12000 dönüş 1,860 → 1,252 ms. Kurucudan ilk
   deneme ve sonraki iki kuşağın IR karşılaştırması geçti.

6. 09.08 · Seçim tam takım. G653 taban kapılarında atlama yok.
   llvm_test 321/321, üretken 300 + 3000 ve karma 120 + 1200,
   eşdeğer 745 kaynak, 4102 varyant, 20446 yer, 0 hata. G610 için
   C214-001 örneği hem denetimde hem nesne üretiminde kabul edildi.
   Tanı değişikliği yapılmadı.

7. 09.12 · Ek havuz ikinci ve üçüncü tur. Aynı kurucu ve -O0 ile
   dört tekrar, üç işlevde altı ayrı deney. En iyi karşılık 1318,120 ms,
   denetim 1316,779 ms. Tam IR eşit, deneyler çıkarıldı. G632 sınır
   paniği ve G652 dal izi dahil altı test geçti. Dolu büyüme tamponunu
   paylı sayma, NUL yerine 1 yazma, konum çakışmasını aynı tanı sayma,
   takma adı kabul etme ayrı ayrı kırmızı. 754 tanı kaynağı ve iki
   mimaride 579'ar programın çıkışı tabanla aynı. Seçim tam takım.
