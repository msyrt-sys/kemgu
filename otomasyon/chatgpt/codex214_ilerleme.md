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

## Son doğrulama · 30.12.2026 TRT

09.15–09.20 arası bölüm kapılarının tümü geçti. Komutlarda en çok
`make -j2`, üretilen programlar için `/home/msyrt/sinirli.sh` kullanıldı.
Beklenen paniklerde Linux döküm yardımcısının çalışmasını önlemek için
son koşumun çekirdek dökümü sınırı 1 bayttı.

| Kapı | Sonuç |
|---|---|
| `calistir_codegen_bootstrap` | Eski tohumdan kurulum, iki kuşakta 366.654 IR satırı birebir. 754 tanı dosyasının 624'ü hatalı, sonuçlar aynı. |
| `calistir_dizi_sinir_test` | 142/142, ayrıca 28 konuk koşumu ve x86_64 derlemesi. |
| `calistir_check_kapisi` | 727/752 geçti, mevcut 25 muafiyet, 0 ret. |
| `calistir_kural_korpus` | 173 çift ve 350 tam hüküm. |
| `calistir_lsp168` | 20.000 adım, 101 RSS örneği, eğim 0,00 B/adım. |
| `calistir_lig680` | Kural izleri ve panikler eşit. |
| `calistir_derleme_olcum` | Kabuk dahil ölçüm tamamlandı. |
| `calistir_esdeger` | 747 kaynak, 4.085 varyant, 20.759 yer, 0 hata. |
| `calistir_llvm_test` | 321/321. |
| `calistir_uretken` | 300 + 3.000 ve karma 120 + 1.200 geçti. Mevcut `g258_kapanis_G006.kem` hâlâ açık. |

Aynı taban kaynağında son ölçüm 454,804 → 453,821 ms. %0,22 fark
kazanç sayılmadı. Liste kuruluşu sayısı %5,11 azaldı. 8.000 T002 için
394,429 → 37,668 ms, 11.732 → 12.180 KiB. İki tanı kipinde 754'er
kaynağın ve ARM64 ile x86_64 çıplak hedeflerinde 579'ar kaynağın
dönüş kodu, stdout ve stderr akışları birebir eşit. Her mimaride 567
başarı ve 12 ret vardı. Sonuçlar ve tekrarlama komutları
[bulgularda](../../docs/drivers/codex214_bulgular.md).

## Kapanış kapıları

İlk envanter denetiminde görülen iki eski Lig 680 satır numarasını
09.21'de `tools/sabotaj/denetle.py --yaz` yeniledi. Yüzey haritası
kapı sayısını 446'dan 447'ye çıkardı. Altın tablolarına yalnız iki yeni
örneğin dört çıktı ve altı sonuç satırı eklendi. Üretilen dosyalar
tek ayrı commit'te toplandı.

| Kapı | Sonuç |
|---|---|
| `calistir_derleme214` | Sekiz test geçti. Sekiz tamsayı türü ve 980 kapasite/boy çifti dahil. |
| `calistir_uretilenler` | 65 dosya güncel, 0 yenileme. |
| `calistir_sabotaj158` | 23 test geçti. 963 kayıttan 236'sını araç statik olarak çözemedi, 0 hata. Geniş koşum kaydı yok, yerleşim ve yaş doğrulanamadı. |
| `calistir_kapi_kayit` | 1.069 canlı harita satırı, 1.024 kapı, 94 gerekçeli istisna. |
| `calistir_kapi178` | 10 test ve bozma denetimleri geçti. |
| `calistir_kapi_kapsam` | 631 çağrı kalıbı ve 631 giriş. |
| `calistir_tarif_tasinabilir` | 187 dosya geçti. |
| `calistir_belge_baglari` | 150 belge, 58 tarihsel veya dış ad, 40 açıklanmış kısa ad. |
| `calistir_kapi_secici` | Seçim örnekleri ve 318 kapının kaynak bağı geçti. |
| `calistir_altin_cikti` | 4.589 satır, 0 fark. |
| `calistir_altin_sonuc` | 4.086 satır, 16 çekirdek birimi. 5 üyelik veya kaynak bozulması ve 7 sonuç bozulması yakalandı. |
| `calistir_chatgpt_kopru` | Dil kartı ve 323 test geçti. |
| `lint` | 09.24'te uyarısız geçti. |

Toplam 23 farklı kapı başarılı. Kök hedefi bulunmayan kapılarda
`-f Makefile -f tests/drivers/mk/<ilgili dosya>`, lint için
`-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı. QEMU
çağrıları aynı anda tek örnek için yerel kilitten geçti. Dalga 214
belge envanteri başlıkla sınırlı. Kök veya `belgeler/` altında yeni
Markdown belgesi yok.

`git diff --check e19e1e199` temiz. Görev commit'i hariç 19 yolun hepsi
kapsam içinde. Sekiz korunan işlev önekiyle eşleşen 128 tanım
e87894f07 ile birebir aynı. Son seçim de `test_tumu` olduğundan
`test_secili` yürütülmedi. Tam, geniş ve dayanıklılık takımları
paralel koşum eki uyarınca entegrasyona bırakıldı.
