# Dalga 177 · Dil kararları

29.12.2026, başlangıç 18.40 TSİ. Görev 79d2356ee, taban
`entegre/paket117` (f67912ba1). Dal `codex/dalga177`.

1. 18.44 · Derleyici ölçüldü. Taze üretilen LLVM ara kodu ile
   `build/codegen.ll` bayt bayt aynı. Eski 171 A bölümünde 39 örnek ve
   39 ters beklenti geçti. B, sekiz karar için dokuz taşıma bildirdi.
   [50 program ve C177-001](../../docs/drivers/codex177_bulgular.md)
   için 26 ret, 24 çalışan kabul. Değişiklikten önce
   `make -j2 test_secili TABAN=79d2356ee` değişiklik seçmedi.
   Paket tabanıyla seçim QEMU kapısı içerdiğinden sonraki seçimlerde
   önce hedef listesi denetlenir. Dalga 177'de QEMU ve tam takım yasak.

2–4. 18.48 · Dokuz kararı tanıma, gramer sayfasına, ilgili beş derse
ve sürüm notundaki on geçişe işledim. İlk deneme eski gramer bağını
yakaladı. Düzeltmeden sonra dil tanımı 40 DT, 146 doğrulama ve 137
korpus çiftiyle geçti. Gramer 150'de 68 üretim, 406 dal ve 0 fark.
Dilkural 129'da 204 örnek ve 121 ek soru geçti. Önceden kayıtlı
C129-002 sürüyor. Seçici QEMU istediği için konak hedefleri ayrı
çağrıldı. Belge kapısında 9/9 kaçış kolu ölçüldü.

5. 18.54 · 171 kapısında 20 kararın tümü güncel. 75 programın 39'u
ret, 36'sı kabul. 75 ters beklenti kırmızı, toplam 5,89 sn. Ek bozmalarda
T054 yerine T022, T044 yerine T007 ve yalın çağrıda bunun tersi
yakalandı. L001 başlığında yanlış ad ve yanlış alan açıklaması ayrı
ayrı kırmızı. Eski durum kodları ve taşıma betiği kalktı. VARSAYIM
olarak 171 bulgu raporunun bağlantısını korumak için program tablosunun
yolu aynı kaldı. Tabloda yalnız kimlik ve kaynak var.
Kural 169 (58 geçiş, 41 kitap örneği, 45 ek ölçüm), belge 154,
bağlar ve kabul 155 geçti. Başlangıçta kabul 155 sürüm tablosunun
kanıt yorumunu ve eski commit denetimini geçemiyordu. Her satıra
kanıt eklendi. Dil tanımıyla birlikte değişen DT 129 sınaması
seçicide dil kapısına bağlı. Çalışma sırasında paket dalı ilerledi.
Kapsam ve seçim için sabit görev commit'i 79d2356ee esas alındı.

6. 18.56 · Anahtar sözcük kapısı 46/46, 171 tekrarında 7,33 sn.
H2.2 eşiği 46, 29.12.2026 kararı kapalı. Otomatik tablonun yalnız
H2.2 hücresini bellekte 46 yapınca `belge_denetle` “üretilen tablo
değişmiş veya bayat” hatası verdi. Kapsam dışı üreticiyle ilgili
ayrıntı C177-002'de. Seçicide yine `calistir_bm_x86_belge15` var.

## 7. Kapanış

Konak Linux aarch64. Tarifi sürücü alt yapımında olan kapılar için
`make -j2 -f Makefile -f tests/drivers/Makefile.drivers` kullanıldı.
`test_secili` öncesi `python3 -B tools/kapi/kapi_secici.py --taban 79d2356ee`
ile hedef listesi okundu. Son durumda yeni `codex177_belgeler.tsv`
eşlenmediğinden seçim `test_tumu` oldu. Paralel koşum kuralı gereği
bu seçim yürütülmedi. Tam, geniş ve dayanıklılık takımları çalışmadı.

| Kapı | Sonuç |
|---|---|
| `calistir_kural171` | Geçti. Son koşum 7,47 sn. 20 karar, 75 örnek ve 75 ters beklenti. |
| `calistir_kural169` | Geçti. 58 geçiş, 41 ders örneği, 45 ek ölçüm ve 5 kırmızı bozma. |
| `calistir_dil_tanimi` | Geçti. 40 DT, 146 doğrulama. Eklenen 13 çalışan ve 10 reddedilen program bu sayıya dahil. |
| `calistir_kitap` | Geçti. 138 koşum, 72 ret. İlk denetimde açıklamada geçen T022 için ders içinde örnek eksikti. 02 ve 04 için T022 ve T054 retleri ve iki düzeltme de sınandı. |
| `calistir_dilkural129`, `calistir_gramer150` | Geçti. 204 örnek, 121 ek soru ve 406 gramer dalı. C129-002 mevcut istisna. |
| `calistir_belge154` | Geçti. 109 belge, 26 bozma. H2.2 numarasını “2 anahtar sözcük” sayan ilk ölçümden sonra soru başlığındaki sözcük sırası değişti. |
| `calistir_belge_baglari` | Geçti. 150 belge. Envanter depo kökünde ve `belgeler/` altında yeni Markdown dosyası sayıyor. Yeni sayfa eklenmediğinden 177 envanteri yalnız başlık içeriyor. |
| `calistir_kabul155` | Geçti. 155 için 22 sınama, 156 için 18 sınama ve 12 bozma. |
| `calistir_sabotaj158` | Geçti. İlk koşum bayat envanteri yakaladı. `python3 -B tools/sabotaj/denetle.py --yaz` ile yalnız 171 kaynak dönüşümlerinden üç aday eklendi. Toplam 825 kayıt, araç tarafından çözülemeyen 101 kayıt, 0 hata. |
| `calistir_kapi_kayit` | Geçti. 983 farklı kapı, 94 gerekçeli istisna. Geniş koşum kaydı bulunmadığı için yerleşim doğrulanamadı uyarısı var. |
| `calistir_uretilenler`, `lint` | Geçti. 65 türev güncel. Tanı dizinleri `tools/belge/dil_uret.py --yaz` ve `tools/belge/tani_dizini.py` ile yenilendi. |
| `calistir_chatgpt_kopru` | Geçti. Kart ve 322 ayrı test, 0 atlama. |
| `calistir_surum143` | `SURUM143_YALNIZ_KONAK=1` ile geçti. Son ders düzeltmelerinden sonra tekrarlandı. Dil arşivinde 89, OS arşivinde 8 üye iki kez üretildi, bayt farkı yok. 14 konak komutu geçti. Alt yapım `-j1` seçtiğini bildirdi. QEMU adımı görev gereği kapalı. |

19.03 TSİ · Yaklaşık 23 dakika. `git diff --check 79d2356ee` temiz.
22 yol kapsam içinde. Görev dosyası ve derleyici kaynakları değişmedi.
Dalga 177 dosyasında ayrıca ek havuz yok. Üretilen üç tablo son ayrı
commit'te. Birleştirme, push ve PR yapılmadı.
