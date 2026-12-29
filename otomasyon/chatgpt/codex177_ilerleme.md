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
